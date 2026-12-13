"""Executa uma operação demorada fora da thread da interface."""

from __future__ import annotations

import logging
import threading
import time
from typing import Any, Callable

from PySide6.QtCore import QThread, Signal

from app.infrastructure.desempenho import Cancelado, Controle

log = logging.getLogger(__name__)

_INTERVALO = 0.1    # no máximo 10 atualizações de tela por segundo


class Trabalhador(QThread):
    progresso = Signal(object)
    concluido = Signal(object)
    erro = Signal(str)
    cancelado = Signal()

    def __init__(self, operacao: Callable[[Controle, Callable], Any]) -> None:
        super().__init__()
        self.controle = Controle()
        self._operacao = operacao
        self._ultimo = 0.0
        self._trava = threading.Lock()

    def _informar(self, progresso) -> None:
        with self._trava:
            agora = time.monotonic()
            if agora - self._ultimo < _INTERVALO:
                return
            self._ultimo = agora
        self.progresso.emit(progresso)

    def run(self) -> None:
        try:
            resultado = self._operacao(self.controle, self._informar)
        except Cancelado:
            self.cancelado.emit()
        except Exception as falha:    # fronteira da thread: registra e mostra ao usuário
            log.exception("Operação interrompida")
            self.erro.emit(str(falha))
        else:
            self.concluido.emit(resultado)
