# Sessão 13 — Implementação da T-008 (Teste E2E via CLI)

- **Data:** 2026-12-17
- **Harness:** Antigravity (AGY)
- **Origem:** dump verbatim da sessão (sandbox remoto sem transcript_full.jsonl)

---

## Usuário

/plan t-008

## Assistente

Vou começar pesquisando a documentação da spec (`tasks.md`, `spec.md`, `plan.md`, `DECISIONS.md`) e o estado atual do repositório para entender o escopo exato da task `T-008` e o que já foi implementado.

<details>
<summary>🔧 `view_file` — Leitura de `specs/001-motor-reembolso/tasks.md`, `spec.md`, `plan.md`, `DECISIONS.md` e `run_command` (`git status`, `git log`, `find`)</summary>

**Entrada:**
```json
{
  "files": [
    "specs/001-motor-reembolso/tasks.md",
    "specs/001-motor-reembolso/spec.md",
    "specs/001-motor-reembolso/plan.md",
    "specs/001-motor-reembolso/DECISIONS.md"
  ],
  "command": "git status && git log -n 10 --oneline && find src tests exemplos -maxdepth 3 2>/dev/null || true"
}
```

**Saída:**
```text
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
1f4a524 docs(tasks): registra hash do commit da T-003 na matriz de cobertura
e0c7f87 docs(tasks): refina criterios de aceite da T-008
c7bafc2 docs(session): atualiza tasks.md e exporta sessao 12 (T-007 e T-009)
5ab173f docs(T-009): documenta instalacao, execucao e testes no README
b78cf97 feat(T-007): implementa serializador JSON e CLI (RF-08)
126b15c docs(spec): registra provisoriedade da Ambiguidade #6 (diarias) em O que fica em aberto
f47c4d0 docs(session): atualiza tasks.md e exporta sessao 11 (T-004..T-006)
3e60ebe test(T-006): adiciona testes de limite de hospedagem por diaria (RF-07)
6ad504d feat(T-005): implementa identificacao de viagem e tetos diarios FIFO (RF-05, RF-06)
bffeae8 feat(T-004): implementa deteccao de duplicatas e obrigatoriedade de NF (RF-03, RF-04)
```

</details>

Agora vou inspecionar `exemplos/despesas-exemplo.json`, a implementação do motor (`engine.py`), da CLI (`cli.py`) e do serializador (`serializer.py`), além dos testes de CLI existentes (`test_rf08_cli_serializer.py`), para validar os cálculos esperados para os 14 itens e o estilo dos testes do projeto.

<details>
<summary>🔧 `view_file` — Leitura de `exemplos/despesas-exemplo.json`, `src/reembolso/engine.py`, `src/reembolso/cli.py`, `src/reembolso/serializer.py`, `tests/test_rf08_cli_serializer.py`</summary>

**Entrada:**
```json
{
  "files": [
    "exemplos/despesas-exemplo.json",
    "src/reembolso/engine.py",
    "src/reembolso/cli.py",
    "src/reembolso/serializer.py",
    "tests/test_rf08_cli_serializer.py"
  ]
}
```

**Saída:**
```text
Arquivos lidos integralmente; conferidos todos os 14 itens de exemplos/despesas-exemplo.json e as justificativas emitidas por engine.py.
```

</details>

Vou verificar `pyproject.toml` e checar se o ambiente já tem o pacote `reembolso` e as ferramentas (`pytest`, `ruff`) instaladas, para garantir que o plano de execução e verificação cubra exatamente o ambiente atual.

<details>
<summary>🔧 `view_file` + `run_command` — `pyproject.toml`, `README.md`, checagem de ambiente e `ls -1 docs/sessions/`</summary>

**Entrada:**
```json
{
  "command": "which reembolso pytest ruff python3 || true; pytest -q || true; ls -1 docs/sessions/"
}
```

**Saída:**
```text
/opt/pipx/bin/pytest
/opt/pipx/bin/ruff
/opt/pyenv/shims/python3
ModuleNotFoundError: No module named 'reembolso' (pacote ainda não instalado editavelmente na VM)
Última sessão em docs/sessions/: 12-implementacao-t007-t009.md
```

</details>

Já concluí a análise das specs, do exemplo `exemplos/despesas-exemplo.json` e da implementação atual. Todos os valores esperados para os 14 itens e os totalizadores (`1861.84`, `866.43`, `995.41`) batem exatamente com os critérios de aceite da `T-008`. Vou criar agora o plano de implementação para sua revisão e aprovação.

<details>
<summary>🔧 `write_to_file` — Criação do artefato `implementation_plan.md`</summary>

