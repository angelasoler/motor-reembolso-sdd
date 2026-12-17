# Log de Decisões e Mudanças de Spec

> Uma entrada **toda vez** que a spec mudar. Este arquivo é a prova de que a spec
> foi tratada como artefato vivo e não como cerimônia de abertura.
>
> Spec que não muda em dois dias é spec que ninguém consultou. Mudança não é
> demérito — mudança não registrada é.

Ordem cronológica inversa: a mais recente primeiro.

---

## D-004 — Política externa por centro de custo (`politica-v4.json`, Envelope) · `2026-12-18`

**Gatilho:** Mudança de requisito (Dia 2 / Envelope): limites passam a variar por `centro_custo` em arquivo externo (`exemplos/envelope/politica-v4.json`), com nova categoria `representacao` em `CC-COMERCIAL`, bloqueio de `hospedagem` em `CC-ENG-PLATAFORMA`, omissão de `hospedagem` em `CC-ADM` e fallback `padrao` para CCs ausentes (`CC-SUPORTE-N2`).

**O que mudou na spec:**
- **Seção 2 (CLI e Saída):** adicionada flag opcional `--politica <politica.json>` (omissão usa política padrão embutida v3); validada `vigencia` da política contra `periodo.inicio`; corrigida consistência do exemplo (`1000.0`) e clarificada redação para "até 2 casas decimais" em números JSON.
- **Seção 3 (Ambiguidades #13–#19):** definidas política opcional na CLI, lista fechada por CC (sem herança parcial do `padrao` quando o CC está em `centros_custo`), fallback para `padrao` quando ausente, manutenção da regra de `em_viagem = false` sem hospedagem elegível, regras gerais para `representacao`, recusa de categoria bloqueada/omitida em `RF-02` e normalização de `centro_custo` (`strip().upper()`) e categorias (`strip().lower()`).
- **Seção 4 (`RF-01`..`RF-07`):** parametrizados limites, `nota_fiscal_obrigatoria_acima_de`, `acrescimo_em_viagem_percentual` e `periodicidade` (`"dia"` | `"diaria"`) a partir da política efetiva do CC.
- **Seção 6 (`O que fica em aberto`):** atualizada Ambiguidade #5 (`em_viagem`) e adicionada Ambiguidade #20 / A7 sobre a semântica do campo `vigencia` (decisão provisória: início de vigência, erro se `periodo.inicio < vigencia`).

**Por quê:** Desacoplar regras financeiras mutáveis do código-fonte e fechar todas as ambiguidades de borda antes de alterar `src/` e `tests/`.

**O que isso invalidou:** Constantes hardcoded de tetos e categorias em `engine.py` (substituídas por `PoliticaEfetiva`, mantendo política padrão embutida para retrocompatibilidade quando `--politica` é omitida). Os testes existentes sem `--politica` continuam válidos.

**Tasks afetadas:** Adicionadas `T-010`, `T-011` e `T-012` na Fase 5 de `tasks.md`.

**Custo:** 4 arquivos de planejamento/spec (`spec.md`, `plan.md`, `DECISIONS.md`, `tasks.md`) atualizados antes da implementação.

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

