# Especificação: Motor de Cálculo de Reembolso

> **Status:** Spec v1.1 fechada (revisada antes da implementação; pronta para execução).

## 1. Objetivo
Calcular o valor reembolsável das despesas corporativas de um colaborador em um período de competência, emitindo a decisão (`aprovado`, `parcial` ou `recusado`) e a justificativa para cada item.

## 2. Interface (CLI) e Contrato de Saída
- **Comando:** `<comando> calcular --input <despesas.json> --output <resultado.json>`
- **Entrada:** formato definido em `exemplos/despesas-exemplo.json`.
- **Comportamento de entrada inválida:**
  - Arquivo de entrada ausente, ilegível, JSON malformado ou sem os campos obrigatórios (`colaborador`, `periodo`, `despesas`) deve encerrar com código de saída diferente de zero e mensagem clara de erro, sem gerar saída parcial.
  - Lista `despesas` vazia (`[]`) é válida e produz saída com `em_viagem: false`, totais `0.0` e `itens: []`.
- **Saída (JSON):**
  - Valores monetários na saída são emitidos como **números JSON** arredondados para 2 casas decimais (ex.: `72.5`, `60.0`), mantendo simetria com o JSON de entrada.
  - Raiz:
    - `colaborador`: objeto idêntico ao da entrada (`id`, `nome`, `centro_custo`)
    - `periodo`: objeto idêntico ao da entrada (`competencia`, `inicio`, `fim`)
    - `em_viagem`: booleano
    - `total_solicitado`: número
    - `total_reembolsavel`: número
    - `total_recusado`: número
    - `itens`: lista de objetos na mesma ordem da entrada, cada um com `id` (string), `status` (`"aprovado"` | `"parcial"` | `"recusado"`), `valor_original` (número), `valor_reembolsado` (número), `justificativa` (string não vazia).
  - Exemplo resumido de saída:
```json
{
  "colaborador": { "id": "c-0417", "nome": "Marina Volpi", "centro_custo": "CC-ENG-PLATAFORMA" },
  "periodo": { "competencia": "2026-07", "inicio": "2026-07-01", "fim": "2026-07-31" },
  "em_viagem": true,
  "total_solicitado": 1446.63,
  "total_reembolsavel": 1000.00,
  "total_recusado": 446.63,
  "itens": [
    {
      "id": "d-001",
      "status": "aprovado",
      "valor_original": 72.5,
      "valor_reembolsado": 72.5,
      "justificativa": "Despesa dentro do limite diario de alimentacao."
    }
  ]
}
```

## 3. Ambiguidades Resolvidas (Política de Reembolso)

| # | Ambiguidade | Decisão | Justificativa |
|---|---|---|---|
| 1 | Limite diário (Alimentação R$ 60 / Transporte R$ 80) | Soma todas as despesas elegíveis da mesma categoria no mesmo dia | Evita burlar o teto diário dividindo gastos em múltiplos recibos |
| 2 | Alocação do teto diário entre múltiplos itens no mesmo dia | Alocação FIFO (ordem de aparição na entrada): item que recebe parte do saldo fica `parcial`; item com saldo restante zero fica `recusado` | Determinístico, auditável item a item e sem arredondamento de rateio |
| 3 | Reembolso parcial (acima do limite) | Paga até o teto aplicável e corta o excedente | Interpretação padrão de teto corporativo sem penalizar o valor elegível |
| 4 | Nota fiscal obrigatória "acima de R$ 100" | Exige NF apenas se `valor > 100.00` (R$ 100,00 passa), validado sobre o valor original antes do teto | "Acima de" é estritamente maior que; sem NF exigida, o item é inelegível |
| 5 | Colaborador "em viagem" (+50% nos limites) | Considera em viagem se houver ao menos uma despesa de `hospedagem` elegível após elegibilidade básica, duplicatas e NF; o acréscimo de +50% vale para todo o período de competência | Evita circularidade com o teto da própria hospedagem e aplica o regime de viagem ao período |
| 6 | Diárias de hospedagem (R$ 250/diária) | Extrai quantidade inteira positiva de diárias/noites da descrição (`diaria(s)` / `noite(s)`, sem distinção de acento ou maiúsculas); se ausente ou `<= 0`, assume 1 | Evita recusar hospedagens legítimas de múltiplos dias por falta de campo |
| 7 | Estorno / Valor negativo (`valor <= 0`) | Despesas com `valor <= 0` recebem `status = recusado` (`0.00`) em `itens`, e **não entram** nos totalizadores (`total_solicitado`, `total_reembolsavel`, `total_recusado`) | Reembolso trata apenas despesas positivas; evita distorcer a soma ou gerar `total_recusado` negativo |
| 8 | Duplicatas | Mesma `data` + `categoria` (normalizada) + `fornecedor` (normalizado: sem espaços nas pontas e minúsculas) + `valor` (arredondado): mantém a 1ª e recusa as seguintes | Evita pagamento em dobro sem penalizar o lançamento original |
| 9 | Precisão decimal | Arredondamento para 2 casas decimais (meio para cima) | Padrão monetário brasileiro (centavos) |
| 10 | Despesa em fim de semana | Elegível normalmente (sem restrição de dia útil) | A política não restringe reembolso a dias úteis |
| 11 | Case-sensitivity de categoria | Normalizar categoria (minúsculas e sem espaços nas pontas) antes de validar | Evita recusa indevida por diferença de capitalização |
| 12 | Fora do período / Categoria inválida | Recusa integralmente com justificativa | Itens 7 e 9 da política do RH |

