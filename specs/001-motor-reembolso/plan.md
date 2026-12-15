# Plano Técnico: Motor de Cálculo de Reembolso

> **Status:** Plano v1.1 fechado (alinhado à Spec v1.1; pronto para execução das tasks).

## 1. Stack Escolhida
- **Linguagem:** Python 3.12+
- **Empacotamento:** `pyproject.toml` com `setuptools` (layout `src/`), instalação editável via `pip install -e ".[dev]"` e entry point CLI `reembolso`
- **CLI:** `argparse` (stdlib)
- **Precisão monetária:** `decimal.Decimal` (`ROUND_HALF_UP`, 2 casas decimais), usando `json.loads(..., parse_float=Decimal, parse_int=Decimal)` na leitura
- **Testes:** `pytest`
- **Lint / Formatação:** `ruff` (`ruff check .` e `ruff format --check .`)

## 2. Arquitetura e Estrutura de Pastas

```
src/reembolso/
├── __init__.py
├── models.py       # Dataclasses imutáveis de entrada e saída
├── parser.py       # Leitura JSON (parse_float=Decimal), validação estrutural e RF-01
├── engine.py       # Pipeline puro de regras: RF-02 a RF-07
├── serializer.py   # Totais (RF-08) e serialização JSON com Decimal -> número 2 casas
└── cli.py          # Subcomando `calcular --input ... --output ...` e códigos de saída

tests/
├── test_rf01_parser.py
├── test_rf02_elegibilidade.py
├── test_rf03_rf04_duplicatas_nf.py
├── test_rf05_rf06_viagem_tetos.py
├── test_rf07_hospedagem.py
├── test_rf08_cli_serializer.py
└── test_e2e_exemplo.py
```

Fluxo de dados:
```
[CLI (cli.py)]
      │ lê arquivo JSON
      ▼
[Parser & Normalizador (parser.py)]  ── RF-01
      │ gera EntradaNormalizada
      ▼
[Motor de Regras (engine.py)]        ── RF-02 a RF-07
      ├─ 1. Elegibilidade básica (valor > 0, período, categoria)
      ├─ 2. Detecção de duplicatas (chave com fornecedor normalizado)
      ├─ 3. Obrigatoriedade de Nota Fiscal (valor > 100.00)
      ├─ 4. Identificação de viagem (hospedagem elegível pós RF-02..04)
      └─ 5. Aplicação de tetos (FIFO diário para alimentação/transporte; diárias para hospedagem)
      │ gera ResultadoReembolso
      ▼
[Serializador JSON (serializer.py)]  ── RF-08
```

## 3. Modelo de Dados (em memória)
- `Periodo(competencia: str, inicio: date, fim: date)`
- `Colaborador(id: str, nome: str, centro_custo: str)`
- `DespesaEntrada(id: str, data: date, categoria: str, descricao: str, fornecedor: str, valor: Decimal, tem_nota_fiscal: bool)`
- `ItemResultado(id: str, status: Literal["aprovado", "parcial", "recusado"], valor_original: Decimal, valor_reembolsado: Decimal, justificativa: str)`
- `ResultadoReembolso(colaborador: Colaborador, periodo: Periodo, em_viagem: bool, total_solicitado: Decimal, total_reembolsavel: Decimal, total_recusado: Decimal, itens: list[ItemResultado])`

## 4. Decisões Técnicas e Alternativas Descartadas
- **`argparse` em vez de `typer`/`click`:** Zero dependências externas em runtime, reduzindo risco de erro de ambiente na correção.
- **`dataclasses` + `Decimal` em vez de `pydantic`:** Mantém o núcleo leve e com controle explícito de arredondamento (`ROUND_HALF_UP`).
- **`json.loads(..., parse_float=Decimal)` em vez de converter `float` depois:** Evita perda de precisão binária já no parsing do JSON (ex.: `33.333`).
- **Serialização numérica de `Decimal`:** Valores quantizados em 2 casas (`Decimal("0.01")`) são convertidos para `float` apenas no `serializer.py` ao emitir o JSON final, preservando simetria numérica com `exemplos/despesas-exemplo.json` sem jamais usar `float` nos cálculos.
- **Pipeline em funções puras (`engine.py`):** Facilita absorver mudanças de requisito no Dia 2 (basta ajustar ou inserir uma fase sem reescrever I/O).

## 5. Estratégia de Testes (`tests/`)
- **Testes unitários por requisito:** `test_rf01_parser.py`, `test_rf02_elegibilidade.py`, `test_rf03_rf04_duplicatas_nf.py`, `test_rf05_rf06_viagem_tetos.py`, `test_rf07_hospedagem.py` e `test_rf08_cli_serializer.py`, cobrindo caminho feliz e casos de borda.
- **Teste de integração (E2E):** `test_e2e_exemplo.py` executa a CLI contra `exemplos/despesas-exemplo.json` validando todos os 14 itens, totais e invariante `total_reembolsavel + total_recusado == total_solicitado`.

