"""Apenas arquivos sintéticos em pastas temporárias."""

from __future__ import annotations

import hashlib
import os
import zipfile
from pathlib import Path

import pytest

from app.infrastructure.desempenho import perfis

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(autouse=True)
def dados_isolados(tmp_path, monkeypatch):
    monkeypatch.setenv("BFV2_DADOS", str(tmp_path / "dados"))


@pytest.fixture
def perfil():
    return perfis()["equilibrado"]


@pytest.fixture
def pastas(tmp_path):
    origem, destino = tmp_path / "zips", tmp_path / "saida"
    origem.mkdir()
    return origem, destino


def criar_zip(caminho: Path, arquivos: dict[str, bytes], comprimir: bool = True) -> Path:
    modo = zipfile.ZIP_DEFLATED if comprimir else zipfile.ZIP_STORED
    with zipfile.ZipFile(caminho, "w", modo) as arquivo:
        for nome, conteudo in arquivos.items():
            arquivo.writestr(nome, conteudo)
    return caminho


def arvore(pasta: Path) -> dict[str, bytes]:
    return {p.relative_to(pasta).as_posix(): p.read_bytes()
            for p in pasta.rglob("*") if p.is_file()}


def soma(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()
