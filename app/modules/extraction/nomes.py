"""Nomes dentro do ZIP: codificação e segurança dos caminhos no Windows."""

from __future__ import annotations

import re
import zipfile

_PROIBIDOS = re.compile(r'[<>:"|?*\x00-\x1f]')
_RESERVADOS = {"CON", "PRN", "AUX", "NUL",
               *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


class CaminhoInseguro(ValueError):
    """O nome tentaria gravar fora da pasta de destino."""


def decodificar(info: zipfile.ZipInfo) -> str:
    """ZIPs sem a marca de UTF-8 são lidos como cp437; recupera os acentos."""
    if info.flag_bits & 0x800:
        return info.filename
    try:
        return info.filename.encode("cp437").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return info.filename


def caminho_seguro(nome: str) -> str:
    """Devolve o caminho relativo gravável no Windows, mantendo a estrutura.

    Só altera o que o Windows não consegue armazenar (caracteres proibidos,
    ponto ou espaço no fim, nomes reservados).
    """
    nome = nome.replace("\\", "/")
    if nome.startswith("/") or re.match(r"^[A-Za-z]:", nome):
        raise CaminhoInseguro("caminho absoluto dentro do ZIP")
    partes = []
    for parte in nome.split("/"):
        if parte in ("", "."):
            continue
        if parte == "..":
            raise CaminhoInseguro("o caminho usa '..' para sair da pasta de destino")
        limpa = _PROIBIDOS.sub("_", parte).rstrip(" .") or "_"
        if limpa.split(".")[0].rstrip().upper() in _RESERVADOS:
            limpa = "_" + limpa
        partes.append(limpa)
    if not partes:
        raise CaminhoInseguro("nome vazio")
    return "/".join(partes)
