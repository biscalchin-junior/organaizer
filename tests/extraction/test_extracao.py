import shutil
import threading
import time
import zipfile

import pytest
from conftest import arvore, criar_zip, soma

from app.infrastructure.desempenho import Cancelado, Controle, perfis
from app.modules.extraction import analisar, extrair
from app.modules.extraction import extracao as modulo_extracao
from app.modules.extraction.__main__ import principal

FOTOS = "Takeout/Google Fotos"


def executar(origem, destino, perfil, **opcoes):
    return extrair(analisar(origem, perfil), destino, perfil, **opcoes)


def temporarios(destino):
    return list(destino.rglob(".~bfv2-*"))


@pytest.mark.parametrize("chave", ["economico", "equilibrado", "rapido"])
def test_preserva_estrutura_albuns_e_json(pastas, chave):
    origem, destino = pastas
    um = {f"{FOTOS}/Álbum de Verão/praia.jpg": b"praia" * 1000,
          f"{FOTOS}/Álbum de Verão/metadados.json": b'{"title":"x"}',
          f"{FOTOS}/Photos from 2023/praia.jpg": b"praia" * 1000}
    dois = {f"{FOTOS}/Photos from 2023/video.mp4": bytes(range(256)) * 20000,
            f"{FOTOS}/vazio.txt": b""}
    zips = [criar_zip(origem / "takeout-x-001.zip", um),
            criar_zip(origem / "takeout-x-002.zip", dois)]
    antes = [(soma(z), z.stat().st_mtime_ns) for z in zips]

    resultado = executar(origem, destino, perfis()[chave])

    assert arvore(destino) == {**um, **dois}
    assert (resultado.extraidos, resultado.falhas) == (5, [])
    assert [(soma(z), z.stat().st_mtime_ns) for z in zips] == antes
    assert resultado.relatorio.exists() and destino not in resultado.relatorio.parents


def test_data_do_zip_e_mantida(pastas, perfil):
    origem, destino = pastas
    with zipfile.ZipFile(origem / "a.zip", "w") as arquivo:
        arquivo.writestr(zipfile.ZipInfo("f.jpg", (2019, 5, 4, 10, 30, 0)), b"x")
    executar(origem, destino, perfil)
    assert time.localtime((destino / "f.jpg").stat().st_mtime)[:5] == (2019, 5, 4, 10, 30)


def test_nunca_substitui_e_guarda_a_outra_versao(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "p1.zip", {"d/f.jpg": b"primeira"})
    criar_zip(origem / "p2.zip", {"d/f.jpg": b"segunda!", "d/F.JPG": b"terceira"})
    destino.mkdir()
    (destino / "d").mkdir()
    (destino / "d" / "f.jpg").write_bytes(b"meu arquivo")

    resultado = executar(origem, destino, perfil)

    assert (destino / "d" / "f.jpg").read_bytes() == b"meu arquivo"
    assert sorted(arvore(destino / "_conflitos").values()) == [
        b"primeira", b"segunda!", b"terceira"]
    assert len(resultado.conflitos) == 3 and not resultado.falhas


def test_repetir_nao_duplica(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "p1.zip", {"f.jpg": b"abc", "g.jpg": b"def"})
    criar_zip(origem / "p2.zip", {"f.jpg": b"abc"})
    primeiro = executar(origem, destino, perfil)
    segundo = executar(origem, destino, perfil)
    assert (primeiro.extraidos, primeiro.identicos_ignorados) == (2, 1)
    assert (segundo.extraidos, segundo.identicos_ignorados) == (0, 3)
    assert set(arvore(destino)) == {"f.jpg", "g.jpg"}


def test_arquivo_no_lugar_de_pasta(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"album/f.jpg": b"abc"})
    destino.mkdir()
    (destino / "album").write_bytes(b"sou um arquivo")
    resultado = executar(origem, destino, perfil)
    assert (destino / "album").read_bytes() == b"sou um arquivo"
    assert resultado.conflitos == ["_conflitos/a/album/f.jpg"] and not resultado.falhas


def test_nomes_que_o_windows_nao_aceita(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"álbum. /CON.jpg": b"1", "o que?.jpg": b"2"})
    resultado = executar(origem, destino, perfil)
    assert set(arvore(destino)) == {"álbum/_CON.jpg", "o que_.jpg"}
    assert not resultado.falhas


