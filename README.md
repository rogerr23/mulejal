# Mulejal

Detector de redes de contas laranja em transações Pix, usando dados sintéticos.

> Todos os dados são gerados e nenhum dado real é usado.

## O que é

O Mulejal simula um banco com clientes e transações Pix e planta redes de contas laranja no meio delas. Depois tenta encontrar essas redes sozinho, analisando o grafo de transferências. No final, compara o que encontrou com um gabarito (`ground_truth`) e mede precisão e recall.

## Como funciona

```
Gerador sintético ──▶ Redpanda (Kafka) ──▶ Consumer ──▶ Postgres
                                                          │
                                   Detector (grafo, janela de 24h)
                                                          │
                                         Alertas ──▶ API FastAPI ──▶ Front React
                                                          │
                                  Avaliação (alertas × ground_truth)
```

1. **Gerador**: cria clientes, contas e transações Pix com seed fixa e planta padrões de conta laranja (fan-in, fan-out, conta recém-aberta, cadeias em camadas).
2. **Ingestão**: o consumer lê o tópico `mulejal.pix.transactions` e grava no Postgres de forma idempotente.
3. **Detecção**: monta um grafo (conta = nó, Pix = aresta), calcula os sinais de cada conta e gera um alerta quando o score passa do limiar.
4. **Analista**: uma API e um front para listar os alertas e visualizar a rede suspeita.
5. **Avaliação**: um job separado que compara os alertas com o gabarito.

## Como rodar

Você precisa do [Docker](https://docs.docker.com/get-started/get-docker/) e do [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/rogerr23/mulejal.git
cd mulejal

# Cria a configuração local e sobe o Postgres
cp .env.example .env
docker compose up -d --wait

# Instala o backend e confere o código
cd backend
uv sync
uv run ruff check
```

O projeto está em construção: por enquanto, isso sobe o banco e prepara o backend. O que já está pronto e o que falta está no [roadmap](docs/roadmap.md).

## Regras do projeto

- Dinheiro sempre em **centavos (int)**, nunca float.
- Idempotência pelo **`end_to_end_id`** (`UNIQUE` + `ON CONFLICT DO NOTHING`).
- Do gerador só saem o **HMAC** do CPF e a versão mascarada, com a chave no `.env`, fora do Git.
- Logs em JSON, sem CPF completo.
- **O detector nunca lê `ground_truth`**: só a avaliação lê o gabarito.
- **Seed fixa** no gerador, para os resultados serem reproduzíveis.

## Stack

- **Backend:** Python, FastAPI, Pydantic v2, SQLAlchemy 2 (async) + Alembic, Postgres
- **Mensageria:** Redpanda (compatível com Kafka) + aiokafka
- **Detecção:** NetworkX
- **Testes:** pytest + Testcontainers
- **Front:** React + TypeScript + Vite, TanStack Query, Cytoscape.js

## Documentação

- [Roadmap](docs/roadmap.md): fases, tarefas e onde o projeto está
- [Modelo de dados](docs/modelo-de-dados.md): tabelas e formato do evento
- [Regras do detector](docs/detector.md): sinais, score e avaliação
- [Decisões de arquitetura](docs/adr/README.md): o que foi escolhido e por quê
- [Comandos](docs/comandos.md): comandos do dia a dia, explicados
