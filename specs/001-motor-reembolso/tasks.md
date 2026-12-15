# Tarefas: Motor de Cálculo de Reembolso

- [ ] **T-001** — Estrutura do pacote Python (`pyproject.toml`, `src/reembolso/`, configuração de `pytest` e `ruff`)
  - **Requisitos:** Infraestrutura do projeto
  - **Critério de aceite:** `pytest` e `ruff check .` executam sem erro.

- [ ] **T-002** — Modelos de dados e parser/normalizador (`models.py`, `parser.py`)
  - **Requisitos:** `RF-01`
  - **Critério de aceite:** `tests/test_rf01_parser.py` passa (normalização de categoria e arredondamento `Decimal`).

- [ ] **T-003** — Elegibilidade básica, duplicatas e Nota Fiscal (`engine.py`)
  - **Requisitos:** `RF-02`, `RF-03`, `RF-04`
  - **Critério de aceite:** `tests/test_rf02_rf03_rf04_validacoes.py` passa cobrindo valor <= 0, período, categoria inválida, duplicata e NF > 100.00.

- [ ] **T-004** — Identificação de viagem e tetos por categoria/diária (`engine.py`)
  - **Requisitos:** `RF-05`, `RF-06`, `RF-07`
  - **Critério de aceite:** `tests/test_rf05_rf06_rf07_tetos.py` passa cobrindo viagem (+50%), teto diário e diárias de hospedagem.

- [ ] **T-005** — Serializador JSON de saída e CLI (`serializer.py`, `cli.py`)
  - **Requisitos:** `RF-08`
  - **Critério de aceite:** `tests/test_rf08_cli_serializer.py` passa e `reembolso calcular --input ... --output ...` executa com sucesso.

- [ ] **T-006** — Teste E2E com `exemplos/despesas-exemplo.json`
  - **Requisitos:** `RF-01`..`RF-08`
  - **Critério de aceite:** `tests/test_e2e_exemplo.py` valida todos os 14 itens e totais de `exemplos/despesas-exemplo.json`.

- [ ] **T-007** — Atualizar `README.md` com instruções de instalação, execução e teste
  - **Requisitos:** Entrega / Rubrica
  - **Critério de aceite:** Comandos documentados no `README.md` executam sem intervenção.
