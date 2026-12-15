---
name: export-session
description: Exporta o histórico completo da sessão atual para docs/sessions/NN-descricao.md (dump fiel equivalente ao /export do Claude Code, sem resumir).
---
# Export Session

Use esta skill ao final de cada sessão de trabalho (ou antes de um commit importante) para gerar o **dump completo** da conversa exigido pelo desafio SDD em `docs/sessions/`.

> **Regra absoluta:** **NUNCA resuma** prompts, respostas, blocos de código ou saídas de ferramentas. O objetivo é replicar fielmente o `/export` do Claude Code.

## Modo 1 — Dump direto via script (zero tokens)

Sempre tente primeiro o script determinístico em Python:

```bash
python3 .agents/skills/export-session/scripts/export_transcript.py \
  --conversation-id "<conversation-id>" \
  --artifact-dir "<artifact-dir>" \
  --sessions-dir docs/sessions \
  --slug "<descricao-curta>"
```

- Se retornar **exit code `0`**: o arquivo `docs/sessions/NN-descricao-curta.md` foi gerado diretamente do JSONL. Confirme o caminho ao usuário e encerre.

## Modo 2 — Fallback Verbatim (quando o script retorna exit code `2` / `TRANSCRIPT_NOT_FOUND`)

Em sandboxes remotos onde `transcript_full.jsonl` não é gravado em disco, o script retorna `2`. Nesse caso:

1. Avise ao usuário que o sandbox remoto não materializou o JSONL em disco e que a exportação será feita em modo verbatim.
2. Liste `docs/sessions/` para determinar o próximo número sequencial (`01`, `02`, `03`, ...).
3. Grave `docs/sessions/NN-descricao-curta.md` reproduzindo **na íntegra** (sem omitir nem resumir nada) toda a conversa da sessão atual neste formato:

```markdown
# Sessão NN — <Título curto>

- **Data:** YYYY-MM-DD
- **Harness:** Antigravity (AGY)
- **Origem:** dump verbatim da sessão (sandbox remoto sem transcript_full.jsonl)

---

## Usuário

<texto exato do prompt enviado pelo usuário>

## Assistente

<resposta completa do assistente, com todos os blocos de código na íntegra>

<details>
<summary>🔧 `<nome_da_ferramenta>` — <resumo da chamada></summary>

**Entrada:**
```json
{...}
```

**Saída:**
```text
<saída completa retornada pela ferramenta>
```

</details>
```

4. Confirme ao usuário o caminho do arquivo gerado.
