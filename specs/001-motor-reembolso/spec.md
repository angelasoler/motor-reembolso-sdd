# Especificação: Motor de Cálculo de Reembolso

> **Status:** Spec v1 fechada (pronta para detalhamento de `plan.md` e `tasks.md`).

## 1. Objetivo
Calcular o valor reembolsável das despesas corporativas de um colaborador em um período de competência, emitindo a decisão (`aprovado`, `parcial` ou `recusado`) e a justificativa para cada item.

## 2. Interface (CLI)
- **Comando:** `<comando> calcular --input <despesas.json> --output <resultado.json>`
- **Entrada:** formato definido em `exemplos/despesas-exemplo.json`.
- **Saída (JSON):**
  - Raiz: `colaborador`, `periodo`, `em_viagem` (booleano), `total_solicitado`, `total_reembolsavel`, `total_recusado` e `itens`.
  - Cada item em `itens`: `id`, `status` (`aprovado` | `parcial` | `recusado`), `valor_original`, `valor_reembolsado`, `justificativa`.

## 3. Ambiguidades Resolvidas (Política de Reembolso)

| # | Ambiguidade | Decisão | Justificativa |
|---|---|---|---|
| 1 | Limite diário (Alimentação R$ 60 / Transporte R$ 80) | Soma todas as despesas da mesma categoria no mesmo dia | Evita burlar o teto diário dividindo gastos em múltiplos recibos |
| 2 | Reembolso parcial (acima do limite) | Paga até o teto aplicável e corta o excedente | Interpretação padrão de teto corporativo sem penalizar o valor elegível |
| 3 | Nota fiscal obrigatória "acima de R$ 100" | Exige NF apenas se `valor > 100.00` (R$ 100,00 passa), validado sobre o valor original antes do teto | "Acima de" é estritamente maior que; sem NF exigida, o item é inelegível |
| 4 | Colaborador "em viagem" (+50% nos limites) | Considera em viagem se houver despesa de `hospedagem` aprovada no período | Na ausência de campo explícito na entrada, hospedagem aprovada comprova deslocamento |
| 5 | Diárias de hospedagem (R$ 250/diária) | Extrai quantidade de diárias/noites da descrição; se ausente, assume 1 | Evita recusar hospedagens legítimas de múltiplos dias por falta de campo |
| 6 | Estorno / Valor negativo | Despesas com `valor <= 0` são recusadas/ignoradas | Reembolso trata apenas despesas positivas; estornos são tratados fora do motor |
| 7 | Duplicatas | Mesma `data` + `categoria` + `fornecedor` + `valor`: mantém a 1ª e recusa a 2ª | Evita pagamento em dobro sem penalizar o lançamento original |
| 8 | Precisão decimal | Arredondamento para 2 casas decimais (meio para cima) | Padrão monetário brasileiro (centavos) |
| 9 | Despesa em fim de semana | Elegível normalmente (sem restrição de dia útil) | A política não restringe reembolso a dias úteis |
| 10 | Case-sensitivity de categoria | Normalizar categoria (minúsculas) antes de validar | Evita recusa indevida por diferença de capitalização |
| 11 | Fora do período / Categoria inválida | Recusa integralmente com justificativa | Itens 7 e 9 da política do RH |

## 4. Requisitos Funcionais e Critérios de Aceite

### RF-01 — Leitura e normalização da entrada
- **Descrição:** O sistema lê o JSON de entrada, normaliza `categoria` para minúsculas e arredonda `valor` para 2 casas decimais.
- **Critério de aceite:** Uma despesa com `"categoria": "ALIMENTACAO"` e `"valor": 33.333` é tratada como `"alimentacao"` e `33.33`.

### RF-02 — Validação de elegibilidade básica
- **Descrição:** Recusa integralmente (`valor_reembolsado = 0.00`, `status = recusado`) despesas com `valor <= 0`, com `data` fora do intervalo `periodo.inicio`..`periodo.fim`, ou com `categoria` fora de `{alimentacao, transporte_urbano, hospedagem}`.
- **Critério de aceite:** Itens com valor negativo, data de outro mês ou categoria `"coworking"` recebem `status = recusado`, `valor_reembolsado = 0.00` e justificativa clara.

### RF-03 — Detecção de duplicatas
- **Descrição:** Despesas com mesma `data`, `categoria` (normalizada), `fornecedor` e `valor` (normalizado) são consideradas duplicatas. A primeira ocorrência permanece elegível; as seguintes são recusadas.
- **Critério de aceite:** Dadas duas despesas idênticas na mesma data, fornecedor e valor, apenas a primeira é processada para reembolso e a segunda recebe `status = recusado` por duplicidade.

### RF-04 — Obrigatoriedade de Nota Fiscal
- **Descrição:** Despesas com `valor > 100.00` (avaliado sobre o valor original antes de qualquer teto) e `tem_nota_fiscal == false` são recusadas integralmente.
- **Critério de aceite:** Despesa de `100.00` sem NF é elegível; despesa de `100.01` sem NF recebe `status = recusado` e `valor_reembolsado = 0.00`.

### RF-05 — Identificação de viagem (+50%)
- **Descrição:** Se houver ao menos uma despesa de `hospedagem` aprovada (integral ou parcialmente) no período, `em_viagem` é `true` e os limites de todas as categorias são ampliados em 50%.
- **Critério de aceite:** Com hospedagem aprovada no período, os tetos passam para: Alimentação R$ 90,00/dia, Transporte R$ 120,00/dia e Hospedagem R$ 375,00/diária.

### RF-06 — Limites diários (Alimentação e Transporte)
- **Descrição:** Soma as despesas elegíveis da mesma categoria na mesma `data`. Se a soma exceder o teto diário aplicável, aprova até o teto e corta o excedente (`status = parcial`).
- **Critério de aceite:** Duas despesas de alimentação no mesmo dia somando R$ 110,50 (sem viagem, teto R$ 60,00) resultam em reembolso total de R$ 60,00 no dia, com corte registrado.

### RF-07 — Limite de Hospedagem por diária
- **Descrição:** O teto de hospedagem é R$ 250,00 por diária (+50% se `em_viagem`). A quantidade de diárias é extraída da `descricao` (ex.: `"2 diarias"`, `"3 noites"`); se não informada, assume-se 1 diária. Se o valor exceder o teto, paga até o teto (`status = parcial`).
- **Critério de aceite:** Hospedagem de R$ 480,00 com `"2 diarias"` e NF válida é aprovada integralmente (teto >= 2 × 250 = 500,00).

### RF-08 — Geração do JSON de saída
- **Descrição:** Emite o JSON de saída com `colaborador`, `periodo`, `em_viagem`, `total_solicitado`, `total_reembolsavel`, `total_recusado` e a lista `itens` na mesma ordem da entrada.
- **Critério de aceite:** `total_reembolsavel + total_recusado == total_solicitado` (considerando os valores originais arredondados), e todos os itens da entrada aparecem em `itens`.

## 5. Fora de Escopo (Escopo Negativo)
- Não persiste dados em banco de dados ou arquivos intermediários.
- Não possui interface web, API REST ou interface gráfica.
- Não processa estornos como crédito ou abatimento de outras despesas (itens com `valor <= 0` são recusados).
- Não valida autenticidade fiscal de notas fiscais (confia no booleano `tem_nota_fiscal`).
- Não converte moedas estrangeiras (assume valores em BRL).
