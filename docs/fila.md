# Fila de trabalho — Backup de Fotos

> Esta é **a fila** do projeto: a ordem do que será feito. Todo trabalho decidido mora aqui;
> `docs/PENDENCIAS.md` guarda só a nota de pausa, bloqueios, ideias ainda vagas e o que foi feito recentemente.
> Para retomar numa sessão nova:
> *"Continue o docs/fila.md: faça o item F-xx (do que se trata, em poucas palavras)."*

## Legenda dos códigos

- F-01 (conferência da extração pelo usuário)
- F-02 (módulo de organização de fotos e vídeos)
- F-03 (módulo localizador de duplicatas)
- F-04 (módulo de quarentena)
- R0 (risco de leitura e diagnóstico)
- R2 (risco de funcionalidade comum)
- R3 (risco de regra crítica ou dado sensível)
- R4 (risco de exclusão, produção, migração destrutiva ou credencial)

## Regras da fila (valem para o usuário e para o agente)

1. **Um item `andando` por vez.** Antes de pegar outro, o atual vira `feito` ou `pausado` (com uma linha de onde parou).
2. **Coisa nova vai para o FIM da fila.** Ideia, bug ou "e se a gente…" que aparecer no meio de um item entra como
   linha nova no final da tabela, com a data de hoje e situação `aberto`, e a sessão volta ao item atual. Sem exceção
   de "é rapidinho".
3. **Só fura a fila** (entra no lugar do `andando`) se for: (a) perda ou corrupção de dinheiro ou dado; (b) vazamento
   de dado entre pessoas; (c) produção fora do ar; (d) prazo de terceiro que não espera. Anote em "Furos de fila"
   com o motivo. Em dúvida o agente pergunta "fura a fila ou vai para o fim?" (padrão: fim).
4. **Escopo antes de codar.** Situações, nesta ordem: `aberto` (sem escopo) → `escopado` (escopo aprovado e gravado,
   pronto para implementar) → `andando` → `pausado` → `feito`. A sessão que pega um item `aberto` começa por
   `/escopo`. **Só se implementa item `escopado`.** Bug óbvio, ajuste de texto e de estilo dispensam o escopo: marque
   `escopado` e escreva "dispensa" na Observação.
5. **Uma sessão por item.** Terminou, `/clear` (ou conversa nova, conforme a ferramenta). Ao abrir, ler só o item e o doc dele.
6. **Fechou um item:** situação `feito`, data na Observação, e **um commit só dele**, com o ID no título (`F-04`) e
   a nota de andamento no corpo.
7. **Ideia vaga** (sem dono nem prazo) não entra na fila: fica em `docs/PENDENCIAS.md`. Vira linha aqui quando o
   usuário decidir fazer.
8. **Risco:** todo item traz a classificação de risco R0 a R4 (ver `AGENTS.md`, "Regras do framework e risco").
   Na dúvida, o agente propõe e o usuário confirma no `/escopo`. Os riscos abaixo são propostas.

## A fila

| ID | Item | Detalhe (escopo/tema) | Risco | Modelo | Situação | Criado | Observação |
|---|---|---|---|---|---|---|---|
| F-01 | Conferir a extração | Testar com um Takeout real e avaliar a aparência | R2 | intermediário | pausado | 2026-12-12 | Implementada e testada só com arquivos sintéticos; falta a conferência do usuário |
| F-02 | Organização | Reunir arquivos, renomear pela data de captura, preservar álbuns | R3 | mais capaz | aberto | 2026-12-12 | Move e renomeia arquivos do usuário |
| F-03 | Duplicatas | Exatas (SHA-256), semelhantes e revisão lado a lado, sem mover nada; inclui o visualizador de imagens | R2 | mais capaz | aberto | 2026-12-12 | Define o que será sugerido para a quarentena |
| F-04 | Quarentena | Mover o que foi aprovado, conferir integridade, registrar e restaurar | R4 | mais capaz | aberto | 2026-12-12 | Entre discos diferentes, remove o original depois de copiar |

## Furos de fila

(nenhum até agora)
