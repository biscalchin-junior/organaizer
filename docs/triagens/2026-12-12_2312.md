# Triagem de adoção do framework — revisão 1
Versão da tabela: PERFIS v0.10.0 (não calibrada) · Data: 2026-12-12 23:12 · Modo: existente
Mudou desde a revisão anterior: primeira revisão

## Legenda dos códigos
Fontes do FRAMEWORK-AGENTES-IA (não estão neste projeto): PERFIS v0.10.0; `core/` na versão 2.0.0-alpha.3 do framework.

- `fato 1` — Autenticação
- `fato 2` — Pagamento ou valor monetário
- `fato 3` — Dado pessoal
- `fato 4` — Produção ativa
- `fato 5` — Migração de banco
- `fato 6` — Dinheiro de terceiros
- `fato 7` — Dado pessoal sensível
- `fato 8` — Frentes paralelas

| # | Fato | Resposta (sim/não/não sei) | Evidência (arquivo, comando ou "declarada") |
|---|---|---|---|
| 1 | Autenticação | não | Busca em `app/` sem login nem token; `requirements.txt` só com PySide6-Essentials e pytest |
| 2 | Pagamento ou valor monetário | não | Mesma busca e dependências |
| 3 | Dado pessoal | sim | Declarada: o programa será liberado para terceiros. `README.md`: extrai fotos, vídeos e JSON do Google Takeout |
| 4 | Produção ativa | não | Declarada: ainda não liberado ("será liberado"); nenhuma configuração de publicação |
| 5 | Migração de banco | não | Não há banco nem pasta de migrações |
| 6 | Dinheiro de terceiros | não | Nada em `app/` nem nas dependências |
| 7 | Dado pessoal sensível | não | Declarada. Evidência contrária: o usuário respondeu "sim" à pergunta "grava ou vai gravar" e, perguntado qual dado, disse que o reconhecimento facial "talvez" seja escopado no futuro. Busca em `app/`, `docs/` e `README.md` não achou biometria nem catálogo de pessoas |
| 8 | Frentes paralelas | não | Declarada: um agente por vez; `.local/sessoes-ativas.md` sem reservas; a pasta não é repositório git |

**Perfil recomendado:** padrão
**Fatos que determinaram:** fato 3 (Dado pessoal): o programa vai tratar fotos e metadados de outras pessoas quando for liberado.
**Fato decisivo:** fato 3 (Dado pessoal). Fotos, vídeos e JSON (datas, local, pessoas) de quem usar o programa, gravados na pasta de destino escolhida no computador da própria pessoa.
**Ressalvas:**
- O fato 3 é leitura cautelosa: o programa roda sem internet e o autor não recebe dados de ninguém.
- Se o reconhecimento facial entrar em escopo, refazer a triagem antes de implementar (o fato 7 tende a virar "sim").
- Próximo passo: `/conformidade` para medir o que falta no perfil Padrão.
**Decisão final do usuário:** perfil Padrão (2026-12-12).
