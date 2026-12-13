# Pendências: Backup de Fotos

Nota de pausa, bloqueios, ideias ainda vagas e o que foi feito recentemente. **O que será feito, e em que ordem,
fica em `docs/fila.md`**, nunca aqui. Item fechado ganha uma linha em "Feitas recentemente" e é fechado em
**todos** os lugares onde aparecia. Datas: a mais próxima de hoje primeiro.

## Legenda dos códigos

- F-01 (conferência da extração pelo usuário)

## Em andamento / próximo passo

- **Onde parou:** extração implementada, 26 testes automatizados passando e aplicativo abrindo no Windows.
- **O que falta:** F-01 (conferência da extração pelo usuário): analisar e extrair um Takeout real para uma
  pasta nova e vazia, e avaliar a aparência. Depois, copiar do modelo do framework os scripts de bloqueio e as
  duas skills de sessão, se ainda não estiverem em `.agents/` e `.claude/skills/`.
- **Não mexer:** os outros três módulos ainda não têm escopo aprovado. O git ainda não foi ligado (aguarda
  decisão do usuário).
- **Como verificar:** `.\.venv\Scripts\python.exe -m pytest` e abrir `iniciar.bat`.
- **Modelo recomendado:** intermediário (conferência e ajustes da extração).

## Bloqueios e dúvidas

| # | O que trava | Item da fila | Quem destrava | Origem (data) |
|---|---|---|---|---|

## Ideias guardadas

Ideia ainda vaga, sem decisão de fazer. Nada aqui é implantado sem o usuário pedir; quando ele decidir, vira
linha no fim de `docs/fila.md`. Anote a data e a frase dele.

## Feitas recentemente

| Data | Item | Commit |
|---|---|---|
| 2026-12-12 | Primeira entrega: estrutura, interface, desempenho, logs, testes e extração | (sem git) |
