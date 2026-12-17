# Tarefas: Motor de Cálculo de Reembolso

- [x] **T-001** — Estrutura do pacote Python (`pyproject.toml` com `setuptools`, `src/reembolso/`, configuração de `pytest` e `ruff`)
  - **Requisitos:** Infraestrutura do projeto
  - **Critério de aceite:** `pip install -e ".[dev]"`, `pytest`, `ruff check .` e `ruff format --check .` executam sem erro.

- [x] **T-002** — Modelos de dados e parser/normalizador (`models.py`, `parser.py`)
  - **Requisitos:** `RF-01`, Contrato de entrada inválida / lista vazia
  - **Critério de aceite:** `tests/test_rf01_parser.py` passa (parsing `Decimal` sem `float`, normalização de categoria, arredondamento `ROUND_HALF_UP`, erro em entrada inválida); `ruff check .` e `ruff format --check .` passam.

- [x] **T-003** — Validação de elegibilidade básica (`engine.py`)
  - **Requisitos:** `RF-02`
  - **Critério de aceite:** `tests/test_rf02_elegibilidade.py` passa cobrindo `valor <= 0`, data fora do período (bordas inclusivas) e categoria inválida; `ruff check .` e `ruff format --check .` passam.

- [x] **T-004** — Detecção de duplicatas e obrigatoriedade de Nota Fiscal (`engine.py`)
  - **Requisitos:** `RF-03`, `RF-04`
  - **Critério de aceite:** `tests/test_rf03_rf04_duplicatas_nf.py` passa cobrindo duplicidade com normalização de fornecedor e borda de NF (`100.00` vs `100.01`); `ruff check .` e `ruff format --check .` passam.

- [x] **T-005** — Identificação de viagem e tetos diários FIFO (`engine.py`)
  - **Requisitos:** `RF-05`, `RF-06`
  - **Critério de aceite:** `tests/test_rf05_rf06_viagem_tetos.py` passa cobrindo viagem (+50% no período inteiro), alocação FIFO, `parcial` vs `recusado` quando o saldo zera; `ruff check .` e `ruff format --check .` passam.

- [x] **T-006** — Limite de hospedagem por diária (`engine.py`)
  - **Requisitos:** `RF-07`
  - **Critério de aceite:** `tests/test_rf07_hospedagem.py` passa cobrindo extração de `diaria(s)`/`noite(s)` (sem acento/caixa), fallback para 1 diária e teto com/sem viagem; `ruff check .` e `ruff format --check .` passam.

- [x] **T-007** — Serializador JSON de saída e CLI (`serializer.py`, `cli.py`)
  - **Requisitos:** `RF-08`, Seção 2 (CLI e saída)
  - **Critério de aceite:** `tests/test_rf08_cli_serializer.py` passa (exclusão de estornos dos totalizadores, invariante `total_reembolsavel + total_recusado == total_solicitado`, ordem dos itens, exit code ≠ 0 em erro) e `reembolso calcular --input ... --output ...` executa com sucesso.

- [x] **T-008** — Teste E2E via CLI com `exemplos/despesas-exemplo.json`
  - **Requisitos:** `RF-01`..`RF-08`, Seção 2 (CLI e saída)
  - **Critério de aceite:** `tests/test_e2e_exemplo.py` executa a CLI real (`reembolso calcular --input exemplos/despesas-exemplo.json --output <tmp>`) via `subprocess` (exit code `0`) e valida no JSON gerado:
    - `colaborador` e `periodo` idênticos à entrada;
    - `em_viagem == true`, `total_solicitado == 1861.84` (excluindo estorno `d-009`), `total_reembolsavel == 866.43`, `total_recusado == 995.41` e invariante `total_reembolsavel + total_recusado == total_solicitado`;
    - ordem exata (`d-001`..`d-014`), `status`, `valor_original` e `valor_reembolsado` de cada um dos 14 itens;
    - justificativas não vazias e coerentes com o motivo de cada recusa (precedência `RF-02` → `RF-03` → `RF-04`: `d-005` categoria, `d-008` período, `d-009` estorno/valor, `d-007` duplicidade, `d-004` e `d-013` nota fiscal);
    - `pytest -q`, `ruff check .` e `ruff format --check .` passam.