def test_caminho_longo(pastas, perfil):
    origem, destino = pastas
    nome = "/".join(["pasta_bem_comprida_" * 4] * 4) + "/foto.jpg"
    criar_zip(origem / "a.zip", {nome: b"abc"})
    resultado = executar(origem, destino, perfil)
    assert (resultado.extraidos, resultado.falhas) == (1, [])


def test_corrompido_nao_e_gravado(pastas, perfil):
    origem, destino = pastas
    zip_ = criar_zip(origem / "a.zip", {"ruim.jpg": b"RUIM" * 100, "bom.jpg": b"ok"},
                     comprimir=False)
    dados = bytearray(zip_.read_bytes())
    dados[dados.index(b"RUIM")] ^= 0xFF
    zip_.write_bytes(bytes(dados))

    resultado = executar(origem, destino, perfil)

    assert set(arvore(destino)) == {"bom.jpg"}
    assert [f.arquivo for f in resultado.falhas] == ["ruim.jpg"]
    assert not temporarios(destino)


def test_copia_integra_de_outro_zip_substitui_a_corrompida(pastas, perfil):
    origem, destino = pastas
    ruim = criar_zip(origem / "p1.zip", {"f.jpg": b"FOTO" * 100}, comprimir=False)
    criar_zip(origem / "p2.zip", {"f.jpg": b"FOTO" * 100})
    dados = bytearray(ruim.read_bytes())
    dados[dados.index(b"FOTO")] ^= 0xFF
    ruim.write_bytes(bytes(dados))
    executar(origem, destino, perfil)
    assert arvore(destino) == {"f.jpg": b"FOTO" * 100}


def test_zip_alterado_depois_da_analise(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"f.jpg": b"antes"})
    analise = analisar(origem, perfil)
    criar_zip(origem / "a.zip", {"f.jpg": b"depois"})
    resultado = extrair(analise, destino, perfil)
    assert resultado.falhas and not arvore(destino)


def test_sem_espaco_nada_e_gravado(pastas, perfil, monkeypatch):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"f.jpg": b"x"})
    analise = analisar(origem, perfil)
    monkeypatch.setattr(modulo_extracao, "espaco_livre", lambda _: 0)
    with pytest.raises(modulo_extracao.EspacoInsuficiente):
        extrair(analise, destino, perfil)
    assert not destino.exists()


def test_cancelar_no_meio_nao_deixa_parcial(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"1.bin": b"a" * 100, "2.bin": b"b" * 8_000_000},
              comprimir=False)
    controle = Controle()

    def cancelar_no_segundo(progresso):
        if progresso.arquivo == "2.bin":
            controle.cancelar()

    resultado = executar(origem, destino, perfil, controle=controle,
                         ao_progredir=cancelar_no_segundo)
    assert resultado.cancelado
    assert set(arvore(destino)) == {"1.bin"}
    assert not temporarios(destino)


def test_cancelar_a_analise(pastas, perfil):
    origem, _ = pastas
    criar_zip(origem / "a.zip", {"f.jpg": b"x"})
    controle = Controle()
    controle.cancelar()
    with pytest.raises(Cancelado):
        analisar(origem, perfil, controle)


def test_pausa_e_retomada(pastas, perfil):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"f.jpg": b"x" * 1000})
    analise = analisar(origem, perfil)
    controle = Controle()
    controle.pausar()
    fio = threading.Thread(target=extrair, args=(analise, destino, perfil, controle))
    fio.start()
    fio.join(0.3)
    assert fio.is_alive() and not (destino / "f.jpg").exists()
    controle.retomar()
    fio.join(10)
    assert (destino / "f.jpg").exists()


def test_linha_de_comando(pastas):
    origem, destino = pastas
    criar_zip(origem / "a.zip", {"f.jpg": b"x"})
    assert principal([str(origem), str(destino)]) == 0
    assert (destino / "f.jpg").exists()
    shutil.rmtree(destino)
    (origem / "ruim.zip").write_bytes(b"nada")
    assert principal([str(origem), str(destino)]) == 2
    assert not destino.exists()
