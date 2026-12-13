"""Leitura dos ZIPs antes da extração. Não grava nada em disco."""

from __future__ import annotations

import logging
import lzma
import re
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.infrastructure.desempenho import Controle, Perfil, aplicar_prioridade

from .modelos import Analise, AoProgredir, Entrada, Pacote, Problema, Progresso
from .nomes import CaminhoInseguro, caminho_seguro, decodificar

log = logging.getLogger(__name__)

# Tudo o que o zipfile pode levantar ao ler um conteúdo danificado ou não suportado.
ERROS_DE_LEITURA = (zipfile.BadZipFile, zlib.error, lzma.LZMAError, EOFError, OSError,
                    RuntimeError, NotImplementedError, ValueError)

_MIDIAS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".heif", ".bmp", ".tif",
           ".tiff", ".dng", ".cr2", ".cr3", ".nef", ".arw", ".raw", ".mp4", ".mov",
           ".m4v", ".avi", ".mkv", ".3gp", ".wmv", ".mpg", ".mpeg", ".webm", ".mp"}

# takeout-20240101T000000Z-001.zip  ou  takeout-20240101T000000Z-3-001.zip
_PARTE = re.compile(r"^(?P<serie>.+)-(?P<num>\d{3})(?: \(\d+\))?\.zip$", re.IGNORECASE)


def listar_zips(origem: Path) -> list[Path]:
    return sorted((p for p in origem.iterdir()
                   if p.is_file() and p.suffix.lower() == ".zip"),
                  key=lambda p: p.name.casefold())


def indicios_de_ausencia(origem: Path, zips: list[Path]) -> list[str]:
    avisos = []
    series: dict[str, set[int]] = {}
    for zip_ in zips:
        achado = _PARTE.match(zip_.name)
        if achado and achado["serie"].lower().startswith("takeout-"):
            series.setdefault(achado["serie"], set()).add(int(achado["num"]))
    for serie, numeros in sorted(series.items()):
        faltando = sorted(set(range(1, max(numeros) + 1)) - numeros)
        if faltando:
            lista = ", ".join(f"{n:03d}" for n in faltando)
            avisos.append(f"Série {serie}: parte(s) {lista} não encontrada(s).")
    incompletos = [p.name for p in origem.iterdir()
                   if p.suffix.lower() in (".crdownload", ".part", ".partial")]
    if incompletos:
        avisos.append("Há download(s) incompleto(s) na pasta: " + ", ".join(sorted(incompletos)))
    return avisos


def _ler_indice(caminho: Path, problemas: list[Problema]) -> Pacote:
    estado = caminho.stat()
    pacote = Pacote(caminho, estado.st_size, estado.st_mtime_ns)
    try:
        with zipfile.ZipFile(caminho) as arquivo:
            for indice, info in enumerate(arquivo.infolist()):
                nome = decodificar(info)
                try:
                    destino = caminho_seguro(nome)
                except CaminhoInseguro as erro:
                    problemas.append(Problema("inseguro", caminho.name, nome, str(erro)))
                    continue
                pasta = info.is_dir()
                if destino != nome.rstrip("/"):
                    problemas.append(Problema("nome_ajustado", caminho.name, nome,
                                              f"será gravado como {destino}"))
                pacote.entradas.append(Entrada(caminho, indice, nome, destino,
                                               info.file_size, info.CRC, pasta))
    except ERROS_DE_LEITURA as erro:
        pacote.legivel = False
        pacote.entradas.clear()
        problemas.append(Problema("zip_ilegivel", caminho.name, "", str(erro)))
    return pacote


def analisar(origem: Path, perfil: Perfil, controle: Controle | None = None,
             ao_progredir: AoProgredir | None = None,
             verificacao_completa: bool = True) -> Analise:
    """Lista, verifica e resume os ZIPs de `origem`.

    Com `verificacao_completa`, todo o conteúdo é lido e o CRC de cada arquivo
    é conferido; sem ela, só o índice de cada ZIP.
    """
    controle = controle or Controle()
    origem = Path(origem)
    zips = listar_zips(origem)
    problemas: list[Problema] = []
    pacotes = []
    for numero, caminho in enumerate(zips, 1):
        controle.ponto_de_controle()
        if ao_progredir:
            ao_progredir(Progresso("Lendo índices", caminho.name, numero, len(zips)))
        pacotes.append(_ler_indice(caminho, problemas))

    if verificacao_completa:
        _verificar_crc(pacotes, perfil, controle, ao_progredir, problemas)

    analise = Analise(origem, pacotes, problemas,
                      indicios_de_ausencia(origem, zips), verificacao_completa)
    _resumir(analise)
    log.info("Análise de %s: %d ZIPs, %d arquivos, %d problemas",
             origem, len(pacotes), analise.total_arquivos, len(problemas))
    return analise


def _verificar_crc(pacotes: list[Pacote], perfil: Perfil, controle: Controle,
                   ao_progredir: AoProgredir | None, problemas: list[Problema]) -> None:
    total = sum(e.tamanho for p in pacotes for e in p.entradas)
    feitos = [0] * len(pacotes)

    def verificar(posicao: int) -> None:
        aplicar_prioridade(perfil)
        pacote = pacotes[posicao]
        if not pacote.entradas:
            return
        with zipfile.ZipFile(pacote.caminho) as arquivo:
            infos = arquivo.infolist()
            for entrada in pacote.entradas:
                if entrada.pasta:
                    continue
                controle.ponto_de_controle()
                try:
                    with arquivo.open(infos[entrada.indice]) as fluxo:
                        while bloco := fluxo.read(perfil.bloco):
                            feitos[posicao] += len(bloco)
                            if ao_progredir:
                                ao_progredir(Progresso("Verificando integridade",
                                                       entrada.nome, sum(feitos), total))
                            controle.ponto_de_controle()
                except ERROS_DE_LEITURA as erro:
                    problemas.append(Problema("corrompido", pacote.caminho.name,
                                              entrada.nome, str(erro) or type(erro).__name__))

    with ThreadPoolExecutor(max_workers=perfil.tarefas) as executor:
        list(executor.map(verificar, range(len(pacotes))))


def _resumir(analise: Analise) -> None:
    corrompidos = {(p.pacote, p.arquivo) for p in analise.problemas if p.tipo == "corrompido"}
    versoes: dict[str, set[tuple[int, int]]] = {}
    for pacote in analise.pacotes:
        for entrada in pacote.entradas:
            if entrada.pasta or (pacote.caminho.name, entrada.nome) in corrompidos:
                continue
            chave = entrada.destino.casefold()
            conteudo = (entrada.tamanho, entrada.crc)
            conhecidas = versoes.setdefault(chave, set())
            if conteudo in conhecidas:
                analise.repetidos += 1
                continue
            if conhecidas:
                analise.conflitos += 1
            else:
                analise.total_arquivos += 1
                sufixo = Path(entrada.destino).suffix.lower()
                analise.midias += sufixo in _MIDIAS
                analise.metadados += sufixo == ".json"
            conhecidas.add(conteudo)
            analise.tamanho_total += entrada.tamanho
