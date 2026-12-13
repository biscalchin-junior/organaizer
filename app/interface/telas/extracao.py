"""Tela do módulo de extração."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QCheckBox, QHBoxLayout, QHeaderView, QMessageBox,
                               QProgressBar, QPushButton, QScrollArea, QTreeWidget,
                               QTreeWidgetItem, QVBoxLayout, QWidget)

from app.infrastructure.arquivos import dentro_de, formatar_tamanho
from app.infrastructure.desempenho import Perfil
from app.modules.extraction import Analise, Progresso, Resultado, analisar, extrair
from app.modules.extraction.extracao import EspacoInsuficiente, verificar_destino
from app.modules.extraction.relatorio import AVISO_COMPLETUDE, ROTULOS

from ..componentes.paineis import Indicador, Painel, SeletorDePasta, rotulo
from ..trabalhador import Trabalhador

_LIMITE_NA_LISTA = 500


class TelaExtracao(QWidget):
    def __init__(self, perfil_atual: Callable[[], Perfil]) -> None:
        super().__init__()
        self._perfil_atual = perfil_atual
        self.analise: Analise | None = None
        self.resultado: Resultado | None = None
        self.trabalhador: Trabalhador | None = None
        self._montar()
        self._atualizar_botoes()

    # ---------------------------------------------------------------- montagem
    def _montar(self) -> None:
        externo = QVBoxLayout(self)
        externo.setContentsMargins(0, 0, 0, 0)
        rolagem = QScrollArea()
        rolagem.setWidgetResizable(True)
        conteudo = QWidget()
        rolagem.setWidget(conteudo)
        externo.addWidget(rolagem, 1)

        caixa = QVBoxLayout(conteudo)
        caixa.setContentsMargins(28, 24, 28, 16)
        caixa.setSpacing(14)
        caixa.addWidget(rotulo("Extração do Google Takeout", "titulo"))
        caixa.addWidget(rotulo(
            "Reúne o conteúdo dos ZIPs preservando pastas, álbuns e arquivos JSON. "
            "Os ZIPs originais não são alterados.", "subtitulo", True))

        origem = Painel("1. Pasta com os arquivos ZIP")
        self.origem = SeletorDePasta("Onde estão os ZIPs do Takeout")
        self.origem.alterado.connect(self._descartar_analise)
        origem.corpo.addWidget(self.origem)
        linha = QHBoxLayout()
        self.completa = QCheckBox("Verificar todo o conteúdo dos ZIPs (mais lento, recomendado)")
        self.completa.setChecked(True)
        self.completa.toggled.connect(self._descartar_analise)
        self.botao_analisar = QPushButton("Analisar")
        self.botao_analisar.setObjectName("principal")
        self.botao_analisar.clicked.connect(self.iniciar_analise)
        linha.addWidget(self.completa)
        linha.addStretch()
        linha.addWidget(self.botao_analisar)
        origem.corpo.addLayout(linha)
        caixa.addWidget(origem)

        resumo = Painel("2. Resumo da análise")
        numeros = QHBoxLayout()
        self.indicadores = {}
        for chave, legenda in (("zips", "ZIPs"), ("arquivos", "Arquivos"),
                               ("midias", "Fotos e vídeos"), ("tamanho", "Espaço necessário"),
                               ("repetidos", "Repetidos entre ZIPs"), ("problemas", "Alertas")):
            self.indicadores[chave] = Indicador(legenda)
            numeros.addWidget(self.indicadores[chave])
        resumo.corpo.addLayout(numeros)
        self.nota = rotulo("Nenhuma análise feita.", "fraco", True)
        resumo.corpo.addWidget(self.nota)
        self.lista = QTreeWidget()
        self.lista.setHeaderLabels(["Tipo", "ZIP", "Arquivo", "Detalhe"])
        self.lista.setRootIsDecorated(False)
        self.lista.setAlternatingRowColors(True)
        self.lista.setMinimumHeight(150)
        self.lista.header().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        for coluna, largura in enumerate((190, 180, 260)):
            self.lista.setColumnWidth(coluna, largura)
        self.lista.hide()
        resumo.corpo.addWidget(self.lista)
        caixa.addWidget(resumo)

        destino = Painel("3. Pasta de destino")
        self.destino = SeletorDePasta("Para onde extrair")
        self.destino.alterado.connect(self._atualizar_botoes)
        destino.corpo.addWidget(self.destino)
        linha = QHBoxLayout()
        self.botao_relatorio = QPushButton("Abrir relatório")
        self.botao_relatorio.clicked.connect(self._abrir_relatorio)
        self.botao_extrair = QPushButton("Extrair")
        self.botao_extrair.setObjectName("principal")
        self.botao_extrair.clicked.connect(self.confirmar_extracao)
        linha.addStretch()
        linha.addWidget(self.botao_relatorio)
        linha.addWidget(self.botao_extrair)
        destino.corpo.addLayout(linha)
        caixa.addWidget(destino)
        caixa.addStretch()

        # Progresso fixo no rodapé, sempre visível.
        rodape = QVBoxLayout()
        rodape.setContentsMargins(28, 4, 28, 18)
        self.situacao = rotulo("Pronto.", "fraco")
        self.situacao.setMinimumWidth(1)    # nomes longos não esticam a janela
        self.barra = QProgressBar()
        self.barra.setRange(0, 1000)
        self.barra.setTextVisible(False)
        linha = QHBoxLayout()
        linha.addWidget(self.barra, 1)
        self.botao_pausar = QPushButton("Pausar")
        self.botao_pausar.clicked.connect(self.alternar_pausa)
        self.botao_cancelar = QPushButton("Cancelar")
        self.botao_cancelar.clicked.connect(self.cancelar)
        linha.addWidget(self.botao_pausar)
        linha.addWidget(self.botao_cancelar)
        rodape.addWidget(self.situacao)
        rodape.addLayout(linha)
        externo.addLayout(rodape)

    # ------------------------------------------------------------------ estado
    @property
    def ocupado(self) -> bool:
        return self.trabalhador is not None

    def _atualizar_botoes(self) -> None:
        livre = not self.ocupado
        for widget in (self.origem, self.destino, self.completa):
            widget.setEnabled(livre)
        self.botao_analisar.setEnabled(livre and bool(self.origem.pasta))
        self.botao_extrair.setEnabled(livre and self.analise is not None
                                      and bool(self.destino.pasta))
        self.botao_relatorio.setEnabled(livre and self.resultado is not None)
        self.botao_pausar.setEnabled(not livre)
        self.botao_cancelar.setEnabled(not livre)

    def _descartar_analise(self) -> None:
        if self.analise is not None:
            self.analise = None
            for indicador in self.indicadores.values():
                indicador.valor.setText("–")
            self.lista.hide()
            self.nota.setText("A origem mudou. Analise novamente.")
        self._atualizar_botoes()

    def _iniciar(self, operacao, ao_concluir) -> None:
        self.trabalhador = Trabalhador(operacao)
        self.trabalhador.progresso.connect(self._mostrar_progresso)
        self.trabalhador.concluido.connect(ao_concluir)
        self.trabalhador.erro.connect(self._mostrar_erro)
        self.trabalhador.cancelado.connect(self._mostrar_cancelamento)
        self.trabalhador.finished.connect(self._encerrar)
        self.barra.setRange(0, 0)    # indeterminada até a primeira medida
        self._atualizar_botoes()
        self.trabalhador.start()

    def _encerrar(self) -> None:
        self.trabalhador.wait()
        self.trabalhador = None
        self.botao_pausar.setText("Pausar")
        if self.barra.maximum() == 0:
            self.barra.setRange(0, 1000)
            self.barra.setValue(0)
        self._atualizar_botoes()

    def _mostrar_progresso(self, progresso: Progresso) -> None:
        if self.trabalhador and self.trabalhador.controle.pausado:
            return
        self.barra.setRange(0, 1000)
        fracao = progresso.bytes_feitos / progresso.bytes_total if progresso.bytes_total else 1
        self.barra.setValue(int(min(fracao, 1) * 1000))
        self.situacao.setText(f"{progresso.etapa}: {progresso.arquivo}")

    def _mostrar_cancelamento(self) -> None:
        self.situacao.setText("Operação cancelada.")

    def _mostrar_erro(self, mensagem: str) -> None:
        self.situacao.setText("A operação parou com erro.")
        QMessageBox.critical(self, "Erro", mensagem)

    def alternar_pausa(self) -> None:
        if not self.trabalhador:
            return
        controle = self.trabalhador.controle
        if controle.pausado:
            controle.retomar()
            self.botao_pausar.setText("Pausar")
        else:
            controle.pausar()
            self.botao_pausar.setText("Retomar")
            self.situacao.setText("Pausado.")

    def cancelar(self) -> None:
        if self.trabalhador:
            self.situacao.setText("Cancelando…")
            self.trabalhador.controle.cancelar()

    # ----------------------------------------------------------------- análise
    def iniciar_analise(self) -> None:
        origem = Path(self.origem.pasta)
        if not origem.is_dir():
            QMessageBox.warning(self, "Pasta não encontrada", "Escolha uma pasta existente.")
            return
        self._descartar_analise()
        self.resultado = None
        perfil, completa = self._perfil_atual(), self.completa.isChecked()
        self._iniciar(lambda controle, informar: analisar(origem, perfil, controle,
                                                         informar, completa),
                      self._mostrar_analise)

    def _mostrar_analise(self, analise: Analise) -> None:
        self.barra.setRange(0, 1000)
        self.barra.setValue(1000)
        self.situacao.setText("Análise concluída.")
        if not analise.pacotes:
            self.nota.setText("Nenhum arquivo ZIP encontrado nesta pasta.")
            return
        self.analise = analise
        alertas = len(analise.problemas) + len(analise.ausencias)
        for chave, valor in (("zips", len(analise.pacotes)), ("arquivos", analise.total_arquivos),
                             ("midias", analise.midias),
                             ("tamanho", formatar_tamanho(analise.tamanho_total)),
                             ("repetidos", analise.repetidos), ("problemas", alertas)):
            self.indicadores[chave].valor.setText(str(valor))

        notas = [f"{analise.metadados} arquivo(s) JSON de metadados."]
        if analise.conflitos:
            notas.append(f"{analise.conflitos} arquivo(s) têm o mesmo caminho e conteúdo "
                         "diferente: a outra versão será salva em _conflitos.")
        if not analise.verificacao_completa:
            notas.append("O conteúdo ainda não foi verificado; isso ocorrerá na extração.")
        notas.append(AVISO_COMPLETUDE)
        self.nota.setText("\n".join(notas))
        self._preencher_lista([("Parte ausente (indício)", "", "", a) for a in analise.ausencias]
                              + [(ROTULOS[p.tipo], p.pacote, p.arquivo, p.detalhe)
                                 for p in analise.problemas])

    def _preencher_lista(self, linhas: list[tuple[str, str, str, str]]) -> None:
        self.lista.clear()
        for linha in linhas[:_LIMITE_NA_LISTA]:
            item = QTreeWidgetItem(list(linha))
            for coluna, texto in enumerate(linha):
                item.setToolTip(coluna, texto)
            self.lista.addTopLevelItem(item)
        if len(linhas) > _LIMITE_NA_LISTA:
            self.lista.addTopLevelItem(QTreeWidgetItem(
                [f"… e mais {len(linhas) - _LIMITE_NA_LISTA} (veja o relatório)"]))
        self.lista.setVisible(bool(linhas))

    # ---------------------------------------------------------------- extração
    def confirmar_extracao(self) -> None:
        analise, destino = self.analise, Path(self.destino.pasta)
        if analise is None:
            return
        if not destino.is_absolute() or destino.is_file():
            QMessageBox.warning(self, "Destino inválido", "Escolha uma pasta de destino.")
            return
        if dentro_de(str(destino), str(analise.origem)) and dentro_de(str(analise.origem),
                                                                     str(destino)):
            QMessageBox.warning(self, "Destino inválido",
                                "Escolha um destino diferente da pasta dos ZIPs.")
            return
        try:
            verificar_destino(analise, destino)
        except (EspacoInsuficiente, OSError) as falha:
            QMessageBox.warning(self, "Destino indisponível", str(falha))
            return

        texto = (f"Extrair {analise.total_arquivos} arquivo(s), "
                 f"{formatar_tamanho(analise.tamanho_total)}, para:\n{destino}\n\n"
                 "Nenhum arquivo existente será substituído.")
        if analise.tem_problemas:
            texto += (f"\n\nATENÇÃO: há {len(analise.problemas) + len(analise.ausencias)} "
                      "alerta(s). Itens ilegíveis ou recusados não serão extraídos. "
                      "Deseja continuar mesmo assim?")
        if destino.is_dir() and any(os.scandir(destino)):
            texto += "\n\nA pasta de destino já contém itens."
        if self._perguntar("Confirmar extração", texto):
            self.iniciar_extracao()

    def _perguntar(self, titulo: str, texto: str) -> bool:
        caixa = QMessageBox(QMessageBox.Icon.Question, titulo, texto, parent=self)
        sim = caixa.addButton("Continuar", QMessageBox.ButtonRole.AcceptRole)
        nao = caixa.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
        caixa.setDefaultButton(nao)
        caixa.exec()
        return caixa.clickedButton() is sim

    def iniciar_extracao(self) -> None:
        analise, destino = self.analise, Path(self.destino.pasta)
        perfil = self._perfil_atual()
        self.resultado = None
        self._iniciar(lambda controle, informar: extrair(analise, destino, perfil,
                                                        controle, informar),
                      self._mostrar_resultado)

    def _mostrar_resultado(self, resultado: Resultado) -> None:
        self.resultado = resultado
        self.barra.setRange(0, 1000)
        if resultado.cancelado:
            titulo = "Extração cancelada. O que já foi gravado permanece no destino."
        elif resultado.interrompido:
            titulo = resultado.interrompido
        else:
            self.barra.setValue(1000)
            titulo = ("Extração concluída com falhas." if resultado.falhas
                      else "Extração concluída e verificada.")
        self.situacao.setText(
            f"{titulo}  Gravados: {resultado.extraidos} · já existentes: "
            f"{resultado.identicos_ignorados} · conflitos: {len(resultado.conflitos)} · "
            f"falhas: {len(resultado.falhas)}")
        if resultado.falhas:
            self._preencher_lista([(ROTULOS[p.tipo], p.pacote, p.arquivo, p.detalhe)
                                   for p in resultado.falhas])

    def _abrir_relatorio(self) -> None:
        if self.resultado and self.resultado.relatorio:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.resultado.relatorio)))
