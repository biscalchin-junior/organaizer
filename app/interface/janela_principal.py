"""Janela principal: navegação entre os módulos e perfil de desempenho."""

from __future__ import annotations

from PySide6.QtCore import QAbstractAnimation, QPropertyAnimation, QSettings, QSize, Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QFrame, QGraphicsOpacityEffect,
                               QHBoxLayout, QMainWindow, QMessageBox, QPushButton,
                               QStackedWidget, QVBoxLayout, QWidget)

from app import VERSAO
from app.infrastructure.desempenho import PERFIL_PADRAO, Perfil, perfis

from .componentes.icones import icone
from .componentes.paineis import rotulo
from .telas.em_desenvolvimento import TelaEmDesenvolvimento
from .telas.extracao import TelaExtracao


class JanelaPrincipal(QMainWindow):
    def __init__(self, preferencias: QSettings | None = None) -> None:
        super().__init__()
        self.setWindowTitle("Backup de Fotos")
        self.resize(1100, 760)
        self.setMinimumSize(900, 600)
        self._preferencias = preferencias or QSettings("BackupDeFotos", "BackupDeFotos")
        self._perfis = perfis()

        lateral = QFrame()
        lateral.setObjectName("lateral")
        lateral.setFixedWidth(232)
        menu = QVBoxLayout(lateral)
        menu.setContentsMargins(0, 20, 0, 16)
        menu.setSpacing(2)
        marca = rotulo("  Backup de Fotos", "marca")
        menu.addWidget(marca)
        menu.addSpacing(18)

        self.paginas = QStackedWidget()
        self.tela_extracao = TelaExtracao(self.perfil_atual)
        modulos = [
            ("extracao", "Extração", self.tela_extracao),
            ("organizacao", "Organização  · em breve", TelaEmDesenvolvimento(
                "Organização", "Reunir e renomear fotos e vídeos pela data de captura.",
                ["Reunir arquivos de várias pastas", "Renomear pela data de captura",
                 "Preservar os álbuns"])),
            ("duplicatas", "Duplicatas  · em breve", TelaEmDesenvolvimento(
                "Duplicatas", "Encontrar fotos e vídeos repetidos, sem mover nada.",
                ["Duplicatas exatas (SHA-256)", "Imagens visualmente semelhantes",
                 "Revisão lado a lado"])),
            ("quarentena", "Quarentena  · em breve", TelaEmDesenvolvimento(
                "Quarentena", "Guardar, com possibilidade de restaurar, o que você aprovar.",
                ["Movimentação com conferência de integridade", "Registro das operações",
                 "Restauração individual e em lote"])),
        ]
        self.navegacao = QButtonGroup(self)
        for indice, (chave, nome, tela) in enumerate(modulos):
            self.paginas.addWidget(tela)
            botao = QPushButton(f"  {nome}")
            botao.setObjectName("navegacao")
            botao.setCheckable(True)
            botao.setIcon(icone(chave))
            botao.setIconSize(QSize(20, 20))
            botao.setCursor(Qt.CursorShape.PointingHandCursor)
            self.navegacao.addButton(botao, indice)
            menu.addWidget(botao)
        self.navegacao.button(0).setChecked(True)
        self.navegacao.idClicked.connect(self.ir_para)
        menu.addStretch()

        rodape = QVBoxLayout()
        rodape.setContentsMargins(14, 0, 14, 0)
        rodape.addWidget(rotulo("Desempenho", "fraco"))
        self.seletor_perfil = QComboBox()
        for chave, perfil in self._perfis.items():
            self.seletor_perfil.addItem(perfil.nome, chave)
        salvo = self._preferencias.value("perfil", PERFIL_PADRAO)
        self.seletor_perfil.setCurrentIndex(
            max(0, self.seletor_perfil.findData(salvo if salvo in self._perfis
                                                else PERFIL_PADRAO)))
        self.descricao_perfil = rotulo("", "fraco", True)
        self.seletor_perfil.currentIndexChanged.connect(self._perfil_alterado)
        rodape.addWidget(self.seletor_perfil)
        rodape.addWidget(self.descricao_perfil)
        rodape.addSpacing(10)
        rodape.addWidget(rotulo(f"Versão {VERSAO} · funciona sem internet", "fraco", True))
        menu.addLayout(rodape)
        self._perfil_alterado()

        centro = QWidget()
        linha = QHBoxLayout(centro)
        linha.setContentsMargins(0, 0, 0, 0)
        linha.setSpacing(0)
        linha.addWidget(lateral)
        linha.addWidget(self.paginas, 1)
        self.setCentralWidget(centro)

    def perfil_atual(self) -> Perfil:
        return self._perfis[self.seletor_perfil.currentData()]

    def _perfil_alterado(self) -> None:
        perfil = self.perfil_atual()
        self._preferencias.setValue("perfil", perfil.chave)
        self.descricao_perfil.setText(
            f"{perfil.descricao} ({perfil.tarefas} tarefa(s)). "
            "Vale para a próxima operação.")

    def ir_para(self, indice: int) -> None:
        self.navegacao.button(indice).setChecked(True)
        self.paginas.setCurrentIndex(indice)
        pagina = self.paginas.currentWidget()
        efeito = QGraphicsOpacityEffect(pagina)
        pagina.setGraphicsEffect(efeito)
        animacao = QPropertyAnimation(efeito, b"opacity", pagina)
        animacao.setDuration(160)
        animacao.setStartValue(0.0)
        animacao.setEndValue(1.0)
        animacao.finished.connect(lambda: pagina.setGraphicsEffect(None))
        animacao.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

    def closeEvent(self, evento: QCloseEvent) -> None:
        tela = self.tela_extracao
        if tela.ocupado:
            resposta = QMessageBox.question(
                self, "Operação em andamento",
                "Cancelar a operação e fechar o programa?")
            if resposta != QMessageBox.StandardButton.Yes:
                evento.ignore()
                return
            if tela.trabalhador:
                tela.trabalhador.controle.cancelar()
                tela.trabalhador.wait()
        evento.accept()
