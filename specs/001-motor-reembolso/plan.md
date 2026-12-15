# Plano Técnico: Motor de Cálculo de Reembolso

> **Status:** Plano v1 fechado (pronto para quebra em `tasks.md`).

## 1. Stack Escolhida
- **Linguagem:** Python 3.12+
- **Empacotamento:** `pyproject.toml` com entry point CLI (`reembolso`)
- **CLI:** `argparse` (stdlib)
- **Precisão monetária:** `decimal.Decimal` (`ROUND_HALF_UP`, 2 casas decimais)
- **Testes:** `pytest`
- **Lint / Formatação:** `ruff`

## 2. Arquitetura em Blocos

```
[CLI (cli.py)]
      │ lê JSON de entrada
      ▼
[Parser & Normalizador (parser.py)]  ── RF-01
      │ gera lista de Despesa normalizada
      ▼
[Motor de Regras (engine.py)]        ── RF-02 a RF-07
      ├─ 1. Elegibilidade básica (valor > 0, período, categoria)
      ├─ 2. Detecção de duplicatas
      ├─ 3. Obrigatoriedade de Nota Fiscal (valor > 100.00)
      ├─ 4. Identificação de viagem (hospedagem aprovada no período)
      └─ 5. Aplicação de tetos (diário para alimentação/transporte; por diária para hospedagem)
      │ gera ResultadoReembolso
      ▼
[Serializador JSON (serializer.py)]  ── RF-08
```

## 3. Modelo de Dados (em memória)
- `Periodo(competencia: str, inicio: date, fim: date)`
- `Colaborador(id: str, nome: str, centro_custo: str)`
- `DespesaEntrada(id: str, data: date, categoria: str, descricao: str, fornecedor: str, valor: Decimal, tem_nota_fiscal: bool)`
- `ItemResultado(id: str, status: Literal["aprovado", "parcial", "recusado"], valor_original: Decimal, valor_reembolsado: Decimal, justificativa: str)`
- `ResultadoReembolso(colaborador, periodo, em_viagem: bool, total_solicitado: Decimal, total_reembolsavel: Decimal, total_recusado: Decimal, itens: list[ItemResultado])`

## 4. Decisões Técnicas e Alternativas Descartadas
- **`argparse` em vez de `typer`/`click`:** Zero dependências externas em runtime, reduzindo risco de erro de ambiente na correção.
- **`dataclasses` + `Decimal` em vez de `pydantic`:** Mantém o núcleo leve e com controle explícito de arredondamento (`ROUND_HALF_UP`).
- **Pipeline em fases puras (`engine.py`):** Facilita absorver mudanças de requisito no Dia 2 (basta ajustar ou inserir uma fase sem reescrever I/O).

## 5. Estratégia de Testes (`tests/`)
- **Testes unitários por requisito:** `test_rf01_...` até `test_rf08_...` cobrindo caminho feliz e casos de borda.
- **Teste de integração (E2E):** execução da CLI contra `exemplos/despesas-exemplo.json` validando totais, status e justificativas.
