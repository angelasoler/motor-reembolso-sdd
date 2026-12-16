# Sessão 09 — Registro de "O que fica em aberto" para Ambiguidade #5

- **Data:** 2026-12-15
- **Harness:** Antigravity (AGY)
- **Origem:** dump verbatim da sessão (sandbox remoto sem transcript_full.jsonl)

---

## Usuário

no spec tinha a seccao 'o que ficou em aberto' onde esqueci de colocar sobre a ambiguedad 5. já que está foi alvo de uma decisao provisoria pois esta sendo inferido que se tem hospedagem a pessoa esta de viagem, porem em um mundo ideal teria alguma otra fonte de dados onde esse fato poderia ser verificado.

## Assistente

<details>
<summary>🔧 `run_command` — Check template spec.md sections</summary>

**Entrada:**
```json
{
  "CommandLine": "git show 7196a72:template/specs/001-motor-reembolso/spec.md | tail -n 50"
}
```

**Saída:**
```text
## 10. O que fica em aberto

<Perguntas que você não conseguiu responder e a decisão provisória que tomou.
Honestidade aqui vale ponto — spec que finge não ter buraco é spec que esconde buraco.>
```

</details>

<details>
<summary>🔧 `replace_file_content` — Add O que fica em aberto section to spec.md</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/angelasoler/motor-reembolso-sdd/specs/001-motor-reembolso/spec.md",
  "ReplacementContent": "## 6. O que fica em aberto\n- **Ambiguidade #5 (`RF-05` — Identificação de viagem):**\n  - **O que não está definido pela fonte de entrada:** O JSON de entrada não traz um campo explícito de viagem nem vínculo com autorização/solicitação de viagem em sistema externo de RH/viagens, além de não delimitar se o bônus de +50% deveria restringir-se apenas aos dias da viagem.\n  - **Decisão provisória:** Inferir `em_viagem = true` a partir da existência de ao menos uma despesa de `hospedagem` elegível após `RF-02`, `RF-03` e `RF-04`, aplicando +50% para todo o período de competência.\n  - **Cenário ideal / evolução futura:** Caso o contrato de entrada passe a incluir um campo explícito (ex.: `em_viagem` ou datas da viagem vindas de um sistema de gestão de viagens), a inferência por hospedagem deve ser substituída pela leitura direta desse dado oficial."
}
```

**Saída:**
```text
Updated specs/001-motor-reembolso/spec.md
```

</details>

<details>
<summary>🔧 `replace_file_content` — Add D-002 entry to DECISIONS.md</summary>

**Entrada:**
```json
{
  "TargetFile": "/home/antigravity/angelasoler/motor-reembolso-sdd/specs/001-motor-reembolso/DECISIONS.md"
}
```

**Saída:**
```text
Updated specs/001-motor-reembolso/DECISIONS.md
```

</details>
