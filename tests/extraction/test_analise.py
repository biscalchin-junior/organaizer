from conftest import criar_zip

from app.modules.extraction import analisar

BASE = "Takeout/Google Fotos"


def test_resumo_repetidos_e_conflitos(pastas, perfil):
    origem, _ = pastas
    criar_zip(origem / "takeout-20240101T000000Z-001.zip",
              {f"{BASE}/a.jpg": b"a" * 100, f"{BASE}/a.jpg.json": b"{}"})
    criar_zip(origem / "takeout-20240101T000000Z-002.zip",
              {f"{BASE}/a.jpg": b"a" * 100, f"{BASE}/a.jpg.json": b'{"x":1}'})
    analise = analisar(origem, perfil)
    assert (analise.total_arquivos, analise.repetidos, analise.conflitos) == (2, 1, 1)
    assert (analise.midias, analise.metadados) == (1, 1)
    assert not analise.tem_problemas


def test_zip_ilegivel_e_truncado(pastas, perfil):
    origem, _ = pastas
    (origem / "lixo.zip").write_bytes(b"isto nao e um zip")
    inteiro = criar_zip(origem / "bom.zip", {"a.jpg": b"a" * 5000}, comprimir=False)
    (origem / "cortado.zip").write_bytes(inteiro.read_bytes()[:2000])
    analise = analisar(origem, perfil)
    ilegiveis = sorted(p.pacote for p in analise.problemas if p.tipo == "zip_ilegivel")
    assert ilegiveis == ["cortado.zip", "lixo.zip"]
    assert analise.total_arquivos == 1


def corromper(zip_, marca: bytes) -> None:
    dados = bytearray(zip_.read_bytes())
    dados[dados.index(marca)] ^= 0xFF
    zip_.write_bytes(bytes(dados))


def test_crc_errado_e_identificado(pastas, perfil):
    origem, _ = pastas
    zip_ = criar_zip(origem / "a.zip", {"ruim.jpg": b"CONTEUDO-RUIM" * 50,
                                        "bom.jpg": b"ok"}, comprimir=False)
    corromper(zip_, b"CONTEUDO-RUIM")
    analise = analisar(origem, perfil)
    assert [(p.tipo, p.arquivo) for p in analise.problemas] == [("corrompido", "ruim.jpg")]
    assert analise.total_arquivos == 1
    assert not analisar(origem, perfil, verificacao_completa=False).problemas


def test_partes_ausentes_e_download_incompleto(pastas, perfil):
    origem, _ = pastas
    for numero in ("001", "004"):
        criar_zip(origem / f"takeout-20240101T000000Z-3-{numero}.zip", {f"{numero}.jpg": b"x"})
    (origem / "outro.crdownload").write_bytes(b"")
    avisos = " ".join(analisar(origem, perfil).ausencias)
    assert "002, 003" in avisos
    assert "outro.crdownload" in avisos


def test_caminhos_perigosos_sao_recusados(pastas, perfil):
    origem, _ = pastas
    criar_zip(origem / "a.zip", {"../fora.jpg": b"1", "/raiz.jpg": b"2",
                                 "C:/x.jpg": b"3", "ok.jpg": b"4"})
    analise = analisar(origem, perfil)
    assert sum(p.tipo == "inseguro" for p in analise.problemas) == 3
    assert analise.total_arquivos == 1
