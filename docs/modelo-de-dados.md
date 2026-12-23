# Modelo de dados

> **Status: revisado na fase 0.** As decisões estão no fim do documento.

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
| `customers`, `accounts` | Comando de carga | Detector, API |
| `transactions` | Consumer | Detector, API |
| `detection_runs`, `alerts`, `alert_accounts` | Detector | API, avaliação |
| `ground_truth` | Comando de carga | **Só a avaliação** |

O gerador só escreve arquivos. O comando de carga lê esses arquivos, grava clientes, contas e gabarito no Postgres e só **depois** publica as transações no Kafka, porque a chave estrangeira recusa um Pix de conta que ainda não existe.

## Tabelas

### `customers`
| Coluna | Tipo | Observação |
|---|---|---|
| `id` | UUID | Gerado a partir da seed |
| `cpf_hmac` | CHAR(64) | `UNIQUE`. HMAC-SHA256 em hexadecimal |
| `cpf_masked` | CHAR(14) | `***.456.789-**`. Só para exibir; pode repetir |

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

## Decisões fechadas

- **Uma seed por vez no banco.** Antes de carregar outra seed, as tabelas são esvaziadas. Misturar seeds faria o `ON CONFLICT` descartar Pix válidos com o mesmo `end_to_end_id` e o detector analisar dois bancos como se fossem um. Os dados podem ser apagados porque a seed os recria; o resultado (seed, parâmetros, precisão e recall) é salvo em arquivo antes. O tópico do Kafka também guarda a seed anterior: a fase 5 define se ele é limpo junto ou se a avaliação carrega direto do arquivo.
- **CPF na tela: mascarado.** O gerador grava o `cpf_hmac`, para o sistema saber que é a mesma pessoa, e o `cpf_masked`, para o analista ler. O CPF completo nunca sai do gerador.
- **Chave Pix: fora do MVP.** Nenhum sinal usa, e as contas já têm ID. Se voltar, entra como coluna que aceita vazio e `schema_version` 2 no evento.
- **Proteção do `ground_truth`: teste automatizado.** O teste roda o detector e falha se alguma consulta citar a tabela. A API ganha a mesma verificação na fase 6. Um usuário do Postgres sem permissão na tabela fica para depois do MVP.
- **Saída do gerador: tudo em arquivo.** Quatro arquivos JSONL em `data/`: clientes, contas, transações e gabarito. O gerador não conhece Postgres nem Kafka, o teste da seed só compara arquivos, e dá para repetir a carga sem gerar de novo.
- **Volume por seed: 5 mil contas, 30 dias e 1% de laranjas.** São cerca de 50 laranjas e 150 mil Pix. São parâmetros do gerador, e os testes usam um volume menor. Laranjas demais inflariam a precisão. Num banco real a proporção deve ser ainda menor, e isso vai nas limitações do README.
