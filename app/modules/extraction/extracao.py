"""Extração dos ZIPs já analisados para a pasta escolhida."""

from __future__ import annotations

import errno
import logging
import os
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.infrastructure.arquivos import caminho_longo, dentro_de, espaco_livre, formatar_tamanho
from app.infrastructure.desempenho import Cancelado, Controle, Perfil, aplicar_prioridade

from .analise import ERROS_DE_LEITURA
from .gravacao import FalhaDeGravacao, gravar
from .modelos import Analise, AoProgredir, Entrada, Problema, Progresso, Resultado
from .relatorio import salvar_relatorio

log = logging.getLogger(__name__)

_FOLGA = 100 * 1024 * 1024


class EspacoInsuficiente(Exception):
    pass


def verificar_destino(analise: Analise, destino: Path) -> None:
    """Recusa destinos sem espaço antes de gravar qualquer coisa."""
    presentes: dict[str, int] = {}
    for pacote in analise.pacotes:
        for entrada in pacote.entradas:
            if entrada.pasta:
                continue
            final = caminho_longo(os.path.join(destino, *entrada.destino.split("/")))
            if os.path.isfile(final) and os.path.getsize(final) == entrada.tamanho:
                presentes[entrada.destino.casefold()] = entrada.tamanho
    necessario = max(0, analise.tamanho_total - sum(presentes.values())) + _FOLGA
    livre = espaco_livre(destino)
    if livre < necessario:
        raise EspacoInsuficiente(
            f"São necessários cerca de {formatar_tamanho(necessario)}, "
            f"mas há {formatar_tamanho(livre)} livres no destino.")


def _planejar(analise: Analise) -> tuple[list[list[Entrada]], list[Entrada]]:
    """Primeira ocorrência de cada caminho vai em paralelo; as demais, depois.

    Assim o resultado dos conflitos é sempre o mesmo: vale o primeiro pacote.
    """
    vistos: set[str] = set()
    primeiras, outras = [], []
    for pacote in analise.pacotes:
        lote = []
        for entrada in pacote.entradas:
            chave = entrada.destino.casefold()
            if entrada.pasta:
                lote.append(entrada)
            elif chave in vistos:
                outras.append(entrada)
            else:
                vistos.add(chave)
                lote.append(entrada)
        if lote:
            primeiras.append(lote)
    return primeiras, outras


class _Extracao:
    def __init__(self, analise: Analise, destino: Path, perfil: Perfil,
                 controle: Controle, ao_progredir: AoProgredir | None) -> None:
        self.analise = analise
        self.raiz = os.path.abspath(destino)
        self.perfil = perfil
        self.controle = controle
        self.ao_progredir = ao_progredir
        self.resultado = Resultado(Path(self.raiz))
        self.total = sum(e.tamanho for p in analise.pacotes for e in p.entradas)
        self.feitos = 0
        self.trava = threading.Lock()
        self.parar = threading.Event()

    def _avancar(self, nome: str, quantidade: int) -> None:
        with self.trava:
            self.feitos += quantidade
            feitos = self.feitos
        if self.ao_progredir:
            self.ao_progredir(Progresso("Extraindo", nome, feitos, self.total))

    def _falha(self, entrada: Entrada, detalhe: str) -> None:
        log.warning("Falha em %s (%s): %s", entrada.nome, entrada.pacote.name, detalhe)
        with self.trava:
            self.resultado.falhas.append(
                Problema("falha", entrada.pacote.name, entrada.nome, detalhe))

    def processar(self, lote: list[Entrada]) -> None:
        """Extrai um lote de entradas de um mesmo ZIP."""
        aplicar_prioridade(self.perfil)
        pacote = lote[0].pacote
        try:
            with zipfile.ZipFile(pacote) as arquivo:
                infos = arquivo.infolist()
                for entrada in lote:
                    if self.parar.is_set():
                        return
                    self.controle.ponto_de_controle()
                    self._extrair(arquivo, infos, entrada)
        except Cancelado:
            self.parar.set()
            with self.trava:
                self.resultado.cancelado = True
        except ERROS_DE_LEITURA as erro:
            # Só a abertura do ZIP chega aqui: nenhuma entrada do lote foi extraída.
            for entrada in lote:
                self._falha(entrada, f"o ZIP deixou de poder ser lido: {erro}")

    def _extrair(self, arquivo: zipfile.ZipFile, infos: list, entrada: Entrada) -> None:
        if entrada.indice >= len(infos) or infos[entrada.indice].CRC != entrada.crc:
            self._falha(entrada, "o ZIP mudou depois da análise; analise novamente")
            return
        try:
            if entrada.pasta:
                pasta = os.path.join(self.raiz, *entrada.destino.split("/"))
                if not dentro_de(pasta, self.raiz):
                    raise FalhaDeGravacao("a pasta aponta para fora do destino")
                os.makedirs(caminho_longo(pasta), exist_ok=True)
                return
            gravacao = gravar(arquivo, infos[entrada.indice], entrada, self.raiz,
                              self.perfil.bloco, self.controle,
                              lambda n: self._avancar(entrada.nome, n))
        except OSError as erro:
            if erro.errno == errno.ENOSPC:
                self.parar.set()
                with self.trava:
                    self.resultado.interrompido = "O disco de destino ficou sem espaço."
            self._falha(entrada, str(erro))
            return
        except (*ERROS_DE_LEITURA, FalhaDeGravacao) as erro:
            self._falha(entrada, str(erro) or type(erro).__name__)
            return
        with self.trava:
            if gravacao.situacao == "identico":
                self.resultado.identicos_ignorados += 1
            else:
                self.resultado.extraidos += 1
                if gravacao.situacao == "conflito":
                    self.resultado.conflitos.append(gravacao.relativo)


def extrair(analise: Analise, destino: Path, perfil: Perfil,
            controle: Controle | None = None,
            ao_progredir: AoProgredir | None = None) -> Resultado:
    """Extrai os pacotes analisados. Os ZIPs são apenas lidos."""
    controle = controle or Controle()
    destino = Path(destino)
    verificar_destino(analise, destino)
    os.makedirs(caminho_longo(destino), exist_ok=True)

    extracao = _Extracao(analise, destino, perfil, controle, ao_progredir)
    primeiras, outras = _planejar(analise)
    log.info("Extraindo %d ZIPs para %s (perfil %s)", len(primeiras), destino, perfil.chave)
    with ThreadPoolExecutor(max_workers=perfil.tarefas) as executor:
        list(executor.map(extracao.processar, primeiras))
    for entrada in outras:
        if extracao.parar.is_set() or controle.cancelado:
            break
        extracao.processar([entrada])

    resultado = extracao.resultado
    resultado.cancelado = resultado.cancelado or controle.cancelado
    resultado.relatorio = salvar_relatorio(analise, resultado)
    log.info("Extração encerrada: %d extraídos, %d idênticos, %d conflitos, %d falhas",
             resultado.extraidos, resultado.identicos_ignorados,
             len(resultado.conflitos), len(resultado.falhas))
    return resultado
