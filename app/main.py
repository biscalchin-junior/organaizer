"""Ponto de entrada da aplicação: python -m app.main"""

from __future__ import annotations

import logging
import sys

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtWidgets import QApplication

from app.infrastructure.registros import configurar_logs
from app.interface.janela_principal import JanelaPrincipal
from app.interface.tema import FOLHA_DE_ESTILO


def principal() -> int:
    configurar_logs()
    log = logging.getLogger("app")
    sys.excepthook = lambda tipo, valor, rastro: log.critical(
        "Erro não tratado", exc_info=(tipo, valor, rastro))

    aplicacao = QApplication.instance() or QApplication(sys.argv)
    aplicacao.setStyle("Fusion")
    aplicacao.setStyleSheet(FOLHA_DE_ESTILO)
    # Botões e diálogos do próprio Qt em português.
    tradutor = QTranslator(aplicacao)
    if tradutor.load(QLocale("pt_BR"), "qtbase", "_",
                     QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        aplicacao.installTranslator(tradutor)

    janela = JanelaPrincipal()
    janela.show()
    log.info("Aplicação iniciada")
    return aplicacao.exec()


if __name__ == "__main__":
    raise SystemExit(principal())
