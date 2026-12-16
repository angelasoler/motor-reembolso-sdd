# Log de Decisões e Mudanças de Spec

> Uma entrada **toda vez** que a spec mudar. Este arquivo é a prova de que a spec
> foi tratada como artefato vivo e não como cerimônia de abertura.
>
> Spec que não muda em dois dias é spec que ninguém consultou. Mudança não é
> demérito — mudança não registrada é.

Ordem cronológica inversa: a mais recente primeiro.

---

## D-003 — Registro da provisoriedade das diárias de hospedagem (Ambiguidade #6) · `2026-12-15`

**Gatilho:** Revisão do usuário identificando que a extração de diárias por texto livre (`RF-07` / Ambiguidade #6) também é uma decisão provisória pela ausência de campo estruturado e de fonte externa de viagens.

**O que mudou na spec:**
- **Seção 6 (`O que fica em aberto`):** adicionada a Ambiguidade #6 (`RF-07`), documentando que o parsing de `descricao` com fallback para `1` é provisório enquanto o contrato de entrada não evolui para campo estruturado nem cruza com sistema externo de viagens/RH.

**Por quê:** Tornar explícitas as limitações da fonte de dados atual (texto livre sem validação contra os dias oficiais da viagem).

**O que isso invalidou:** Nenhum requisito funcional ou teste existente (`RF-07` permanece com o mesmo comportamento na v1.1).

**Tasks afetadas:** Nenhuma.

**Custo:** 2 arquivos de spec (`spec.md` e `DECISIONS.md`).

---

## D-002 — Registro da seção "O que fica em aberto" para Ambiguidade #5 · `2026-12-15`

**Gatilho:** Revisão do usuário identificando ausência da seção `O que fica em aberto` do template para registrar o caráter provisório da inferência de viagem (`RF-05` / Ambiguidade #5).

**O que mudou na spec:**
- **Seção 6 (`O que fica em aberto`):** adicionada documentando que a inferência de `em_viagem` via `hospedagem` elegível é provisória pela ausência de campo explícito ou fonte externa oficial de viagens no JSON de entrada.

**Por quê:** Tornar explícita a limitação da fonte de dados atual e o que mudaria caso o contrato passasse a receber o status/período oficial de viagem.

**O que isso invalidou:** Nenhum requisito funcional ou teste existente (`RF-05` permanece com o mesmo comportamento na v1.1).

**Tasks afetadas:** Nenhuma.

**Custo:** 2 arquivos de spec (`spec.md` e `DECISIONS.md`).

---

## D-001 — Fechamento de lacunas de spec na revisão pré-código · `2026-12-15`

**Gatilho:** Revisão da pré-estrutura SDD antes de iniciar a implementação.

**O que mudou na spec:**
- **Seção 2:** definido contrato explícito de entrada inválida, lista vazia e formato numérico JSON para valores monetários.
- **Seção 3 e `RF-06`:** definida alocação FIFO para múltiplas despesas no mesmo dia/categoria (`parcial` quando recebe parte do saldo, `recusado` quando saldo restante é zero).
- **Seção 3 e `RF-08`:** estornos (`valor <= 0`) constam em `itens` como `recusado`, mas são excluídos dos totalizadores (`total_solicitado`, `total_reembolsavel`, `total_recusado`).
- **Seção 4 (`RF-03`, `RF-05`, `RF-07`):** explicitada ordem de precedência das regras, normalização de `fornecedor` (trim + minúsculas), eliminação da circularidade de `em_viagem` (aplicável ao período todo) e extração de diárias sem distinção de acento/caixa.

**Por quê:** Evitar ambiguidades de implementação em `engine.py` e garantir que a invariante `total_reembolsavel + total_recusado == total_solicitado` não seja quebrada por estornos (`d-009` em `exemplos/despesas-exemplo.json`).

**O que isso invalidou:** Nenhum código ainda (revisão pré-código); refinou o plano técnico e a quebra de tarefas em `tasks.md`.

**Tasks afetadas:** `T-001`..`T-007` reorganizadas em `T-001`..`T-009` para rastreabilidade 1:1 com os testes.

**Custo:** 5 arquivos de documentação/harness ajustados antes da escrita de código.

