"""Controle central de desempenho: perfis, pausa, cancelamento e prioridade."""

from __future__ import annotations

import ctypes
import os
import sys
import threading
from dataclasses import dataclass

# Valores de SetThreadPriority (Windows).
_NORMAL = 0
_ABAIXO_DO_NORMAL = -1
_BAIXA = -2


@dataclass(frozen=True)
class Perfil:
    chave: str
    nome: str
    descricao: str
    tarefas: int          # operações simultâneas
    bloco: int            # bytes lidos por vez, por tarefa
    prioridade: int       # prioridade das threads de trabalho


def _limitar(valor: int, maximo: int) -> int:
    return max(1, min(valor, maximo))


def perfis(nucleos: int | None = None) -> dict[str, Perfil]:
    """Perfis calculados para este computador. Nunca ocupam todos os núcleos."""
    n = nucleos or os.cpu_count() or 2
    mib = 1024 * 1024
    return {
        "economico": Perfil("economico", "Econômico", "Menor uso de CPU e memória",
                            1, mib // 4, _BAIXA),
        "equilibrado": Perfil("equilibrado", "Equilibrado", "Uso moderado dos recursos",
                              _limitar(n // 4, 3), mib, _ABAIXO_DO_NORMAL),
        "rapido": Perfil("rapido", "Rápido", "Mais recursos, com limite de segurança",
                         _limitar(n // 2, 6), 4 * mib, _NORMAL),
    }


PERFIL_PADRAO = "equilibrado"


def aplicar_prioridade(perfil: Perfil) -> None:
    """Ajusta a prioridade da thread atual. Só tem efeito no Windows."""
    if sys.platform != "win32":
        return
    kernel32 = ctypes.windll.kernel32
    kernel32.GetCurrentThread.restype = ctypes.c_void_p
    kernel32.SetThreadPriority.argtypes = [ctypes.c_void_p, ctypes.c_int]
    kernel32.SetThreadPriority(kernel32.GetCurrentThread(), perfil.prioridade)


class Cancelado(Exception):
    """O usuário cancelou a operação."""


class Controle:
    """Pausa, retomada e cancelamento cooperativos entre threads."""

    def __init__(self) -> None:
        self._cancelar = threading.Event()
        self._liberado = threading.Event()
        self._liberado.set()

    def pausar(self) -> None:
        self._liberado.clear()

    def retomar(self) -> None:
        self._liberado.set()

    def cancelar(self) -> None:
        self._cancelar.set()
        self._liberado.set()

    @property
    def pausado(self) -> bool:
        return not self._liberado.is_set()

    @property
    def cancelado(self) -> bool:
        return self._cancelar.is_set()

    def ponto_de_controle(self) -> None:
        """Chamado entre blocos: espera enquanto pausado e interrompe se cancelado."""
        self._liberado.wait()
        if self._cancelar.is_set():
            raise Cancelado()
