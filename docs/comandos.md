# Comandos

Só entra aqui o que já funciona. Cada fase acrescenta os seus.

## Backend

Rode de dentro da pasta `backend/`.

```bash
# Entra na pasta do backend (a partir da raiz do projeto)
cd backend

# Instala as versões exatas do uv.lock. Use depois de clonar ou de um git pull
uv sync

# Procura erros no código sem executá-lo (lint). Só mostra, não altera nada
uv run ruff check

# Igual ao anterior, mas corrige sozinho o que for seguro corrigir
uv run ruff check --fix

# Formata o código: espaços, aspas e quebras de linha. Altera os arquivos
uv run ruff format

# Roda todos os testes. Enquanto não houver nenhum, mostra "no tests ran"
uv run pytest

# Roda só os testes com "score" no nome (troque pela palavra que quiser)
uv run pytest -k score
```

`uv run` executa o comando dentro do ambiente do projeto, sem precisar ativar o `.venv`.

### Dependências

```bash
# Adiciona uma biblioteca que o sistema usa para funcionar
uv add nome-da-biblioteca

# Adiciona uma ferramenta usada só no desenvolvimento, como o pytest
uv add --dev nome-da-ferramenta
```

Os dois atualizam o `pyproject.toml` e o `uv.lock`. Os dois arquivos entram no commit.

## Git

Rode da raiz do projeto.

```bash
# Mostra quais arquivos mudaram e quais já estão prontos para o commit
git status

# Mostra o que mudou, linha por linha. Não mostra arquivos novos
git diff

# Escolhe os arquivos do commit, um a um (evite "git add .")
git add caminho/do/arquivo

# Mostra exatamente o que vai entrar no commit
git diff --staged

# Grava o commit
git commit -m "tipo: mensagem em inglês"
```
