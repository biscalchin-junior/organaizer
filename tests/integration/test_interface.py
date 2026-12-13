import subprocess
import sys
import time
from pathlib import Path

import pytest
from conftest import arvore, criar_zip
from PySide6.QtCore import QSettings, QTimer
from PySide6.QtWidgets import QApplication, QPushButton

from app.interface.janela_principal import JanelaPrincipal
from app.interface.tema import FOLHA_DE_ESTILO


@pytest.fixture
def janela(tmp_path):
    aplicacao = QApplication.instance() or QApplication([])
    aplicacao.setStyleSheet(FOLHA_DE_ESTILO)
    janela = JanelaPrincipal(QSettings(str(tmp_path / "pref.ini"), QSettings.Format.IniFormat))
    janela.show()
    yield janela
    janela.close()


def esperar(condicao, limite=30.0):
    fim = time.monotonic() + limite
    while not condicao():
        assert time.monotonic() < fim, "tempo esgotado"
        QApplication.processEvents()
        time.sleep(0.005)


def test_navegacao_e_modulos_futuros_sem_botoes(janela):
    for indice in range(4):
        janela.navegacao.button(indice).click()
        assert janela.paginas.currentIndex() == indice
    for indice in (1, 2, 3):
        assert not janela.paginas.widget(indice).findChildren(QPushButton)


def test_analisar_e_extrair_pela_interface(janela, pastas):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"Takeout/f.jpg": b"abc" * 1000})
    tela = janela.tela_extracao
    assert not tela.botao_extrair.isEnabled()
    tela.origem.campo.setText(str(origem))
    tela.iniciar_analise()
    esperar(lambda: not tela.ocupado)
    assert tela.indicadores["arquivos"].valor.text() == "1"
    tela.destino.campo.setText(str(destino))
    assert tela.botao_extrair.isEnabled()
    tela.iniciar_extracao()
    esperar(lambda: not tela.ocupado)
    assert arvore(destino) == {"Takeout/f.jpg": b"abc" * 1000}
    assert "concluída e verificada" in tela.situacao.text()


def test_interface_responde_e_cancela(janela, pastas):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"g.bin": b"z" * 30_000_000}, comprimir=False)
    tela = janela.tela_extracao
    janela.seletor_perfil.setCurrentIndex(0)
    tela.origem.campo.setText(str(origem))
    tela.iniciar_analise()
    esperar(lambda: not tela.ocupado)
    tela.destino.campo.setText(str(destino))
    tela.iniciar_extracao()
    tela.alternar_pausa()
    batidas = []
    relogio = QTimer()
    relogio.timeout.connect(lambda: batidas.append(1))
    relogio.start(10)
    esperar(lambda: len(batidas) >= 10)    # o laço de eventos segue vivo
    assert tela.ocupado
    tela.cancelar()
    esperar(lambda: not tela.ocupado)
    assert arvore(destino) == {}


def test_modulo_de_extracao_nao_depende_da_interface():
    codigo = ("import sys, app.modules.extraction; "
              "sys.exit(any(m.startswith(('PySide6', 'app.interface')) for m in sys.modules))")
    raiz = Path(__file__).resolve().parents[2]
    assert subprocess.run([sys.executable, "-c", codigo], cwd=raiz).returncode == 0