## 4. Ordem de Precedência e Requisitos Funcionais

As regras são aplicadas nesta ordem fixa para que o motivo da recusa seja único e determinístico:
`RF-01 (Normalização)` → `RF-02 (Elegibilidade básica)` → `RF-03 (Duplicatas)` → `RF-04 (Nota Fiscal)` → `RF-05 (Identificação de viagem)` → `RF-06 / RF-07 (Tetos)` → `RF-08 (Totais e Saída)`.

### RF-01 — Leitura e normalização da entrada
- **Descrição:** O sistema lê o JSON de entrada, normaliza `categoria` (remove espaços nas pontas e converte para minúsculas) e arredonda `valor` para 2 casas decimais (meio para cima).
- **Critério de aceite:** Uma despesa com `"categoria": " ALIMENTACAO "` e `"valor": 33.333` é tratada como `"alimentacao"` e `33.33`.

### RF-02 — Validação de elegibilidade básica
- **Descrição:** Recusa integralmente (`valor_reembolsado = 0.0`, `status = recusado`) despesas com `valor <= 0`, com `data` fora do intervalo inclusivo `periodo.inicio`..`periodo.fim`, ou com `categoria` fora de `{alimentacao, transporte_urbano, hospedagem}`.
- **Critério de aceite:** Itens com valor negativo/zero, data fora do período ou categoria `"coworking"` recebem `status = recusado`, `valor_reembolsado = 0.0` e justificativa clara.

### RF-03 — Detecção de duplicatas
- **Descrição:** Entre os itens aprovados em `RF-02`, despesas com mesma `data`, `categoria` (normalizada), `fornecedor` (normalizado: espaços nas pontas removidos e minúsculas) e `valor` (arredondado) são consideradas duplicatas. A primeira ocorrência permanece elegível; as seguintes são recusadas.
- **Critério de aceite:** Dadas duas despesas com mesma data, categoria, fornecedor (mesmo diferindo em caixa/espaços) e valor, apenas a primeira segue para `RF-04` e a segunda recebe `status = recusado` por duplicidade.

### RF-04 — Obrigatoriedade de Nota Fiscal
- **Descrição:** Entre os itens elegíveis após `RF-03`, despesas com `valor > 100.00` (avaliado sobre o valor original arredondado, antes de qualquer teto) e `tem_nota_fiscal == false` são recusadas integralmente.
- **Critério de aceite:** Despesa de `100.00` sem NF é elegível; despesa de `100.01` sem NF recebe `status = recusado` e `valor_reembolsado = 0.0`.

### RF-05 — Identificação de viagem (+50%)
- **Descrição:** Se houver ao menos uma despesa de `hospedagem` elegível após `RF-02`, `RF-03` e `RF-04` no período, `em_viagem` é `true` e os limites de todas as categorias são ampliados em 50% para todo o período de competência.
- **Critério de aceite:** Com hospedagem elegível no período, os tetos passam para: Alimentação R$ 90,00/dia, Transporte R$ 120,00/dia e Hospedagem R$ 375,00/diária, inclusive para despesas em datas anteriores ou posteriores à hospedagem.