- [x] **T-009** — Atualizar `README.md` com instruções de instalação, execução e teste
  - **Critério de aceite:** Comandos documentados no `README.md` executam sem intervenção.

---

## Fase 5 — Envelope (Dia 2)

- [ ] **T-010** — Modelos e módulo de política externa (`models.py`, `policy.py`)
  - **Requisitos:** `RF-01` (Carga e validação de política), Seção 2 (`--politica` e `vigencia`), Seção 3 (#13–#15, #19), Seção 6 (`A7`)
  - **Critério de aceite:** `tests/test_politica.py` passa cobrindo parsing JSON com `Decimal`, validação de schema obrigatório, erro quando `periodo.inicio < vigencia`, normalização (`centro_custo` `strip().upper()`, categorias `strip().lower()`), política padrão embutida, lista fechada por CC (`CC-ADM`), bloqueio `limite <= 0` (`CC-ENG-PLATAFORMA`) e fallback `padrao` (`CC-SUPORTE-N2`); `ruff check .` e `ruff format --check .` passam.

- [ ] **T-011** — Parametrizar motor de regras com `PoliticaEfetiva` (`engine.py`)
  - **Requisitos:** `RF-02`, `RF-04`, `RF-05`, `RF-06`, `RF-07`, Seção 3 (#15–#18)
  - **Critério de aceite:** `processar_despesas(entrada, politica=None)` (com default para política padrão embutida) mantém todos os testes anteriores passando e novos testes unitários cobrem: recusa em `RF-02` para categoria omitida ou `limite <= 0`, `em_viagem == false` quando `hospedagem` é bloqueada, categoria `representacao` (`CC-COMERCIAL`) com FIFO diário, NF > `nota_fiscal_obrigatoria_acima_de` e acréscimo de viagem; `ruff check .` e `ruff format --check .` passam.

- [ ] **T-012** — Integrar `--politica` na CLI, testes E2E v4 e `README.md` (`cli.py`, `tests/test_e2e_exemplo.py`, `README.md`)
  - **Requisitos:** Seção 2 (CLI `--politica`), `RF-01`..`RF-08`
  - **Critério de aceite:** `reembolso calcular --input ... --output ... [--politica ...]` aceita `--politica` opcional, retorna exit code `≠ 0` em política inválida/inexistente ou `periodo.inicio < vigencia`; `tests/test_e2e_exemplo.py` valida execução sem `--politica` e com `--politica exemplos/envelope/politica-v4.json` (incluindo `CC-ENG-PLATAFORMA` com `em_viagem == false`, `CC-COMERCIAL` e fallback `CC-SUPORTE-N2`); `README.md` atualizado; `pytest -q`, `ruff check .` e `ruff format --check .` passam.

---

## Cobertura

| Regra da spec | Task | Teste | Status |
|---|---|---|---|
| Infraestrutura | `T-001` | `tests/test_smoke.py` | Concluída (`771779d`) |
| `RF-01` | `T-002` | `tests/test_rf01_parser.py` | Concluída (`c2f3d7c`) |
| `RF-02` | `T-003` | `tests/test_rf02_elegibilidade.py` | Concluída (`4040078`) |
| `RF-03`, `RF-04` | `T-004` | `tests/test_rf03_rf04_duplicatas_nf.py` | Concluída (`bffeae8`) |
| `RF-05`, `RF-06` | `T-005` | `tests/test_rf05_rf06_viagem_tetos.py` | Concluída (`6ad504d`) |
| `RF-07` | `T-006` | `tests/test_rf07_hospedagem.py` | Concluída (`3e60ebe`) |
| `RF-08` | `T-007` | `tests/test_rf08_cli_serializer.py` | Concluída (`edf5550`) |
| `RF-01`..`RF-08` (E2E) | `T-008` | `tests/test_e2e_exemplo.py` | Concluída (`db74706`) |
| Política v4 (parser/resolução) | `T-010` | `tests/test_politica.py` | Pendente |
| Motor parametrizado por CC | `T-011` | `tests/test_rf02_elegibilidade.py`, `tests/test_rf05_rf06_viagem_tetos.py` | Pendente |
| CLI `--politica` + E2E v4 | `T-012` | `tests/test_e2e_exemplo.py` | Pendente |


