# Roadmap do MVP

**Fase atual: 1 (Modelo de dados)**

Cada fase termina com algo que dá para rodar e mostrar.

```
0 Base → 1 Banco → 2 Gerador → 3 Kafka → 4 Detector → 5 Avaliação → 6 API → 7 Front → 8 Fechamento
```

A avaliação vem antes da API e do front de propósito: primeiro provo que o detector funciona, depois faço a tela.

---

## Fase 0: Base do projeto

**Resultado:** um comando sobe o Postgres e outro roda os testes.

- [x] Iniciar o Git, com `.gitignore` e `.env.example`
- [x] Revisar `docs/modelo-de-dados.md` e `docs/detector.md`
- [x] Criar a estrutura de pastas do backend (abaixo)
- [x] Configurar as dependências, o lint e o pytest (com `uv` e `ruff`)
- [x] `docker-compose.yml` só com Postgres (o Redpanda entra na fase 3)
- [x] CI no GitHub Actions rodando lint (os testes entram na fase 1)
- [x] Linkar os docs no `README.md`, com um "Como rodar"

Estrutura (`migrations/` nasce na fase 1, com o Alembic, e `frontend/` na fase 7, com o Vite):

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

---

## Fase 1: Modelo de dados

**Resultado:** as migrations criam o banco do zero.

- [x] Fechar as decisões abertas do `docs/modelo-de-dados.md` (feito na fase 0)
- [x] Modelos SQLAlchemy e primeira migration do Alembic
- [ ] Teste: inserir o mesmo `end_to_end_id` duas vezes resulta em uma linha
- [ ] Rodar o `pytest` no CI, junto com o primeiro teste
- [ ] Revisar o ADR 0001 (idempotência) e aceitar ou mudar

---

## Fase 2: Gerador sintético

**Resultado:** um comando gera clientes, contas e transações, com redes laranja plantadas. Ainda sem banco nem Kafka: a saída vai para arquivos em `data/`.

- [ ] Clientes e contas, com CPF em HMAC
- [ ] Transações normais entre contas
- [ ] Casos legítimos que **parecem** fraude (lojista, folha de pagamento)
- [ ] Plantar uma rede: fan-in → fan-out
- [ ] Plantar cadeias em camadas e contas recém-abertas
- [ ] Gravar o `ground_truth`
- [ ] Teste: mesma seed gera exatamente a mesma saída (com uma chave de HMAC fixa, porque ela muda o `cpf_hmac`)

---

## Fase 3: Ingestão com Kafka

**Resultado:** a carga publica, o consumer grava, e reprocessar o tópico inteiro não duplica nada.

- [ ] Redpanda no `docker-compose.yml`
- [ ] Comando de carga: grava clientes, contas e `ground_truth` no Postgres, antes de publicar
- [ ] Publicar as transações do arquivo em `mulejal.pix.transactions`, com a conta pagadora como chave
- [ ] Consumer: gravar no Postgres e só depois confirmar o offset
- [ ] Definir o que acontece com uma mensagem inválida
- [ ] Logs em JSON com dados mascarados
- [ ] Teste: derrubar o consumer entre o commit no banco e o do offset, e conferir que nada duplica

---

## Fase 4: Detector

**Resultado:** um comando analisa um período e grava alertas com o motivo de cada um.

- [ ] Fechar as decisões abertas do `docs/detector.md`
- [ ] Ler as transações da janela e montar o grafo
- [ ] Uma função pura por sinal, cada uma com teste
- [ ] Calcular o score e comparar com o limiar
- [ ] Gravar o alerta, os sinais e as contas da rede
- [ ] Teste que falha se o detector tocar no `ground_truth`
- [ ] Escrever o ADR 0002 (lote em janela × evento)

---

## Fase 5: Avaliação

**Resultado:** precisão, recall e matriz de confusão de uma execução.

- [ ] Calcular precisão e recall à mão num exemplo de 10 contas
- [ ] Job que compara os alertas com o `ground_truth`, com recall geral e por papel
- [ ] Calibrar pesos e limiar com um grupo de seeds
- [ ] Medir o resultado final com **outras** seeds
- [ ] Escrever o ADR 0003 (pesos e limiar)

---

## Fase 6: API

**Resultado:** `GET /alertas` e `GET /contas/{id}/rede` funcionando e documentados.

- [ ] Decidir qual execução e qual janela `/contas/{id}/rede` mostra
- [ ] Listar alertas, com paginação e filtro por score
- [ ] Rede de uma conta (nós e arestas), com limite de tamanho
- [ ] Testes de integração, incluindo conta que não existe

---

## Fase 7: Front

**Resultado:** o analista abre um alerta e vê a rede.

- [ ] Criar o projeto com Vite e definir as pastas seguindo os padrões do React
- [ ] Lista de alertas (TanStack Query)
- [ ] Grafo da rede (Cytoscape.js), com a conta suspeita em destaque
- [ ] Mostrar o motivo do alerta: cada sinal e quanto ele pesou
- [ ] Estados de carregando, vazio e erro

---

## Fase 8: Fechamento

**Resultado:** alguém clona o repositório e roda em poucos minutos.

- [ ] README com métricas reais, imagens e como rodar
- [ ] Seção de limitações: dados sintéticos, o que o detector não pega
- [ ] Testar o passo a passo a partir de um clone limpo

---

## Depois do MVP

OpenTelemetry + Jaeger é o primeiro candidato (seguir uma transação atravessando o Kafka). Depois: auditoria de consultas, retenção de dados e notificação de alertas.