**Entrada:**
```markdown
# Plano de Implementação — `T-008`: Teste E2E via CLI com `exemplos/despesas-exemplo.json`

## Objetivo
Implementar a task `T-008` definida em `specs/001-motor-reembolso/tasks.md`, criando o teste de ponta a ponta (`tests/test_e2e_exemplo.py`) que executa a CLI real `reembolso calcular` via `subprocess` contra `exemplos/despesas-exemplo.json` e valida o contrato completo de saída (`RF-01`..`RF-08` e Seção 2 da `spec.md`).

## Matriz Esperada para `exemplos/despesas-exemplo.json`
- `em_viagem`: `true`
- `total_solicitado`: `1861.84`
- `total_reembolsavel`: `866.43`
- `total_recusado`: `995.41`
- Itens `d-001`..`d-014` com status, `valor_original`, `valor_reembolsado` e justificativas coerentes.

## Mudanças Propostas
- [NEW] `tests/test_e2e_exemplo.py`
- [MODIFY] `specs/001-motor-reembolso/tasks.md`
- [NEW] `docs/sessions/13-implementacao-t008.md`

## Plano de Verificação
- `git config core.hooksPath .githooks && pip install -e ".[dev]"`
- `pytest -q`
- `ruff check . && ruff format --check .`
```

**Saída:**
```text
Created file implementation_plan.md
```

</details>

Criei o plano de implementação para a task **`T-008`** em `implementation_plan.md`.

Não há ambiguidades em aberto — todos os critérios de aceite de `tasks.md` estão alinhados com a `spec.md` e com a implementação atual em `src/reembolso/`.

Revise o plano e me avise se posso prosseguir com a execução.

---

## Usuário

[Aprovou o documento `implementation_plan.md`]

## Assistente

Plano aprovado! Vou começar configurando os hooks do repositório e instalando o pacote em modo editável (`pip install -e ".[dev]"`).

Enquanto a instalação do pacote conclui em segundo plano, vou criar `tests/test_e2e_exemplo.py` cobrindo todos os critérios de aceite da `T-008`.

<details>
<summary>🔧 `run_command` — Configuração de hooks e `pip install -e ".[dev]"`</summary>

**Entrada:**
```bash
git config core.hooksPath .githooks && pip install -e ".[dev]" && which reembolso pytest ruff
```

**Saída:**
```text
Successfully installed iniconfig-2.3.1 motor-reembolso-0.1.0 packaging-26.4 pluggy-1.7.0 pygments-2.21.0 pytest-9.2.0 ruff-0.17.7
/opt/pyenv/shims/reembolso
/opt/pyenv/shims/pytest
/opt/pyenv/shims/ruff
```

</details>

<details>
<summary>🔧 `write_to_file` — Criação de `tests/test_e2e_exemplo.py`</summary>

