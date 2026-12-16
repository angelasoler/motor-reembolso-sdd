# Regras de Documentos SDD (`specs/`)

- **Nunca reescreva do zero** um documento de `specs/` descartando seções estruturais existentes ou do template.
- **Preservar rastreabilidade:**
  - Mantenha consistência de IDs entre `spec.md`, `tasks.md`, `DECISIONS.md` e `tests/` (neste projeto: `RF-01`..`RF-08`).
  - Em `tasks.md`, mantenha a matriz **`## Cobertura`** (`Regra da spec | Task | Teste`), a seção **`## Fase 5 — Envelope`** e atualize o **`Commit:`** ao concluir cada task.
- Toda alteração de regra ou escopo em `spec.md` exige entrada correspondente em `DECISIONS.md`.
