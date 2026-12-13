# Já implementado: Backup de Fotos

O que **já existe e funciona hoje**, por área. Leia a seção do assunto antes de começar e atualize a linha no
fim de toda sessão que mude comportamento.

**Situação:** ✅ testado · 🟡 funciona, sem teste automatizado · 🔌 nunca validado com o serviço real · ⛔ esqueleto/incompleto

## Extração do Google Takeout

| Funcionalidade | Situação | Onde (arquivo/rota/tela) | Observação |
|---|---|---|---|
| Análise dos ZIPs (índice, CRC, repetidos, conflitos) | ✅ | `app/modules/extraction/analise.py` | |
| Indícios de partes ausentes e downloads incompletos | 🔌 | `analise.py` | Nomes do Takeout não conferidos com um pacote real |
| Extração sem substituir, com conferência por SHA-256 | ✅ | `extracao.py`, `gravacao.py` | |
| Proteção contra caminhos que saem do destino | ✅ | `nomes.py` | |
| Pausa e cancelamento | ✅ | `app/infrastructure/desempenho.py` | |
| Relatório em texto | ✅ | `relatorio.py` | Em `%LOCALAPPDATA%\BackupDeFotos\relatorios` |
| Uso sem interface | ✅ | `python -m app.modules.extraction` | |
| Takeout real | 🔌 | | Só ZIPs sintéticos até agora |

## Interface e infraestrutura

| Funcionalidade | Situação | Onde (arquivo/rota/tela) | Observação |
|---|---|---|---|
| Navegação entre os quatro módulos | ✅ | `app/interface/janela_principal.py` | |
| Tela de extração | ✅ | `app/interface/telas/extracao.py` | Aparência ainda não conferida pelo usuário |
| Perfis Econômico, Equilibrado e Rápido | ✅ | `app/infrastructure/desempenho.py` | Tarefas simultâneas são por ZIP |
| Logs | 🟡 | `app/infrastructure/registros.py` | |

## Organização, duplicatas e quarentena

| Funcionalidade | Situação | Onde (arquivo/rota/tela) | Observação |
|---|---|---|---|
| Os três módulos | ⛔ | `app/interface/telas/em_desenvolvimento.py` | Só tela informativa |
