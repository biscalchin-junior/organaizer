"""Uso sem interface: python -m app.modules.extraction ORIGEM [DESTINO]."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.infrastructure.desempenho import PERFIL_PADRAO, perfis
from app.infrastructure.registros import configurar_logs

from . import analisar, extrair
from .relatorio import AVISO_COMPLETUDE, ROTULOS


def principal(argumentos: list[str] | None = None) -> int:
    leitor = argparse.ArgumentParser(description="Extração do Google Takeout")
    leitor.add_argument("origem", type=Path, help="pasta com os ZIPs")
    leitor.add_argument("destino", type=Path, nargs="?", help="sem destino, só analisa")
    leitor.add_argument("--perfil", choices=list(perfis()), default=PERFIL_PADRAO)
    leitor.add_argument("--continuar-com-problemas", action="store_true")
    opcoes = leitor.parse_args(argumentos)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")    # nomes fora da página do console
    configurar_logs()
    perfil = perfis()[opcoes.perfil]

    analise = analisar(opcoes.origem, perfil)
    print(f"ZIPs: {len(analise.pacotes)}  Arquivos: {analise.total_arquivos}  "
          f"Repetidos: {analise.repetidos}  Conflitos: {analise.conflitos}")
    for problema in analise.problemas:
        print(f"[{ROTULOS[problema.tipo]}] {problema.pacote} {problema.arquivo} {problema.detalhe}")
    for aviso in analise.ausencias:
        print(aviso)
    print(AVISO_COMPLETUDE)
    if not analise.pacotes:
        print("Nenhum ZIP encontrado.")
        return 1
    if opcoes.destino is None:
        return 0
    if analise.tem_problemas and not opcoes.continuar_com_problemas:
        print("Há problemas. Repita com --continuar-com-problemas para extrair mesmo assim.")
        return 2

    resultado = extrair(analise, opcoes.destino, perfil)
    print(f"Gravados: {resultado.extraidos}  Falhas: {len(resultado.falhas)}")
    print(f"Relatório: {resultado.relatorio}")
    return 0 if not resultado.falhas else 3


if __name__ == "__main__":
    raise SystemExit(principal())
