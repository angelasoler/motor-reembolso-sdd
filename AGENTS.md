# AGENTS.md

Motor de cálculo de reembolso de despesas corporativas (CLI Python 3.12+ que lê JSON de despesas e emite JSON com valor reembolsável e justificativa).

## Mapa e Fonte da Verdade
- `specs/001-motor-reembolso/spec.md` — **o quê** e **por quê** (regras de negócio)
- `specs/001-motor-reembolso/plan.md` — **como** (stack, arquitetura, testes)
- `specs/001-motor-reembolso/tasks.md` — **ordem de execução** (`T-001`..`T-009`)
- `specs/001-motor-reembolso/DECISIONS.md` — log de mudanças da spec
- `src/reembolso/` — código-fonte | `tests/` — testes `pytest` | `docs/sessions/` — sessões exportadas

## Comandos
```bash
git config core.hooksPath .githooks
pip install -e ".[dev]"
reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json
pytest -q
ruff check . && ruff format --check .
```

## Regras de Trabalho
- Leia a task correspondente em `tasks.md` antes de implementar. Se não houver task, avise antes de codar.
- Explicação no chat que não está na spec é **bug de spec**: pare, atualize `spec.md` e registre em `DECISIONS.md`.
- Commits obrigatórios (validados por hook): `feat(T-XXX): ...`, `fix(T-XXX): ...`, `test(T-XXX): ...`, `refactor(T-XXX): ...`, `docs(T-XXX): ...`, `docs(spec|plan|tasks|decisions|session|relatorio): ...`, `chore: ...`.
- TDD: escreva o teste antes da implementação; nunca altere ou enfraqueça testes para fazê-los passar sem revisar a spec.
- Use a abordagem mais simples que atende à spec (sem over-engineering; fora de escopo: banco, API web, GUI, integrações).
- Ao fim de cada sessão, exporte o histórico completo da conversa em `docs/sessions/NN-descricao.md` usando a skill `export-session` (para commits intermediários na mesma sessão, use `SKIP_SESSION_CHECK=1 git commit ...`).

## Armadilhas (Quirks)
- **Dinheiro:** use sempre `decimal.Decimal` (`ROUND_HALF_UP`, 2 casas) e `json.loads(..., parse_float=Decimal, parse_int=Decimal)` — nunca `float` em cálculos.

