"""Operações de sistema de arquivos com os cuidados do Windows."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def caminho_longo(caminho: Path | str) -> str:
    """Prefixo \\\\?\\ para ultrapassar o limite de 260 caracteres do Windows."""
    texto = os.path.abspath(caminho)
    if sys.platform != "win32" or texto.startswith("\\\\?\\"):
        return texto
    if texto.startswith("\\\\"):
        return "\\\\?\\UNC\\" + texto[2:]
    return "\\\\?\\" + texto


def espaco_livre(caminho: Path) -> int:
    """Bytes livres no volume de `caminho`, mesmo que a pasta ainda não exista."""
    atual = Path(os.path.abspath(caminho))
    while not atual.exists() and atual != atual.parent:
        atual = atual.parent
    return shutil.disk_usage(atual).free


def dentro_de(caminho: str, base: str) -> bool:
    """Verdadeiro se `caminho`, resolvidos links e junctions, continua dentro de `base`."""
    real = os.path.normcase(os.path.realpath(caminho))
    raiz = os.path.normcase(os.path.realpath(base))
    return real == raiz or real.startswith(raiz.rstrip("\\/") + os.sep)


def formatar_tamanho(bytes_: int) -> str:
    valor = float(bytes_)
    for unidade in ("B", "KB", "MB", "GB"):
        if valor < 1024:
            return f"{valor:.0f} {unidade}" if unidade == "B" else f"{valor:.1f} {unidade}"
        valor /= 1024
    return f"{valor:.2f} TB"
