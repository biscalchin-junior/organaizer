# Arquitetura

```
app/main.py            ponto de entrada
app/interface/         PySide6: janela, telas, componentes (sem regra de negócio)
app/modules/<modulo>/  regra de negócio; não importa a interface nem outro módulo
app/infrastructure/    desempenho (perfis, pausa, cancelamento), arquivos, logs
tests/                 por módulo, mais integração
```

## Decisões

- **PySide6-Essentials**: traz a interface e o SVG dos ícones sem os módulos extras do Qt.
- **Threads, não processos**: a descompressão libera o GIL, e threads permitem pausar e
  cancelar de forma simples.
- **Sem banco de dados**: a extração não precisa; o relatório em texto basta.
- **Sem `shared/` por enquanto**: nada é usado por dois módulos ainda. Hash e metadados
  passam para lá quando um segundo módulo precisar.
- **Sem Pillow por enquanto**: a extração não abre imagens.
- **Visualizador de imagens**: entra com o primeiro módulo que mostrar imagens.
- **Conflitos em `_conflitos/`**: preserva o nome original e a estrutura, sem substituir nada.
- **Retomada**: repetir a extração compara o que já existe e grava só o que falta.

## Regra para os próximos módulos

Cada módulo expõe funções que recebem um `Perfil`, um `Controle` e um retorno de progresso.
A tela chama essas funções por meio de `interface/trabalhador.py`.
