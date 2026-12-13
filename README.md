# Backup de Fotos

Aplicativo para Windows, local e sem internet, para extrair, organizar, achar duplicatas e
colocar em quarentena fotos e vídeos. Programa novo, sem código do projeto anterior.

| Módulo | Situação |
|---|---|
| Extração do Google Takeout | disponível |
| Organização | ainda não implementado |
| Duplicatas | ainda não implementado |
| Quarentena | ainda não implementado |

## Instalar e abrir

Precisa de Python 3.12 ou mais novo.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\iniciar.bat
```

Também é possível abrir com `.\.venv\Scripts\python.exe -m app.main`.

## Extração sem interface

```powershell
.\.venv\Scripts\python.exe -m app.modules.extraction "D:\Takeout"                # só analisa
.\.venv\Scripts\python.exe -m app.modules.extraction "D:\Takeout" "D:\Fotos"     # extrai
```

## O que a extração faz

- Lê os ZIPs da pasta escolhida (sem subpastas). Nunca os altera nem apaga.
- Confere o CRC de cada arquivo antes (opcional) e durante a extração; depois de gravar,
  relê o arquivo e compara o SHA-256.
- Mantém pastas, álbuns, JSON e a data registrada no ZIP.
- Nunca substitui um arquivo existente. Conteúdo idêntico não é gravado de novo; conteúdo
  diferente com o mesmo nome vai para `_conflitos\<nome do ZIP>\`.
- Só ajusta nomes que o Windows não aceita (ex.: `?`, ponto no fim, `CON`), e informa.
- Avisa sobre numeração de partes faltando e downloads incompletos. **Não há como comprovar
  que a exportação está completa**: se faltarem as últimas partes, nada nos ZIPs revela isso.
- Cancelar não deixa arquivo pela metade. Extrair de novo continua de onde parou.

## Perfis de desempenho

| Perfil | Tarefas simultâneas | Bloco de leitura | Prioridade |
|---|---|---|---|
| Econômico | 1 | 256 KB | baixa |
| Equilibrado | até 3 | 1 MB | abaixo do normal |
| Rápido | até 6 (no máximo metade dos núcleos) | 4 MB | normal |

As tarefas simultâneas são por ZIP: com um único ZIP, a extração usa uma só.

## Logs e relatórios

Em `%LOCALAPPDATA%\BackupDeFotos\` (`logs\` e `relatorios\`).

## Testes

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Usam somente arquivos sintéticos em pastas temporárias.
