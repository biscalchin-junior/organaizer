"""Tela informativa dos módulos ainda não implementados. Sem botões."""

from PySide6.QtWidgets import QVBoxLayout, QWidget

from ..componentes.paineis import Painel, rotulo


class TelaEmDesenvolvimento(QWidget):
    def __init__(self, titulo: str, descricao: str, previsto: list[str]) -> None:
        super().__init__()
        caixa = QVBoxLayout(self)
        caixa.setContentsMargins(28, 24, 28, 24)
        caixa.setSpacing(14)
        caixa.addWidget(rotulo(titulo, "titulo"))
        caixa.addWidget(rotulo(descricao, "subtitulo", True))
        painel = Painel("Ainda não disponível")
        painel.corpo.addWidget(rotulo(
            "Este módulo não foi implementado nesta versão. Nada é lido nem alterado aqui.",
            "aviso", True))
        painel.corpo.addWidget(rotulo("Previsto:", "fraco"))
        for item in previsto:
            painel.corpo.addWidget(rotulo(f"•  {item}", "", True))
        caixa.addWidget(painel)
        caixa.addStretch()
