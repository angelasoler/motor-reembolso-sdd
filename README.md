# Motor de Cálculo de Reembolso — SDD

Projeto desenvolvido para o **Desafio Prático — Spec Driven Development**.

## Estrutura do Projeto

- `CLAUDE.md` — convenções do projeto para o agente
- `specs/001-motor-reembolso/` — especificação (`spec.md`), plano (`plan.md`), tarefas (`tasks.md`) e log de decisões (`DECISIONS.md`)
- `src/` — código-fonte do motor de reembolso
- `tests/` — testes automatizados
- `docs/sessions/` — exports das sessões de trabalho
- `docs/RELATORIO.md` — relatório final
- `exemplos/` — arquivo JSON de exemplo de entrada (`despesas-exemplo.json`)

## Como rodar

Requer **Python 3.12+**.

```bash
# 1. Instalar o pacote em modo editável com dependências de desenvolvimento
pip install -e ".[dev]"

# 2. Executar o cálculo de reembolso via CLI
reembolso calcular --input exemplos/despesas-exemplo.json --output resultado.json
```

## Como testar

```bash
# Executar a suíte de testes
pytest -q

# Verificar lint e formatação
ruff check . && ruff format --check .
```
