# Modelo de dados

> **Status: proposta.** Revisar na fase 0 e fechar as decisões abertas na fase 1.

## Visão geral

```
customers 1──N accounts 1──N transactions (como pagadora ou recebedora)
                  │
                  ├──N alerts N──1 detection_runs
                  │      └──N alert_accounts (contas da rede suspeita)
                  │
                  └──1 ground_truth   (só a avaliação lê)
```

## Quem escreve e quem lê

| Tabela | Escreve | Lê |
|---|---|---|
| `customers`, `accounts` | Gerador | Detector, API |
| `transactions` | Consumer | Detector, API |
| `detection_runs`, `alerts`, `alert_accounts` | Detector | API, avaliação |
| `ground_truth` | Gerador | **Só a avaliação** |

O diagrama só mostra transações passando pelo Kafka. A proposta é o gerador gravar clientes e contas direto no Postgres, **antes** de publicar, porque o detector precisa da data de abertura da conta.

## Tabelas

### `customers`
| Coluna | Tipo | Observação |
|---|---|---|
| `id` | UUID | Gerado a partir da seed |
| `cpf_hmac` | CHAR(64) | `UNIQUE`. HMAC-SHA256 em hexadecimal |

### `accounts`
| Coluna | Tipo | Observação |
|---|---|---|
| `id` | UUID | Gerado a partir da seed |
| `customer_id` | UUID | FK |
| `opened_at` | TIMESTAMPTZ | Usada no sinal "conta nova" |

### `transactions`
| Coluna | Tipo | Observação |
|---|---|---|
| `id` | BIGINT | Identity |
| `end_to_end_id` | CHAR(32) | `UNIQUE`: é a idempotência |
| `payer_account_id` | UUID | FK |
| `payee_account_id` | UUID | FK, diferente da pagadora |
| `amount_cents` | BIGINT | `CHECK (amount_cents > 0)` |
| `occurred_at` | TIMESTAMPTZ | Quando o Pix aconteceu. Indexada |
| `ingested_at` | TIMESTAMPTZ | Quando o consumer gravou |

Índices para montar a rede: `(payer_account_id, occurred_at)` e `(payee_account_id, occurred_at)`.

### `detection_runs`
Uma linha por execução do detector. Permite comparar duas calibrações sobre os mesmos dados.

| Coluna | Tipo | Observação |
|---|---|---|
| `id` | BIGINT | Identity |
| `period_start`, `period_end` | TIMESTAMPTZ | Período analisado |
| `params` | JSONB | Pesos, limites e limiar usados |
| `created_at` | TIMESTAMPTZ | |

### `alerts`
| Coluna | Tipo | Observação |
|---|---|---|
| `id` | BIGINT | Identity |
| `run_id` | BIGINT | FK |
| `account_id` | UUID | FK. `UNIQUE (run_id, account_id)` |
| `score` | SMALLINT | 0 a 100 |
| `signals` | JSONB | Quais sinais dispararam e com que valor |
| `window_start`, `window_end` | TIMESTAMPTZ | Janela de maior score da conta |

### `alert_accounts`
| Coluna | Tipo | Observação |
|---|---|---|
| `alert_id` | BIGINT | FK. PK junto com `account_id` |
| `account_id` | UUID | FK |

### `ground_truth`
| Coluna | Tipo | Observação |
|---|---|---|
| `account_id` | UUID | PK e FK. Só contas laranja; vítimas não entram |
| `network_id` | INTEGER | Qual rede plantada |
| `role` | TEXT | `collector`, `layer` ou `cash_out` |

## Evento no Kafka

Tópico `mulejal.pix.transactions`, chave = `payer_account_id`.

```json
{
  "schema_version": 1,
  "end_to_end_id": "E9999999920260115143000000000001",
  "payer_account_id": "5b0c…",
  "payee_account_id": "a91f…",
  "amount_cents": 15000,
  "occurred_at": "2026-01-15T14:30:00Z"
}
```

O `end_to_end_id` imita o formato do Pix, com 32 caracteres: `E` + 8 dígitos da instituição + data e hora `AAAAMMDDHHmm` + 11 caracteres. O `99999999` é um código fictício.

## Decisões abertas

1. **Como o analista vê o CPF?** O diagrama pede "CPF mascarado" na tela, mas do gerador só sai o HMAC, e dele não dá para recuperar o CPF.
   - a) O gerador grava também `cpf_masked` (`***.456.789-**`). *Sugestão: é o que uma tela real mostraria.*
   - b) A tela mostra só um identificador da conta.
2. **A chave Pix entra no MVP?** O README pede para mascará-la nos logs, mas nenhum sinal usa. *Sugestão: deixar fora do evento e guardar só o que o sistema precisa.*
3. **Como impedir o detector de ler `ground_truth`?**
   - a) Só um teste automatizado. *Sugestão para o MVP.*
   - b) Também um usuário do Postgres sem permissão na tabela. Mais forte, mais configuração.
