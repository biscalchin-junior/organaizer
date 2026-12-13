# Histórico de mudanças: Backup de Fotos

Cada alteração pedida, **antes → depois**. Entrada nova vai **no topo**, nunca no fim.

Modelo:

```markdown
## AAAA-MM-DD: título curto
- **Pedido:** o que o usuário pediu, com as palavras dele.
- **Antes:** como era.
- **Depois:** como ficou.
- **Onde:** arquivos, rotas e telas.
- **Atenção:** o que pode surpreender quem mexer depois.
```

---

## 2026-12-12: projeto iniciado com o padrão de orientações
- **Pedido:** "roda o /iniciar-projeto", para as três ferramentas (Claude Code, Antigravity e Codex).
- **Antes:** projeto sem orientações para agentes e sem fila de trabalho.
- **Depois:** `AGENTS.md`, `CLAUDE.md`, documentos em `docs/`, bloqueio de arquivos de senha e fila.
- **Onde:** raiz, `docs/`, `.claude/`, `.agents/`, `.codex/`, `.local/`.
- **Atenção:** `.agents/hooks.json` guarda o caminho completo da pasta; se ela mudar de lugar, ajuste.

## 2026-12-12: primeira entrega, com a extração do Google Takeout
- **Pedido:** "criando a nova arquitetura e implementando a primeira entrega funcional".
- **Antes:** pasta vazia.
- **Depois:** aplicativo com navegação entre os quatro módulos, tema escuro, perfis de desempenho, logs,
  testes e extração funcionando. Os outros três módulos só têm tela informativa.
- **Onde:** `app/`, `tests/`, `iniciar.bat`, `README.md`, `docs/arquitetura.md`.
- **Atenção:** conteúdo diferente com o mesmo caminho vai para `_conflitos\` no destino.
