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