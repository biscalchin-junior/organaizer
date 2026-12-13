"""Sistema de logs e pasta de dados do programa."""

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def pasta_de_dados() -> Path:
    """Logs e relatórios. BFV2_DADOS permite redirecionar (usado nos testes)."""
    base = os.environ.get("BFV2_DADOS")
    if base:
        return Path(base)
    local = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(local) / "BackupDeFotos"


def configurar_logs() -> Path:
    destino = pasta_de_dados() / "logs" / "aplicacao.log"
    destino.parent.mkdir(parents=True, exist_ok=True)
    raiz = logging.getLogger("app")
    if not raiz.handlers:
        manipulador = RotatingFileHandler(
            destino, maxBytes=2_000_000, backupCount=5, encoding="utf-8"
        )
        manipulador.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        raiz.addHandler(manipulador)
        raiz.setLevel(logging.INFO)
    return destino
