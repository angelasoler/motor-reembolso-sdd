# Sessão 08 — Regra escopada specs/AGENTS.md e restauração da matriz Cobertura

- **Data:** 2026-12-15
- **Harness:** Antigravity (AGY)
- **Origem:** dump verbatim da sessão (sandbox remoto sem transcript_full.jsonl)

---

## Usuário

/learn  identifiquei tambem que no tasks md tinha uma seccao cobertura que foi removida, como e porque isso aconteceu? assim com em spec acabos usando FN em vezzde RN?

## Assistente

<details>
<summary>🔧 `run_command` — Inspect template tasks.md, spec.md and git log</summary>

**Entrada:**
```json
{
  "CommandLine": "git show 7196a72:template/specs/001-motor-reembolso/tasks.md && echo \"=== TEMPLATE SPEC ===\" && git show 7196a72:template/specs/001-motor-reembolso/spec.md | head -n 65"
}
```

**Saída:**
```text
# Tasks — Motor de Cálculo de Reembolso
...
## Fase 5 — Envelope (criar no Dia 2)
...
## Cobertura
| Regra da spec | Task | Teste |
...
```

</details>

<details>
<summary>🔧 `write_to_file` — Write learning_proposal.md artifact</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/8a4f3e15-63e0-469b-aad6-5acb6f2d1e48/learning_proposal.md"
}
```

**Saída:**
```text
Created learning_proposal.md
```

</details>

### Como e por que isso aconteceu (histórico do Git)

Ao comparar o template original (`7196a72`) com os commits iniciais de preenchimento (`a49ead9`, `3db8500`, `f593c05`):
- O `template/specs/001-motor-reembolso/tasks.md` trazia as Fases 1–5 (incluindo **`## Fase 5 — Envelope`**), campo `Commit:` por task e a tabela **`## Cobertura`** (`Regra da spec | Task | Teste`), enquanto o `template/specs/001-motor-reembolso/spec.md` usava IDs **`RN-001`..`RN-00N`** e **`AMB-001`**.
- Nos commits `3db8500` e `f593c05`, `spec.md` e `tasks.md` foram **reescritos do zero** em vez de preencher o template existente — o que descartou silenciosamente a matriz `## Cobertura` / `Fase 5 — Envelope` e adotou `RF-01`..`RF-08` no lugar de `RN-001`.

Criei a proposta de aprendizado em `learning_proposal.md` sugerindo:
1. Criar uma regra escopada em `specs/AGENTS.md` proibindo reescrever documentos de `specs/` descartando seções estruturais/matrizes de rastreabilidade.
2. Restaurar **`## Cobertura`** e **`## Fase 5 — Envelope`** em `tasks.md` (já com `T-001` e `T-002` preenchidas, mantendo `RF-01`..`RF-08` para não quebrar o código/testes já commitados).

---

## Usuário

[Aprovou `learning_proposal.md`]

## Assistente

<details>
<summary>🔧 `write_to_file` — Create scoped rule specs/AGENTS.md</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/angelasoler/motor-reembolso-sdd/specs/AGENTS.md"
}
```

**Saída:**
```text
Created specs/AGENTS.md
```

</details>

<details>
<summary>🔧 `replace_file_content` — Restore Fase 5 and Cobertura in tasks.md</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/angelasoler/motor-reembolso-sdd/specs/001-motor-reembolso/tasks.md"
}
```

**Saída:**
```text
Updated specs/001-motor-reembolso/tasks.md
```

</details>
