# Regras do detector

> **Status: proposta.** Os pesos e limites são um ponto de partida inventado, não números de mercado. A fase 5 calibra.

## A ideia

Uma conta laranja quase nunca **guarda** dinheiro: ela recebe e repassa rápido. Muita gente recebe de várias pessoas, e muita gente repassa dinheiro. O suspeito é a combinação.

```
vítima 1 ─┐                      ┌─▶ camada 1 ─▶ saque 1
vítima 2 ─┼─▶ conta coletora ────┤
vítima 3 ─┘   (fan-in → fan-out) └─▶ camada 2 ─▶ saque 2
```

## Passo a passo

1. Ler as transações do período pelo `occurred_at`.
2. Dividir em janelas de 24h que se sobrepõem.
3. Em cada janela, montar o grafo: conta = nó, Pix = aresta com valor e horário.
4. Calcular os sinais de cada conta e somar os pesos.
5. Guardar, por conta, a janela de maior score.
6. Se o score for maior ou igual ao limiar, gravar o alerta com os sinais.

O grafo é direcionado e aceita várias arestas entre as mesmas contas (`MultiDiGraph`), porque A pode mandar vários Pix para B.

## Sinais

| Sinal | Dispara quando, na janela | Peso |
|---|---|---|
| **Concentração** | Recebe de 8+ contas diferentes **ou** envia para 8+ | 25 |
| **Repasse** | Enviou de 80% a 120% do que recebeu | 30 |
| **Velocidade** | Metade do dinheiro recebido saiu em até 30 min | 20 |
| **Conta nova** | Aberta há menos de 30 dias | 15 |
| **Cadeia** | Negociou com outra conta que tem o sinal de repasse | 10 |

O score vai de 0 a 100. **Limiar inicial: 60.**

## Conferindo com exemplos

| Conta | Sinais | Score | Alerta? |
|---|---|---|---|
| Coletora nova | todos | 100 | Sim, correto |
| Camada nova, com um só pagador | repasse, velocidade, nova, cadeia | 75 | Sim, correto |
| Lojista | concentração | 25 | Não, correto |
| Empresa pagando a folha | concentração, repasse | 55 | Não, mas passa perto |
| Pessoa com conta nova que recebe e já paga o aluguel | repasse, velocidade, nova | 65 | **Sim, falso positivo** |
| Conta de saque, no fim da rede | nova, cadeia | 25 | **Não, falso negativo** |

A folha de pagamento também pode virar falso positivo: se um funcionário receber e repassar quase tudo, a empresa ganha o sinal de cadeia (+10) e chega a 65.

Esse caso e as duas últimas linhas são fraquezas conhecidas desta versão. Bons assuntos para a fase 5 e para uma entrevista.

## Avaliação

- **Precisão:** das contas alertadas, quantas eram laranja? Baixa = analista perde tempo e cliente honesto é incomodado.
- **Recall:** das contas laranja, quantas peguei? Baixo = fraude passando.

Exemplo: 10 laranjas plantadas e 8 alertas, sendo 6 corretos. Precisão = 6/8 = 75%. Recall = 6/10 = 60%.

Dois cuidados para o número ser honesto:

- **O gerador precisa de casos legítimos difíceis.** Se só laranja se comporta de forma estranha, 100% de precisão não prova nada.
- **Calibrar e medir com seeds diferentes.** Senão eu só mostro que decorei aquele conjunto de dados.

Mesmo assim, eu escrevi o gerador e o detector. O resultado mostra que o detector acha os padrões que plantei, não que funcionaria num banco de verdade. Isso vai no README.

## Decisões fechadas

- **A conta de saque é laranja no gabarito.** O detector quase nunca vai alertá-la, porque ela só recebe, e o recall geral cai. Tirá-la seria mudar a prova para melhorar a nota. A avaliação mostra também o recall por papel (`collector`, `layer`, `cash_out`), para deixar claro onde o detector falha.

## Decisões abertas

1. **De quanto em quanto tempo começa uma janela?** Sem sobreposição, uma rede que age das 23h à 1h é cortada ao meio. *Sugestão: uma janela nova a cada 6h.*
2. **Até onde vai a "rede suspeita" de um alerta?** *Sugestão: contas a até 2 passos, dentro da janela.*