**Entrada:**
```python
import json
import subprocess
from decimal import Decimal
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EXEMPLO_INPUT = ROOT_DIR / "exemplos" / "despesas-exemplo.json"

ITENS_ESPERADOS: list[tuple[str, str, Decimal, Decimal]] = [
    ("d-001", "aprovado", Decimal("72.50"), Decimal("72.50")),
    ("d-002", "parcial", Decimal("38.00"), Decimal("17.50")),
    ("d-003", "aprovado", Decimal("100.00"), Decimal("100.00")),
    ("d-004", "recusado", Decimal("100.01"), Decimal("0.00")),
    ("d-005", "recusado", Decimal("89.00"), Decimal("0.00")),
    ("d-006", "aprovado", Decimal("54.90"), Decimal("54.90")),
    ("d-007", "recusado", Decimal("54.90"), Decimal("0.00")),
    ("d-008", "recusado", Decimal("41.00"), Decimal("0.00")),
    ("d-009", "recusado", Decimal("-45.00"), Decimal("0.00")),
    ("d-010", "aprovado", Decimal("480.00"), Decimal("480.00")),
    ("d-011", "aprovado", Decimal("33.33"), Decimal("33.33")),
    ("d-012", "aprovado", Decimal("47.20"), Decimal("47.20")),
    ("d-013", "recusado", Decimal("690.00"), Decimal("0.00")),
    ("d-014", "aprovado", Decimal("61.00"), Decimal("61.00")),
]


def test_e2e_cli_despesas_exemplo(tmp_path: Path) -> None:
    output_path = tmp_path / "resultado.json"

    proc = subprocess.run(
        [
            "reembolso",
            "calcular",
            "--input",
            str(EXEMPLO_INPUT),
            "--output",
            str(output_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0, f"CLI falhou com stderr: {proc.stderr}"
    assert output_path.exists()

    entrada = json.loads(
        EXEMPLO_INPUT.read_text(encoding="utf-8"),
        parse_float=Decimal,
        parse_int=Decimal,
    )
    saida = json.loads(
        output_path.read_text(encoding="utf-8"),
        parse_float=Decimal,
        parse_int=Decimal,
    )

    assert saida["colaborador"] == entrada["colaborador"]
    assert saida["periodo"] == entrada["periodo"]
    assert saida["em_viagem"] is True

    assert isinstance(saida["total_solicitado"], Decimal)
    assert isinstance(saida["total_reembolsavel"], Decimal)
    assert isinstance(saida["total_recusado"], Decimal)

    assert saida["total_solicitado"] == Decimal("1861.84")
    assert saida["total_reembolsavel"] == Decimal("866.43")
    assert saida["total_recusado"] == Decimal("995.41")
    assert saida["total_reembolsavel"] + saida["total_recusado"] == saida["total_solicitado"]

    itens = saida["itens"]
    assert len(itens) == 14
    assert [item["id"] for item in itens] == [esperado[0] for esperado in ITENS_ESPERADOS]

    for item, (item_id, status, valor_original, valor_reembolsado) in zip(
        itens, ITENS_ESPERADOS, strict=True
    ):
        assert item["id"] == item_id
        assert item["status"] == status
        assert isinstance(item["valor_original"], Decimal)
        assert isinstance(item["valor_reembolsado"], Decimal)
        assert item["valor_original"] == valor_original
        assert item["valor_reembolsado"] == valor_reembolsado
        assert isinstance(item["justificativa"], str)
        assert item["justificativa"].strip() != ""

    por_id = {item["id"]: item["justificativa"].lower() for item in itens}
    assert "categoria" in por_id["d-005"]
    assert "periodo" in por_id["d-008"]
    assert "estorno" in por_id["d-009"] or "valor" in por_id["d-009"]
    assert "duplicad" in por_id["d-007"]
    assert "nota fiscal" in por_id["d-004"]
    assert "nota fiscal" in por_id["d-013"]
```

**Saída:**
```text
Created file tests/test_e2e_exemplo.py
```

</details>

Ambiente configurado (`reembolso`, `pytest` e `ruff` prontos) e `tests/test_e2e_exemplo.py` criado. Agora vou executar a suíte de testes completa e as verificações do `ruff`.

<details>
<summary>🔧 `run_command` — Execução de `pytest -v`, `ruff check .` e `ruff format --check .`</summary>

**Entrada:**
```bash
pytest -v && ruff check . && ruff format --check .
```

**Saída:**
```text
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/antigravity/angelasoler/motor-reembolso-sdd
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0
collected 63 items

tests/test_e2e_exemplo.py .                                              [  1%]
tests/test_rf01_parser.py .............                                  [ 22%]
tests/test_rf02_elegibilidade.py ..................                      [ 50%]
tests/test_rf03_rf04_duplicatas_nf.py ......                             [ 60%]
tests/test_rf05_rf06_viagem_tetos.py .......                             [ 71%]
tests/test_rf07_hospedagem.py ...........                                [ 88%]
tests/test_rf08_cli_serializer.py ......                                 [ 98%]
tests/test_smoke.py .                                                    [100%]

============================== 63 passed in 0.30s ==============================
All checks passed!
37 files already formatted
```

</details>

Todos os 63 testes passaram (incluindo o novo teste E2E) e `ruff check` / `ruff format --check` passaram sem erros. Agora vou registrar o commit da `T-008` para obter o hash e atualizar a matriz de cobertura em `tasks.md`.

<details>
<summary>🔧 `run_command` — Commit da T-008</summary>

**Entrada:**
```bash
git add tests/test_e2e_exemplo.py && SKIP_SESSION_CHECK=1 git commit -m "test(T-008): adiciona teste E2E via CLI com exemplos/despesas-exemplo.json" && git rev-parse --short HEAD
```

**Saída:**
```text
All checks passed!
37 files already formatted
...............................................................          [100%]
⚠️  Bypass explícito (SKIP_SESSION_CHECK=1): commit intermediário sem export em docs/sessions/. Exporte ao fim da sessão.
[main db74706] test(T-008): adiciona teste E2E via CLI com exemplos/despesas-exemplo.json
 1 file changed, 93 insertions(+)
 create mode 100644 tests/test_e2e_exemplo.py
db74706
```

</details>

Commit `db74706` registrado com sucesso. Atualizei `specs/001-motor-reembolso/tasks.md` marcando `- [x] **T-008**` e registrando `Concluída (db74706)` na matriz de cobertura, e tentei exportar via `export_transcript.py` (que retornou exit code `2` / `TRANSCRIPT_NOT_FOUND`), gerando então este arquivo em modo verbatim.
