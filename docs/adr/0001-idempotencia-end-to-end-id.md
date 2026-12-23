# 0001: Idempotência pelo `end_to_end_id`

**Status:** Proposto
**Data:** 2026-12-22

## Contexto

O consumer grava a transação no Postgres e depois confirma o offset no Kafka. Se ele cair entre os dois passos, a mensagem é entregue de novo (at-least-once). Sem proteção, o mesmo Pix seria gravado duas vezes, o que infla os valores e distorce os sinais do detector.

## Decisão

A coluna `end_to_end_id` é `UNIQUE`, e o consumer grava com `INSERT ... ON CONFLICT (end_to_end_id) DO NOTHING`. O offset só é confirmado depois do commit no banco.

## Alternativas

- **`SELECT` antes do `INSERT`:** dois consumers podem consultar ao mesmo tempo, não achar nada e gravar os dois. A constraint não tem essa brecha.
- **Guardar os IDs processados no Redis:** mais uma peça para manter, e o Redis e o Postgres podem discordar depois de uma falha.
- **Exactly-once do Kafka:** as transações do Kafka não incluem a gravação no Postgres, então a proteção no banco ainda seria necessária.

## Consequências

- Reprocessar o tópico inteiro é seguro.
- A garantia fica no banco e vale para qualquer código que grave ali.
- O índice único tem um custo pequeno em cada gravação.
- Se chegar uma mensagem com o mesmo ID e dados **diferentes**, ela é descartada em silêncio. O consumer deve registrar no log quando houver conflito.
