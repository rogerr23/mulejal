# Decisões de arquitetura (ADRs)

| Nº | Decisão | Status | Fase |
|---|---|---|---|
| [0001](0001-idempotencia-end-to-end-id.md) | Idempotência pelo `end_to_end_id` | Proposto, falta minha revisão | 1 |
| 0002 | Detecção em lote por janela, não por evento | A escrever | 4 |
| 0003 | Pesos dos sinais e limiar | A escrever, com os dados da avaliação | 5 |

O MVP tem só estes três ADRs. Um novo só entra se a decisão for cara de reverter e render pergunta de entrevista; o resto vira uma ou duas linhas no doc da fase. Um ADR aceito não é editado: se eu mudar de ideia, crio outro que o substitui.

## Modelo

```markdown
# NNNN: Título da decisão

**Status:** Proposto | Aceito | Substituído por NNNN
**Data:** AAAA-MM-DD

## Contexto
Qual é o problema?

## Decisão
O que escolhi.

## Alternativas
O que mais considerei e por que não.

## Consequências
O que fica melhor e o que fica pior.
```
