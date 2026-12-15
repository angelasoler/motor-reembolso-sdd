# Tarefas: Motor de Cálculo de Reembolso

- [ ] **T-001** — Estrutura do pacote Python (`pyproject.toml` com `setuptools`, `src/reembolso/`, configuração de `pytest` e `ruff`)
  - **Requisitos:** Infraestrutura do projeto
  - **Critério de aceite:** `pip install -e ".[dev]"`, `pytest`, `ruff check .` e `ruff format --check .` executam sem erro.

- [ ] **T-002** — Modelos de dados e parser/normalizador (`models.py`, `parser.py`)
  - **Requisitos:** `RF-01`, Contrato de entrada inválida / lista vazia
  - **Critério de aceite:** `tests/test_rf01_parser.py` passa (parsing `Decimal` sem `float`, normalização de categoria, arredondamento `ROUND_HALF_UP`, erro em entrada inválida); `ruff check .` e `ruff format --check .` passam.

- [ ] **T-003** — Validação de elegibilidade básica (`engine.py`)
  - **Requisitos:** `RF-02`
  - **Critério de aceite:** `tests/test_rf02_elegibilidade.py` passa cobrindo `valor <= 0`, data fora do período (bordas inclusivas) e categoria inválida; `ruff check .` e `ruff format --check .` passam.

- [ ] **T-004** — Detecção de duplicatas e obrigatoriedade de Nota Fiscal (`engine.py`)
  - **Requisitos:** `RF-03`, `RF-04`
  - **Critério de aceite:** `tests/test_rf03_rf04_duplicatas_nf.py` passa cobrindo duplicidade com normalização de fornecedor e borda de NF (`100.00` vs `100.01`); `ruff check .` e `ruff format --check .` passam.

- [ ] **T-005** — Identificação de viagem e tetos diários FIFO (`engine.py`)
  - **Requisitos:** `RF-05`, `RF-06`
  - **Critério de aceite:** `tests/test_rf05_rf06_viagem_tetos.py` passa cobrindo viagem (+50% no período inteiro), alocação FIFO, `parcial` vs `recusado` quando o saldo zera; `ruff check .` e `ruff format --check .` passam.

- [ ] **T-006** — Limite de hospedagem por diária (`engine.py`)
  - **Requisitos:** `RF-07`
  - **Critério de aceite:** `tests/test_rf07_hospedagem.py` passa cobrindo extração de `diaria(s)`/`noite(s)` (sem acento/caixa), fallback para 1 diária e teto com/sem viagem; `ruff check .` e `ruff format --check .` passam.

- [ ] **T-007** — Serializador JSON de saída e CLI (`serializer.py`, `cli.py`)
  - **Requisitos:** `RF-08`, Seção 2 (CLI e saída)
  - **Critério de aceite:** `tests/test_rf08_cli_serializer.py` passa (exclusão de estornos dos totalizadores, invariante `total_reembolsavel + total_recusado == total_solicitado`, ordem dos itens, exit code ≠ 0 em erro) e `reembolso calcular --input ... --output ...` executa com sucesso.

- [ ] **T-008** — Teste E2E com `exemplos/despesas-exemplo.json`
  - **Requisitos:** `RF-01`..`RF-08`
  - **Critério de aceite:** `tests/test_e2e_exemplo.py` valida todos os 14 itens, `em_viagem`, totais e justificativas de `exemplos/despesas-exemplo.json`; `pytest`, `ruff check .` e `ruff format --check .` passam.

- [ ] **T-009** — Atualizar `README.md` com instruções de instalação, execução e teste
  - **Requisitos:** Entrega / Rubrica
  - **Critério de aceite:** Comandos documentados no `README.md` executam sem intervenção.

