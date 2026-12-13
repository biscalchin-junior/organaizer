"""Gravação segura de um arquivo do ZIP: nunca substitui o que já existe."""

from __future__ import annotations

import hashlib
import os
import time
import uuid
import zipfile
from dataclasses import dataclass
from typing import Callable

from app.infrastructure.arquivos import caminho_longo, dentro_de
from app.infrastructure.desempenho import Controle

from .modelos import Entrada

PREFIXO_TEMPORARIO = ".~bfv2-"
PASTA_DE_CONFLITOS = "_conflitos"


class FalhaDeGravacao(Exception):
    pass


@dataclass
class Gravacao:
    situacao: str      # "extraido", "identico" ou "conflito"
    relativo: str      # onde o conteúdo está, relativo ao destino


def _hash_do_arquivo(caminho: str, bloco: int, controle: Controle) -> str:
    soma = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        while dados := arquivo.read(bloco):
            controle.ponto_de_controle()
            soma.update(dados)
    return soma.hexdigest()


def _candidatos(entrada: Entrada):
    """O lugar original e, se ocupado por outro conteúdo, a área de conflitos."""
    yield entrada.destino
    pacote = entrada.pacote.stem
    yield f"{PASTA_DE_CONFLITOS}/{pacote}/{entrada.destino}"
    for numero in range(2, 1000):
        yield f"{PASTA_DE_CONFLITOS}/{pacote}_{numero}/{entrada.destino}"


def _data_do_zip(info: zipfile.ZipInfo) -> float | None:
    try:
        return time.mktime(info.date_time + (0, 0, -1))
    except (ValueError, OverflowError):
        return None


def gravar(arquivo: zipfile.ZipFile, info: zipfile.ZipInfo, entrada: Entrada, raiz: str,
           bloco: int, controle: Controle, ao_ler: Callable[[int], None]) -> Gravacao:
    """Grava em temporário, confere CRC e SHA-256 e só então dá o nome final."""
    # Já existe um arquivo do mesmo tamanho no lugar: compara antes de gravar,
    # para que repetir uma extração interrompida não reescreva o que está pronto.
    atual = caminho_longo(os.path.join(raiz, *entrada.destino.split("/")))
    if (os.path.isfile(atual) and os.path.getsize(atual) == info.file_size
            and dentro_de(os.path.dirname(os.path.join(raiz, *entrada.destino.split("/"))), raiz)):
        previa = hashlib.sha256()
        with arquivo.open(info) as fluxo:
            while dados := fluxo.read(bloco):
                controle.ponto_de_controle()
                previa.update(dados)
        if _hash_do_arquivo(atual, bloco, controle) == previa.hexdigest():
            ao_ler(info.file_size)
            return Gravacao("identico", entrada.destino)

    temporario = os.path.join(raiz, f"{PREFIXO_TEMPORARIO}{uuid.uuid4().hex}.parcial")
    soma = hashlib.sha256()
    try:
        # O zipfile confere o CRC ao chegar ao fim do conteúdo.
        with arquivo.open(info) as fluxo, open(caminho_longo(temporario), "xb") as saida:
            while dados := fluxo.read(bloco):
                controle.ponto_de_controle()
                saida.write(dados)
                soma.update(dados)
                ao_ler(len(dados))
            saida.flush()
            os.fsync(saida.fileno())
        esperado = soma.hexdigest()
        if _hash_do_arquivo(caminho_longo(temporario), bloco, controle) != esperado:
            raise FalhaDeGravacao("o arquivo gravado difere do conteúdo do ZIP")
        data = _data_do_zip(info)
        if data is not None:
            os.utime(caminho_longo(temporario), (data, data))
        return _publicar(caminho_longo(temporario), entrada, raiz, esperado, bloco, controle)
    finally:
        if os.path.exists(caminho_longo(temporario)):
            os.remove(caminho_longo(temporario))


def _publicar(temporario: str, entrada: Entrada, raiz: str, soma: str,
              bloco: int, controle: Controle) -> Gravacao:
    for relativo in _candidatos(entrada):
        final = os.path.join(raiz, *relativo.split("/"))
        pai = os.path.dirname(final)
        if not dentro_de(pai, raiz):
            raise FalhaDeGravacao("a pasta de destino aponta para fora (link ou junction)")
        try:
            os.makedirs(caminho_longo(pai), exist_ok=True)
        except (FileExistsError, FileNotFoundError, NotADirectoryError):
            continue    # há um arquivo onde deveria haver uma pasta
        longo = caminho_longo(final)
        if not os.path.exists(longo):
            try:
                _renomear_sem_substituir(temporario, longo)
                return Gravacao("extraido" if relativo == entrada.destino else "conflito",
                                relativo)
            except FileExistsError:
                pass    # outra tarefa criou o arquivo agora; compara abaixo
        if os.path.isfile(longo) and _hash_do_arquivo(longo, bloco, controle) == soma:
            return Gravacao("identico", relativo)
    raise FalhaDeGravacao("não foi possível encontrar um nome livre")


def _renomear_sem_substituir(origem: str, destino: str) -> None:
    if os.name == "nt":
        os.rename(origem, destino)    # no Windows falha se o destino existir
    else:
        os.link(origem, destino)      # idem; o temporário é removido por quem chamou
