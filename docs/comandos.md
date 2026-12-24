# Comandos

Só entra aqui o que já funciona. Cada fase acrescenta os seus.

## Primeira vez

Rode da raiz do projeto.

```bash
# Cria o seu .env a partir do exemplo. Só uma vez: rodar de novo apaga o que você preencheu
cp .env.example .env

# Gera uma chave aleatória. Cole o resultado em CPF_HMAC_KEY, no .env
openssl rand -hex 32
```

## Banco de dados

Rode da raiz do projeto, com o Docker Desktop aberto.

```bash
# Sobe o Postgres em segundo plano e espera até ele aceitar conexões
docker compose up -d --wait

# Mostra se o banco está rodando e saudável ("healthy")
docker compose ps

# Mostra os logs do Postgres. Útil quando ele não sobe
docker compose logs postgres

# Abre o terminal do banco para rodar SQL. Para sair, digite \q
docker compose exec postgres psql -U mulejal -d mulejal

# Desliga o Postgres. Os dados continuam guardados
docker compose down

# CUIDADO: desliga e APAGA todos os dados do banco
docker compose down -v
```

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

### Migrations

Também de dentro de `backend/`, com o `.env` criado e o Postgres rodando.

```bash
# Cria ou atualiza as tabelas até a última versão
uv run alembic upgrade head

# Mostra em qual versão o banco está
uv run alembic current

# Lista todas as migrations
uv run alembic history

# Cria uma migration comparando os modelos com o banco. É um rascunho: leia antes de aplicar
uv run alembic revision --autogenerate -m "describe the change"

# Falha se os modelos e o banco estiverem diferentes
# Atenção: não percebe mudança em CHECK, e o --autogenerate também não. Nesse caso, escreva a migration à mão
uv run alembic check

# CUIDADO: desfaz a última migration. Apaga as tabelas que ela criou, com os dados
uv run alembic downgrade -1
```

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
