"""Dados trocados entre a análise, a extração e quem as chama."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class Entrada:
    """Um arquivo (ou pasta) dentro de um ZIP."""

    pacote: Path
    indice: int            # posição em ZipFile.infolist()
    nome: str              # caminho como está no ZIP
    destino: str           # caminho relativo seguro para o Windows, com "/"
    tamanho: int
    crc: int
    pasta: bool = False


@dataclass
class Problema:
    tipo: str
    pacote: str
    arquivo: str
    detalhe: str


@dataclass
class Pacote:
    caminho: Path
    tamanho: int
    modificado_ns: int
    legivel: bool = True
    entradas: list[Entrada] = field(default_factory=list)


@dataclass
class Analise:
    origem: Path
    pacotes: list[Pacote]
    problemas: list[Problema]
    ausencias: list[str]       # indícios de partes ou downloads faltando
    verificacao_completa: bool
    total_arquivos: int = 0    # caminhos distintos
    tamanho_total: int = 0     # bytes necessários no destino
    repetidos: int = 0         # mesmo caminho e conteúdo em mais de um pacote
    conflitos: int = 0         # mesmo caminho com conteúdo diferente
    midias: int = 0
    metadados: int = 0

    @property
    def tem_problemas(self) -> bool:
        return bool(self.problemas or self.ausencias)


@dataclass
class Progresso:
    etapa: str
    arquivo: str
    bytes_feitos: int
    bytes_total: int


AoProgredir = Callable[[Progresso], None]


@dataclass
class Resultado:
    destino: Path
    extraidos: int = 0
    identicos_ignorados: int = 0
    conflitos: list[str] = field(default_factory=list)   # onde a outra versão foi salva
    falhas: list[Problema] = field(default_factory=list)
    cancelado: bool = False
    interrompido: str = ""      # motivo de parada forçada (ex.: disco cheio)
    relatorio: Path | None = None