### RF-06 — Limites diários (Alimentação e Transporte)
- **Descrição:** Agrupa as despesas elegíveis por `(data, categoria)` e percorre em ordem de aparição na entrada (FIFO). Cada item recebe o menor valor entre seu `valor_original` e o saldo restante do teto diário. Se o valor reembolsado for igual ao original, `status = aprovado`; se for positivo e menor que o original, `status = parcial`; se o saldo restante já for `0.0`, `status = recusado`.
- **Critério de aceite:** Duas despesas de alimentação no mesmo dia (`72.50` e `38.00`, sem viagem, teto `60.00`) resultam na primeira com `status = parcial` (`60.00`) e na segunda com `status = recusado` (`0.0`). Com viagem (`em_viagem = true`, teto `90.00`), resultam na primeira `aprovado` (`72.50`) e na segunda `parcial` (`17.50`).

### RF-07 — Limite de Hospedagem por diária
- **Descrição:** O teto de hospedagem é R$ 250,00 por diária (+50% se `em_viagem`). A quantidade de diárias é extraída da `descricao` buscando número inteiro antes de `diaria(s)` ou `noite(s)` (insensível a acentos e maiúsculas/minúsculas); se ausente ou `<= 0`, assume-se `1`. Se o valor exceder `diarias × teto_por_diaria`, paga até o teto (`status = parcial`); caso contrário, `status = aprovado`.
- **Critério de aceite:** Hospedagem de `480.00` com `"Hotel Rio - 2 diarias"` e NF válida é aprovada integralmente (teto `>= 500.00`). Sem indicação de diárias e valor `400.00` (sem viagem), reembolsa `250.00` com `status = parcial`.

### RF-08 — Totais e geração do JSON de saída
- **Descrição:** Emite o JSON de saída com `colaborador`, `periodo`, `em_viagem`, `total_solicitado`, `total_reembolsavel`, `total_recusado` e a lista `itens` na mesma ordem da entrada. Itens com `valor <= 0` (estornos) constam em `itens` com `status = recusado` e `valor_reembolsado = 0.0`, mas são excluídos dos totalizadores (`total_solicitado` soma apenas `valor_original > 0`; `total_recusado = total_solicitado - total_reembolsavel`).
- **Critério de aceite:** `total_reembolsavel + total_recusado == total_solicitado` sobre os itens com `valor > 0`, e todos os itens da entrada aparecem em `itens` na ordem original.

## 5. Fora de Escopo (Escopo Negativo)
- Não persiste dados em banco de dados ou arquivos intermediários.
- Não possui interface web, API REST ou interface gráfica.
- Não processa estornos como crédito ou abatimento de outras despesas (itens com `valor <= 0` são recusados e excluídos dos totalizadores).
- Não valida autenticidade fiscal de notas fiscais (confia no booleano `tem_nota_fiscal`).
- Não converte moedas estrangeiras (assume valores em BRL).

## 6. O que fica em aberto
- **Ambiguidade #5 (`RF-05` — Identificação de viagem):**
  - **O que não está definido pela fonte de entrada:** O JSON de entrada não traz um campo explícito de viagem nem vínculo com autorização/solicitação de viagem em sistema externo de RH/viagens, além de não delimitar se o bônus de +50% deveria restringir-se apenas aos dias da viagem.
  - **Decisão provisória:** Inferir `em_viagem = true` a partir da existência de ao menos uma despesa de `hospedagem` elegível após `RF-02`, `RF-03` e `RF-04`, aplicando +50% para todo o período de competência.
  - **Cenário ideal / evolução futura:** Caso o contrato de entrada passe a incluir um campo explícito (ex.: `em_viagem` ou datas da viagem vindas de um sistema de gestão de viagens), a inferência por hospedagem deve ser substituída pela leitura direta desse dado oficial.
- **Ambiguidade #6 (`RF-07` — Quantidade de diárias de hospedagem):**
  - **O que não está definido pela fonte de entrada:** O JSON de entrada não possui campo numérico estruturado (`diarias` ou `check_in`/`check_out`) nem vínculo com o período oficial de deslocamento em um sistema externo de viagens/RH.
  - **Decisão provisória:** Extrair a quantidade de diárias via texto livre da `descricao` (`diaria(s)`/`noite(s)`), com fallback para `1` quando ausente ou `<= 0`.
  - **Cenário ideal / evolução futura:** Evoluir o contrato de entrada para incluir campo estruturado de diárias (substituindo o parsing de texto livre) e, idealmente, cruzar essa quantidade com os dias oficiais de viagem autorizados no sistema externo de viagens/RH.



