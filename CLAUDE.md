# Mulejal

Detector de redes de contas laranja em transações Pix, com dados sintéticos. Projeto de portfólio e de estudo do Roger: **ele precisa conseguir explicar cada parte numa entrevista**. Código que funciona mas que ele não entende não conta como pronto.

## Onde está cada coisa

- `README.md`: visão geral, stack e escopo
- `docs/roadmap.md`: fases, tarefas e **onde o projeto está agora**
- `docs/modelo-de-dados.md`: tabelas e formato do evento
- `docs/detector.md`: sinais, score e avaliação
- `docs/adr/`: decisões de arquitetura
- `docs/comandos.md`: comandos do dia a dia
- `docs/como-trabalhar.md`: arquivo local, fora do Git, com a rotina do Roger e **as tarefas que ele mesmo escreve**, por fase

No início de uma tarefa, leia o roadmap e só o doc da fase atual.

## Regras que não podem ser quebradas

1. Dinheiro sempre em centavos, `int` no Python e `BIGINT` no Postgres. Nunca `float`.
2. Idempotência pelo `end_to_end_id`: `UNIQUE` + `ON CONFLICT DO NOTHING`.
3. O offset do Kafka só é confirmado **depois** do commit no Postgres.
4. O detector e a API **nunca** leem `ground_truth`. O gerador cria, a carga grava e só a avaliação lê.
5. Do gerador só saem o HMAC do CPF e a versão mascarada (`cpf_masked`), nunca o CPF completo. A chave fica no `.env`, que nunca vai para o Git.
6. Nenhum CPF ou chave Pix completo em log. Logs em JSON.
7. Mesma seed, mesmos dados: nada de `now()`, `uuid4()` ou `random` global no gerador.
8. O detector usa o horário da transação (`occurred_at`), nunca o relógio da máquina.
9. Datas em UTC, sempre com timezone.

## Como trabalhar com o Roger

- Converse em português. Seja direto.
- Antes de codar, mostre um plano curto: o que muda, em quais arquivos e por quê. Espere o ok.
- Uma tarefa do roadmap por vez. Não adiante a próxima fase.
- Quando aparecer um conceito novo (offset, consumer group, janela deslizante, recall), explique em poucas linhas com um exemplo do próprio Mulejal.
- Antes de começar uma tarefa, veja em `docs/como-trabalhar.md` se ela é do Roger. Se o arquivo não existir, pergunte. Nas tarefas dele, dê dicas, faça perguntas e revise, mas só escreva a solução se ele pedir.
- Se houver mais de um caminho razoável, mostre as opções com os prós e contras e deixe ele escolher.
- Se um doc e o código discordarem, avise. Não escolha um lado em silêncio.
- Não adicione dependência nem item "Fora do MVP" sem perguntar.

## Git, ADRs e testes

- **Git:** nunca rode `git add`, `git commit` ou `git push` sem o Roger pedir. Ao fim de cada tarefa, entregue os comandos prontos para ele rodar: `git add` com os arquivos listados (nunca `git add .`) e `git commit -m` com a mensagem.
- **ADRs:** só os três previstos em `docs/adr/README.md`. Não crie outro sem o Roger pedir. As demais decisões viram uma ou duas linhas no doc da fase.
- **Testes:** só para o que quebraria o projeto em silêncio: as regras acima, os sinais e o score do detector, o cálculo da avaliação e os testes listados no roadmap. Não teste código trivial, configuração nem o que a biblioteca já garante. Na dúvida, pergunte antes de criar.

## Convenções

- Código, tabelas, branches e commits em inglês. Docs em português. As rotas seguem o diagrama: `/alertas`, `/contas/{id}/rede`.
- Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`) e branches em kebab-case.
- Um módulo de `mulejal` não importa o outro; só o `db` é compartilhado, e o `generator` não usa nem ele. Eles conversam pelos dados (arquivos, Kafka e Postgres).
- Type hints em tudo. Regra de negócio em função pura, separada de banco e Kafka.
- Teste de integração usa Postgres e Redpanda reais via Testcontainers, sem mock.

## Uma tarefa está pronta quando

- os testes que existem passam, e há teste novo só se o critério acima pedir;
- a tarefa está marcada no `docs/roadmap.md`;
- o doc afetado foi atualizado e entra no mesmo commit;
- os comandos de `git add` e `git commit` foram entregues;
- o Roger consegue explicar o que mudou.

## Comandos

Ficam em `docs/comandos.md`, cada um com um comentário. Comando novo entra lá na mesma tarefa que o cria.
