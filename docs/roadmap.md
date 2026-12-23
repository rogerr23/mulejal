# Roadmap do MVP

**Fase atual: 0 (Base do projeto)**

Cada fase termina com algo que dá para rodar e mostrar. ✍️ marca o que eu escrevo, porque é onde está o aprendizado e o que uma entrevista vai cobrar.

```
0 Base → 1 Banco → 2 Gerador → 3 Kafka → 4 Detector → 5 Avaliação → 6 API → 7 Front → 8 Fechamento
```

A avaliação vem antes da API e do front de propósito: primeiro provo que o detector funciona, depois faço a tela.

---

## Fase 0: Base do projeto

**Resultado:** um comando sobe o Postgres e outro roda os testes.

- [x] Iniciar o Git, com `.gitignore` e `.env.example`
- [x] Revisar `docs/modelo-de-dados.md` e `docs/detector.md`
- [ ] Criar a estrutura de pastas (abaixo)
- [ ] Configurar as dependências, o lint e o pytest (sugestão: `uv` e `ruff`)
- [ ] `docker-compose.yml` só com Postgres (o Redpanda entra na fase 3)
- [ ] CI no GitHub Actions rodando lint e testes
- [ ] Preencher "Comandos" no `CLAUDE.md` e linkar os docs no `README.md`

Estrutura proposta:

```
backend/
  src/mulejal/
    generator/    # cria dados em arquivos
    ingestion/    # carga dos arquivos e consumer Kafka → Postgres
    detector/     # grafo, sinais e score
    evaluation/   # alertas × ground_truth
    api/          # FastAPI
    db/           # modelos e sessão
  migrations/
  tests/
frontend/
docs/
```

**Sei explicar:** por que o gerador, o consumer e o detector são módulos separados?

---

## Fase 1: Modelo de dados

**Resultado:** as migrations criam o banco do zero.

- [x] Fechar as decisões abertas do `docs/modelo-de-dados.md` (feito na fase 0)
- [ ] Modelos SQLAlchemy e primeira migration do Alembic
- [ ] ✍️ Teste: inserir o mesmo `end_to_end_id` duas vezes resulta em uma linha
- [ ] ✍️ Revisar o ADR 0001 (idempotência) e aceitar ou mudar

**Sei explicar:** por que centavos em inteiro? Por que a constraint fica no banco, e não num `if` no código?

---

## Fase 2: Gerador sintético

**Resultado:** um comando gera clientes, contas e transações, com redes laranja plantadas. Ainda sem banco nem Kafka: a saída vai para arquivos em `data/`.

- [ ] Clientes e contas, com CPF em HMAC
- [ ] Transações normais entre contas
- [ ] Casos legítimos que **parecem** fraude (lojista, folha de pagamento)
- [ ] ✍️ Plantar uma rede: fan-in → fan-out
- [ ] Plantar cadeias em camadas e contas recém-abertas
- [ ] Gravar o `ground_truth`
- [ ] ✍️ Teste: mesma seed gera exatamente a mesma saída

**Sei explicar:** o que é uma conta laranja e como o dinheiro anda por ela? Por que o gerador precisa de casos legítimos difíceis?

---

## Fase 3: Ingestão com Kafka

**Resultado:** a carga publica, o consumer grava, e reprocessar o tópico inteiro não duplica nada.

- [ ] Redpanda no `docker-compose.yml`
- [ ] Comando de carga: grava clientes, contas e `ground_truth` no Postgres, antes de publicar
- [ ] Publicar as transações do arquivo em `mulejal.pix.transactions`, com a conta pagadora como chave
- [ ] ✍️ Consumer: gravar no Postgres e só depois confirmar o offset
- [ ] Definir o que acontece com uma mensagem inválida
- [ ] Logs em JSON com dados mascarados
- [ ] ✍️ Teste: derrubar o consumer entre o commit no banco e o do offset, e conferir que nada duplica

**Sei explicar:** o que é at-least-once? O que acontece se eu confirmar o offset antes de gravar? O que a chave da mensagem garante, e o que ela não garante?

---

## Fase 4: Detector

**Resultado:** um comando analisa um período e grava alertas com o motivo de cada um.

- [ ] Fechar as decisões abertas do `docs/detector.md`
- [ ] Ler as transações da janela e montar o grafo
- [ ] ✍️ Uma função pura por sinal, cada uma com teste
- [ ] ✍️ Calcular o score e comparar com o limiar
- [ ] Gravar o alerta, os sinais e as contas da rede
- [ ] Teste que falha se o detector tocar no `ground_truth`
- [ ] ✍️ Escrever o ADR 0002 (lote em janela × evento)

**Sei explicar:** por que grafo, e não só SQL? O que eu perco por analisar em lote?

---

## Fase 5: Avaliação

**Resultado:** precisão, recall e matriz de confusão de uma execução.

- [ ] ✍️ Calcular precisão e recall à mão num exemplo de 10 contas
- [ ] Job que compara os alertas com o `ground_truth`, com recall geral e por papel
- [ ] Calibrar pesos e limiar com um grupo de seeds
- [ ] Medir o resultado final com **outras** seeds
- [ ] ✍️ Escrever o ADR 0003 (pesos e limiar)

**Sei explicar:** num banco, o que é pior, falso positivo ou falso negativo? Por que não posso medir com as mesmas seeds que usei para calibrar?

---

## Fase 6: API

**Resultado:** `GET /alertas` e `GET /contas/{id}/rede` funcionando e documentados.

- [ ] Listar alertas, com paginação e filtro por score
- [ ] ✍️ Rede de uma conta (nós e arestas), com limite de tamanho
- [ ] Testes de integração, incluindo conta que não existe

**Sei explicar:** por que limitar o tamanho da rede? Por que a API é só de leitura?

---

## Fase 7: Front

**Resultado:** o analista abre um alerta e vê a rede.

- [ ] Lista de alertas (TanStack Query)
- [ ] Grafo da rede (Cytoscape.js), com a conta suspeita em destaque
- [ ] Mostrar o motivo do alerta: cada sinal e quanto ele pesou
- [ ] Estados de carregando, vazio e erro

**Sei explicar:** o que o analista precisa ver para decidir se é fraude?

---

## Fase 8: Fechamento

**Resultado:** alguém clona o repositório e roda em poucos minutos.

- [ ] README com métricas reais, imagens e como rodar
- [ ] Seção de limitações: dados sintéticos, o que o detector não pega
- [ ] Testar o passo a passo a partir de um clone limpo
- [ ] ✍️ Apresentar o projeto em voz alta em 3 minutos

---

## Depois do MVP

OpenTelemetry + Jaeger é o primeiro candidato (seguir uma transação atravessando o Kafka). Depois: auditoria de consultas, retenção de dados e notificação de alertas.
