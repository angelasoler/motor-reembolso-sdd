# AGENTS.md

## O projeto
Motor de cálculo de reembolso de despesas corporativas. CLI que lê um JSON de despesas e emite um JSON com o valor reembolsável e a justificativa de cada item.

## Fonte da verdade
- `specs/001-motor-reembolso/spec.md` — **o quê** e **por quê** (regras de negócio)
- `specs/001-motor-reembolso/plan.md` — **como** (stack e arquitetura)
- `specs/001-motor-reembolso/tasks.md` — **ordem de execução** (`T-001`..`T-0NN`)
- `specs/001-motor-reembolso/DECISIONS.md` — log de mudanças da spec

## Regras de trabalho
- Leia a task correspondente em `tasks.md` antes de implementar. Se não houver task, avise antes de codar.
- Explicação no chat que não está na spec é **bug de spec**: pare, atualize `spec.md` e registre em `DECISIONS.md`.
- Padrão de commit obrigatório: `feat(T-XXX): ...`, `test(T-XXX): ...`, `docs(spec): ...`, `docs(plan): ...`, `docs(tasks): ...`, `chore: ...`.
- Nenhuma regra de negócio entra sem teste automatizado.
- Ao fim de cada sessão, registre o resumo em `docs/sessions/NN-descricao.md` usando a skill `export-session`.

## Stack e comandos
- Linguagem: Python 3.12+
- CLI: `reembolso calcular --input <arquivo.json> --output <resultado.json>`
- Testes: `pytest`
- Lint/format: `ruff check .` e `ruff format --check .`

## Convenções críticas
- Valores monetários: usar sempre `decimal.Decimal` (`ROUND_HALF_UP`, 2 casas decimais) — nunca `float`.

## Fora de escopo
- Banco de dados, API web, interface gráfica ou integração com sistemas externos.
