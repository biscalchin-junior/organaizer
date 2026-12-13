"""Relatório em texto de uma extração, salvo fora da pasta de destino."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from app.infrastructure.registros import pasta_de_dados

from .modelos import Analise, Resultado

AVISO_COMPLETUDE = ("Não é possível comprovar que a exportação do Google está completa: "
                    "os ZIPs não informam quantas partes deveriam existir.")

ROTULOS = {
    "zip_ilegivel": "ZIP ilegível",
    "corrompido": "Arquivo corrompido",
    "inseguro": "Caminho recusado",
    "nome_ajustado": "Nome ajustado para o Windows",
    "falha": "Falha na extração",
}


def salvar_relatorio(analise: Analise, resultado: Resultado) -> Path:
    if resultado.cancelado:
        situacao = "CANCELADA (parcial)"
    elif resultado.interrompido:
        situacao = f"INTERROMPIDA: {resultado.interrompido}"
    else:
        situacao = "concluída com falhas" if resultado.falhas else "concluída"
    linhas = [
        f"Extração {situacao}",
        f"Origem: {analise.origem}",
        f"Destino: {resultado.destino}",
        f"ZIPs: {len(analise.pacotes)}",
        f"Verificação completa antes de extrair: {'sim' if analise.verificacao_completa else 'não'}",
        f"Arquivos gravados: {resultado.extraidos}",
        f"Idênticos já existentes (não gravados de novo): {resultado.identicos_ignorados}",
        f"Conflitos (versão diferente salva à parte): {len(resultado.conflitos)}",
        f"Falhas: {len(resultado.falhas)}",
        "",
        AVISO_COMPLETUDE,
    ]
    if analise.ausencias:
        linhas += ["", "Indícios de partes ausentes:", *analise.ausencias]
    problemas = analise.problemas + resultado.falhas
    if problemas:
        linhas += ["", "Problemas:"]
        linhas += [f"[{ROTULOS.get(p.tipo, p.tipo)}] {p.pacote} :: {p.arquivo} :: {p.detalhe}"
                   for p in problemas]
    if resultado.conflitos:
        linhas += ["", "Conflitos salvos em:", *resultado.conflitos]

    pasta = pasta_de_dados() / "relatorios"
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f"extracao_{datetime.now():%Y-%m-%d_%H-%M-%S_%f}.txt"
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8", errors="replace")
    return caminho
