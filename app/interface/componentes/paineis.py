"""Painéis, blocos de número e seletor de pasta."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QVBoxLayout, QWidget)


def rotulo(texto: str, nome: str = "", quebra: bool = False) -> QLabel:
    etiqueta = QLabel(texto)
    etiqueta.setObjectName(nome)
    etiqueta.setWordWrap(quebra)
    etiqueta.setTextFormat(Qt.TextFormat.PlainText)
    return etiqueta


class Painel(QFrame):
    def __init__(self, titulo: str = "") -> None:
        super().__init__()
        self.setObjectName("painel")
        self.corpo = QVBoxLayout(self)
        self.corpo.setContentsMargins(18, 14, 18, 16)
        self.corpo.setSpacing(10)
        if titulo:
            self.corpo.addWidget(rotulo(titulo, "secao"))


class Indicador(QWidget):
    def __init__(self, legenda: str) -> None:
        super().__init__()
        caixa = QVBoxLayout(self)
        caixa.setContentsMargins(0, 0, 0, 0)
        caixa.setSpacing(0)
        self.valor = rotulo("–", "numero")
        caixa.addWidget(self.valor)
        caixa.addWidget(rotulo(legenda, "fraco"))


class SeletorDePasta(QWidget):
    alterado = Signal(str)

    def __init__(self, instrucao: str) -> None:
        super().__init__()
        self._instrucao = instrucao
        linha = QHBoxLayout(self)
        linha.setContentsMargins(0, 0, 0, 0)
        self.campo = QLineEdit()
        self.campo.setPlaceholderText(instrucao)
        self.campo.textChanged.connect(self.alterado)
        self.botao = QPushButton("Escolher pasta…")
        self.botao.clicked.connect(self._escolher)
        linha.addWidget(self.campo, 1)
        linha.addWidget(self.botao)

    def _escolher(self) -> None:
        pasta = QFileDialog.getExistingDirectory(self, self._instrucao, self.campo.text())
        if pasta:
            self.campo.setText(pasta.replace("/", "\\"))

    @property
    def pasta(self) -> str:
        return self.campo.text().strip().strip('"')
