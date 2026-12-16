# Sessão 07 — Execução T-002 (Modelos e Parser RF-01)

- **Data:** 2026-12-16
- **Harness:** Antigravity (AGY)
- **Origem:** dump verbatim da sessão (sandbox remoto sem transcript_full.jsonl)

---

## Usuário

execute T-002

## Assistente

<details>
<summary>🔧 `view_file` — Read rest of spec.md and exemplos/despesas-exemplo.json</summary>

**Entrada:**
```json
{
  "files": [
    "specs/001-motor-reembolso/spec.md (L61-106)",
    "exemplos/despesas-exemplo.json"
  ]
}
```

**Saída:**
```text
Leitura completa de RF-01..RF-08, escopo negativo e exemplos/despesas-exemplo.json.
```

</details>

<details>
<summary>🔧 `write_to_file` — Write tests/test_rf01_parser.py</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/angelasoler/motor-reembolso-sdd/tests/test_rf01_parser.py"
}
```

```python
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from reembolso.models import (
    Colaborador,
    DespesaEntrada,
    EntradaNormalizada,
    ItemResultado,
    Periodo,
    ResultadoReembolso,
)
from reembolso.parser import EntradaInvalidaError, carregar_entrada, parse_entrada
```

</details>

<details>
<summary>🔧 `run_command` — Run failing tests (TDD Red)</summary>

**Entrada:**
```json
{
  "CommandLine": "pytest tests/test_rf01_parser.py",
  "Cwd": "/home/antigravity/angelasoler/motor-reembolso-sdd"
}
```

**Saída:**
```text
ERROR collecting tests/test_rf01_parser.py
ModuleNotFoundError: No module named 'reembolso.models'
1 error in 0.23s
```

</details>

<details>
<summary>🔧 `write_to_file` — Create src/reembolso/models.py and src/reembolso/parser.py</summary>

**Entrada:**
```json
{
  "files": [
    "src/reembolso/models.py",
    "src/reembolso/parser.py"
  ]
}
```

**Saída:**
```text
Dataclasses imutáveis (Colaborador, Periodo, DespesaEntrada, EntradaNormalizada, ItemResultado, ResultadoReembolso) e parser JSON com json.loads(..., parse_float=Decimal, parse_int=Decimal), normalização de categoria (.strip().lower()) e arredondamento ROUND_HALF_UP.
```

</details>

<details>
<summary>🔧 `run_command` — Run pytest and ruff checks</summary>

**Entrada:**
```json
{
  "CommandLine": "pytest && ruff check . && ruff format --check .",
  "Cwd": "/home/antigravity/angelasoler/motor-reembolso-sdd"
}
```

**Saída:**
```text
14 passed in 0.07s
All checks passed!
19 files already formatted
```

</details>

**T-002** concluída com TDD, `14 passed`, `ruff check .` e `ruff format --check .` verdes.
