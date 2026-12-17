# Plano Técnico: Motor de Cálculo de Reembolso

> **Status:** Plano v1.2 (alinhado à Spec v1.2; pronto para execução das tasks `T-010`..`T-012`).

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
├── models.py       # Dataclasses imutáveis de entrada, política e saída
├── parser.py       # Leitura JSON da entrada (parse_float=Decimal), validação e RF-01
├── policy.py       # Leitura/validação de política externa JSON, política padrão embutida e resolução por CC
├── engine.py       # Pipeline puro de regras: RF-02 a RF-07 parametrizado pela política do CC
├── serializer.py   # Totais (RF-08) e serialização JSON com Decimal -> número JSON
└── cli.py          # Subcomando `calcular --input ... --output ... [--politica ...]` e códigos de saída

tests/
├── test_rf01_parser.py
├── test_politica.py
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
      │ lê despesas JSON + política JSON (ou política padrão embutida)
      ▼
[Parser & Normalizador (parser.py)] + [Política (policy.py)]  ── RF-01
      │ gera EntradaNormalizada + PoliticaEfetiva (resolvida para o CC e validada contra vigencia)
      ▼
[Motor de Regras (engine.py)]        ── RF-02 a RF-07
      ├─ 1. Elegibilidade básica (valor > 0, período, categoria permitida com limite > 0 no CC)
      ├─ 2. Detecção de duplicatas (chave com fornecedor normalizado)
      ├─ 3. Obrigatoriedade de Nota Fiscal (valor > limite_sem_nf da política)
      ├─ 4. Identificação de viagem (hospedagem elegível pós RF-02..04)
      └─ 5. Aplicação de tetos (FIFO diário para periodicidade=="dia"; diárias para periodicidade=="diaria")
      │ gera ResultadoReembolso
      ▼
[Serializador JSON (serializer.py)]  ── RF-08
```

## 3. Modelo de Dados (em memória)
- `Periodo(competencia: str, inicio: date, fim: date)`
- `Colaborador(id: str, nome: str, centro_custo: str)`
- `DespesaEntrada(id: str, data: date, categoria: str, descricao: str, fornecedor: str, valor: Decimal, tem_nota_fiscal: bool)`
- `RegraCategoria(limite: Decimal, periodicidade: Literal["dia", "diaria"])`
- `TabelaPoliticas(versao: str, vigencia: date, padrao: dict[str, RegraCategoria], centros_custo: dict[str, dict[str, RegraCategoria]], nota_fiscal_obrigatoria_acima_de: Decimal, acrescimo_em_viagem_percentual: Decimal)`
- `PoliticaEfetiva(categorias: dict[str, RegraCategoria], nota_fiscal_obrigatoria_acima_de: Decimal, fator_viagem: Decimal)`
- `ItemResultado(id: str, status: Literal["aprovado", "parcial", "recusado"], valor_original: Decimal, valor_reembolsado: Decimal, justificativa: str)`
- `ResultadoReembolso(colaborador: Colaborador, periodo: Periodo, em_viagem: bool, total_solicitado: Decimal, total_reembolsavel: Decimal, total_recusado: Decimal, itens: list[ItemResultado])`

## 4. Decisões Técnicas e Alternativas Descartadas
- **`argparse` em vez de `typer`/`click`:** Zero dependências externas em runtime, reduzindo risco de erro de ambiente na correção.
- **`dataclasses` + `Decimal` em vez de `pydantic`:** Mantém o núcleo leve e com controle explícito de arredondamento (`ROUND_HALF_UP`).
- **`json.loads(..., parse_float=Decimal)` em vez de converter `float` depois:** Evita perda de precisão binária já no parsing do JSON (ex.: `33.333`) e na leitura dos tetos em `politica-v4.json`.
- **Serialização numérica de `Decimal`:** Valores quantizados em 2 casas (`Decimal("0.01")`) são convertidos para `float` apenas no `serializer.py` ao emitir o JSON final, preservando simetria numérica com `exemplos/despesas-exemplo.json` sem jamais usar `float` nos cálculos.
- **Módulo dedicado `policy.py` + `PoliticaEfetiva`:** Isola o parsing/validação de `politica-v4.json`, a normalização de chaves (`centro_custo` em `strip().upper()`, categorias em `strip().lower()`), a regra de lista fechada por CC e o fallback para `padrao`, mantendo `engine.py` puro e sem I/O.
- **Política padrão embutida como default:** Garante retrocompatibilidade quando `--politica` não é passado na CLI e nas chamadas diretas de `processar_despesas(entrada)` nos testes existentes (`T-001`..`T-009`).

## 5. Estratégia de Testes (`tests/`)
- **Testes unitários por requisito:** `test_rf01_parser.py`, `test_politica.py` (schema, normalização, vigência, fallback padrão, lista fechada e bloqueio `limite <= 0`), `test_rf02_elegibilidade.py`, `test_rf03_rf04_duplicatas_nf.py`, `test_rf05_rf06_viagem_tetos.py`, `test_rf07_hospedagem.py` e `test_rf08_cli_serializer.py`.
- **Teste de integração (E2E):** `test_e2e_exemplo.py` mantém o teste contra `exemplos/despesas-exemplo.json` sem `--politica` (política padrão) e adiciona execuções com `--politica exemplos/envelope/politica-v4.json` sobre `exemplos/despesas-exemplo.json` (`CC-ENG-PLATAFORMA`: `hospedagem` recusada e `em_viagem == false`), `exemplos/envelope/despesas-envelope.json` (`CC-COMERCIAL`: `representacao`) e `exemplos/envelope/despesas-envelope-cc-desconhecido.json` (`CC-SUPORTE-N2`: fallback padrão).

