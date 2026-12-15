# Especificação: Motor de Cálculo de Reembolso

> **Status:** Rascunho inicial (ambiguidades principais resolvidas; demais seções em aberto para discussão).

## 1. Objetivo
Calcular o valor reembolsável das despesas corporativas de um colaborador em um período de competência, emitindo a decisão e a justificativa para cada item.

## 2. Interface (CLI)
- Comando: `<comando> calcular --input <despesas.json> --output <resultado.json>`
- Entrada: formato definido em `exemplos/despesas-exemplo.json`.
- Saída: `[A DEFINIR — schema detalhado será especificado na próxima etapa]`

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
| 8 | Precisão decimal | Arredondamento para 2 casas decimais (`ROUND_HALF_UP`) | Padrão monetário brasileiro (centavos) |
| 9 | Despesa em fim de semana | Elegível normalmente (sem restrição de dia útil) | A política não restringe reembolso a dias úteis |
| 10 | Case-sensitivity de categoria | Normalizar categoria (lowercase) antes de validar | Evita recusa indevida por diferença de capitalização |
| 11 | Fora do período / Categoria inválida | Recusa integralmente com justificativa | Itens 7 e 9 da política do RH |

## 4. Requisitos Funcionais e Critérios de Aceite
`[A DEFINIR]`

## 5. Fora de Escopo
`[A DEFINIR]`
