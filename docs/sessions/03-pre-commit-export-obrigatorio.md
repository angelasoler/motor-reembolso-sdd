# Sessão 03 — Pre-commit obrigatório para exportação de sessão

- **Data:** 2026-12-15
- **Harness:** Antigravity (AGY)
- **Origem:** dump verbatim da sessão (sandbox remoto sem transcript_full.jsonl)

---

## Usuário

o pre commmit de exportacao de sessao deve retornar exit 1 pois é obrigatorio exportar a sessao antes de comitar

## Assistente

<details>
<summary>🔧 `view_file` — Read pre-commit hook</summary>

**Entrada:**
```json
{
  "AbsolutePath": "/home/antigravity/angelasoler/motor-reembolso-sdd/.githooks/pre-commit"
}
```

**Saída:**
```text
1: #!/usr/bin/env bash
2: set -euo pipefail
3: 
4: STAGED_CODE=$(git diff --cached --name-only -- 'src/' 'tests/' || true)
5: 
6: if [ -n "$STAGED_CODE" ]; then
7:   if command -v ruff >/dev/null 2>&1; then
8:     ruff check .
9:     ruff format --check .
10:   fi
11:   if command -v pytest >/dev/null 2>&1; then
12:     pytest -q
13:   fi
14: fi
15: 
16: STAGED_SESSIONS=$(git diff --cached --name-only -- 'docs/sessions/' || true)
17: if [ -z "$STAGED_SESSIONS" ]; then
18:   echo "ℹ️  Lembrete: verifique se a sessão atual foi exportada em docs/sessions/ (skill export-session)."
19: fi
```

</details>

<details>
<summary>🔧 `replace_file_content` — Enforce session export in pre-commit hook</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/angelasoler/motor-reembolso-sdd/.githooks/pre-commit",
  "StartLine": 16,
  "EndLine": 20,
  "ReplacementContent": "STAGED_SESSIONS=$(git diff --cached --name-only -- 'docs/sessions/' || true)\nif [ -z \"$STAGED_SESSIONS\" ]; then\n  echo \"❌ Erro: é obrigatório exportar e adicionar a sessão em docs/sessions/ (skill export-session) antes de commitar.\" >&2\n  exit 1\nfi"
}
```

**Saída:**
```text
Updated .githooks/pre-commit
```

</details>

<details>
<summary>🔧 `run_command` — Test pre-commit block and export script</summary>

**Entrada:**
```json
{
  "CommandLine": "git add .githooks/pre-commit && set +e && ./.githooks/pre-commit; echo \"Pre-commit exit code sem session staged: $?\" && python3 .agents/skills/export-session/scripts/export_transcript.py --conversation-id \"8a4f3e15-63e0-469b-aad6-5acb6f2d1e48\" --artifact-dir \"/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/8a4f3e15-63e0-469b-aad6-5acb6f2d1e48\" --sessions-dir docs/sessions --slug \"pre-commit-export-obrigatorio\"; echo \"Export script exit code: $?\""
}
```

**Saída:**
```text
❌ Erro: é obrigatório exportar e adicionar a sessão em docs/sessions/ (skill export-session) antes de commitar.
Pre-commit exit code sem session staged: 1
TRANSCRIPT_NOT_FOUND: nenhum transcript_full.jsonl ou transcript.jsonl materializado em disco. Use o Modo 2 (fallback verbatim).
Export script exit code: 2
```

</details>
