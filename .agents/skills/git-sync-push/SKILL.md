---
name: git-sync-push
description: >-
  Use sempre antes de executar git push para sincronizar a branch local com o remoto
  via pull --rebase (evitando rejeições por commits feitos em outras sessões) e
  revalidar testes e lint antes de enviar.
---

# Git Sync & Push

Use esta skill antes de qualquer `git push` em repositórios com múltiplas sessões paralelas.

## Passos

1. **Verificar estado local:**
   ```bash
   git status -s
   ```
   Se houver alterações não commitadas que precisem entrar antes do rebase, avise ou commite conforme o fluxo do projeto (`docs/sessions/` exportado quando aplicável).

2. **Buscar e inspecionar divergência com o remoto:**
   ```bash
   BRANCH=$(git branch --show-current)
   git fetch origin
   git log --oneline --left-right "HEAD...origin/${BRANCH}"
   ```

3. **Aplicar pull com rebase:**
   ```bash
   git pull --rebase origin "$BRANCH"
   ```
   - Se houver conflito, **pare**, informe os arquivos em conflito ao usuário e não force push.

4. **Revalidar após rebase (se novos commits remotos entraram):**
   ```bash
   pytest -q && ruff check . && ruff format --check .
   ```

5. **Enviar para o remoto e confirmar:**
   ```bash
   git push origin "$BRANCH" && git status -s
   ```
