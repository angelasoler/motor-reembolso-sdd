"""Motor de regras de cálculo de reembolso (RF-02 a RF-07)."""

import re
import unicodedata
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from reembolso.models import (
    DespesaEntrada,
    EntradaNormalizada,
    ItemResultado,
    Periodo,
)

ZERO = Decimal("0.00")
CENTAVOS = Decimal("0.01")
LIMITE_SEM_NF = Decimal("100.00")
FATOR_VIAGEM = Decimal("1.5")

TETO_DIARIO_BASE: dict[str, Decimal] = {
    "alimentacao": Decimal("60.00"),
    "transporte_urbano": Decimal("80.00"),
}
TETO_HOSPEDAGEM_DIARIA_BASE = Decimal("250.00")

_RE_DIARIAS = re.compile(r"(-?\d+)\s*(?:diarias?|noites?)\b", re.IGNORECASE)

CATEGORIAS_PERMITIDAS: frozenset[str] = frozenset(
    {
        "alimentacao",
        "transporte_urbano",
        "hospedagem",
    }
)


def validar_elegibilidade_basica(
    despesa: DespesaEntrada,
    periodo: Periodo,
) -> ItemResultado | None:
    """Aplica RF-02: retorna ItemResultado recusado ou None se a despesa for elegível."""
    if despesa.valor <= ZERO:
        return ItemResultado(
            id=despesa.id,
            status="recusado",
            valor_original=despesa.valor,
            valor_reembolsado=ZERO,
            justificativa="Despesa com valor nao positivo (estorno ou valor zero).",
        )

    if despesa.data < periodo.inicio or despesa.data > periodo.fim:
        return ItemResultado(
            id=despesa.id,
            status="recusado",
            valor_original=despesa.valor,
            valor_reembolsado=ZERO,
            justificativa="Despesa fora do periodo de competencia.",
        )

    if despesa.categoria not in CATEGORIAS_PERMITIDAS:
        return ItemResultado(
            id=despesa.id,
            status="recusado",
            valor_original=despesa.valor,
            valor_reembolsado=ZERO,
            justificativa=f"Categoria '{despesa.categoria}' fora da politica de reembolso.",
        )

    return None


def avaliar_elegibilidade_basica(
    entrada: EntradaNormalizada,
) -> tuple[list[tuple[int, DespesaEntrada]], dict[int, ItemResultado]]:
    """Separa despesas elegíveis (com índice original) dos itens recusados em RF-02."""
    elegiveis: list[tuple[int, DespesaEntrada]] = []
    recusados: dict[int, ItemResultado] = {}

    for idx, despesa in enumerate(entrada.despesas):
        recusa = validar_elegibilidade_basica(despesa, entrada.periodo)
        if recusa is not None:
            recusados[idx] = recusa
        else:
            elegiveis.append((idx, despesa))

    return elegiveis, recusados


def filtrar_duplicatas(
    elegiveis: list[tuple[int, DespesaEntrada]],
) -> tuple[list[tuple[int, DespesaEntrada]], dict[int, ItemResultado]]:
    """Aplica RF-03: mantém a 1ª ocorrência por (data, categoria, fornecedor normalizado, valor)."""
    vistos: set[tuple[date, str, str, Decimal]] = set()
    restantes: list[tuple[int, DespesaEntrada]] = []
    recusados: dict[int, ItemResultado] = {}

    for idx, despesa in elegiveis:
        chave = (
            despesa.data,
            despesa.categoria,
            despesa.fornecedor.strip().lower(),
            despesa.valor,
        )
        if chave in vistos:
            recusados[idx] = ItemResultado(
                id=despesa.id,
                status="recusado",
                valor_original=despesa.valor,
                valor_reembolsado=ZERO,
                justificativa="Despesa duplicada (mesma data, categoria, fornecedor e valor).",
            )
        else:
            vistos.add(chave)
            restantes.append((idx, despesa))

    return restantes, recusados


def filtrar_nota_fiscal(
    elegiveis: list[tuple[int, DespesaEntrada]],
) -> tuple[list[tuple[int, DespesaEntrada]], dict[int, ItemResultado]]:
    """Aplica RF-04: recusa despesas com valor > 100.00 sem nota fiscal."""
    restantes: list[tuple[int, DespesaEntrada]] = []
    recusados: dict[int, ItemResultado] = {}

    for idx, despesa in elegiveis:
        if despesa.valor > LIMITE_SEM_NF and not despesa.tem_nota_fiscal:
            recusados[idx] = ItemResultado(
                id=despesa.id,
                status="recusado",
                valor_original=despesa.valor,
                valor_reembolsado=ZERO,
                justificativa="Nota fiscal obrigatoria para despesas acima de R$ 100,00.",
            )
        else:
            restantes.append((idx, despesa))

    return restantes, recusados


def identificar_viagem(elegiveis: list[tuple[int, DespesaEntrada]]) -> bool:
    """Aplica RF-05: retorna True se houver ao menos uma hospedagem elegível."""
    return any(despesa.categoria == "hospedagem" for _, despesa in elegiveis)


def extrair_diarias(descricao: str) -> int:
    """Aplica RF-07: extrai quantidade inteira positiva de diárias/noites; fallback para 1."""
    sem_acentos = "".join(
        ch for ch in unicodedata.normalize("NFD", descricao) if unicodedata.category(ch) != "Mn"
    )
    match = _RE_DIARIAS.search(sem_acentos)
    if match is None:
        return 1
    quantidade = int(match.group(1))
    return quantidade if quantidade > 0 else 1


def _aplicar_fator_viagem(valor: Decimal, em_viagem: bool) -> Decimal:
    if not em_viagem:
        return valor
    return (valor * FATOR_VIAGEM).quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def aplicar_tetos(
    elegiveis: list[tuple[int, DespesaEntrada]],
    em_viagem: bool,
) -> dict[int, ItemResultado]:
    """Aplica RF-06 (tetos diários FIFO) e RF-07 (teto por diária de hospedagem)."""
    resultados: dict[int, ItemResultado] = {}
    saldos_diarios: dict[tuple[date, str], Decimal] = {}

    teto_hospedagem = _aplicar_fator_viagem(TETO_HOSPEDAGEM_DIARIA_BASE, em_viagem)

    for idx, despesa in elegiveis:
        if despesa.categoria == "hospedagem":
            diarias = extrair_diarias(despesa.descricao)
            teto_item = (teto_hospedagem * diarias).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
            if despesa.valor <= teto_item:
                resultados[idx] = ItemResultado(
                    id=despesa.id,
                    status="aprovado",
                    valor_original=despesa.valor,
                    valor_reembolsado=despesa.valor,
                    justificativa=(
                        f"Hospedagem dentro do limite ({diarias} diaria(s) x R$ {teto_hospedagem})."
                    ),
                )
            else:
                resultados[idx] = ItemResultado(
                    id=despesa.id,
                    status="parcial",
                    valor_original=despesa.valor,
                    valor_reembolsado=teto_item,
                    justificativa=(
                        f"Hospedagem limitada ao teto de {diarias} diaria(s) "
                        f"(R$ {teto_hospedagem}/diaria)."
                    ),
                )
            continue

        chave_dia = (despesa.data, despesa.categoria)
        if chave_dia not in saldos_diarios:
            teto_base = TETO_DIARIO_BASE[despesa.categoria]
            saldos_diarios[chave_dia] = _aplicar_fator_viagem(teto_base, em_viagem)

        saldo_restante = saldos_diarios[chave_dia]
        reembolsado = min(despesa.valor, saldo_restante)
        saldos_diarios[chave_dia] = (saldo_restante - reembolsado).quantize(
            CENTAVOS, rounding=ROUND_HALF_UP
        )

        if reembolsado == despesa.valor:
            status = "aprovado"
            justificativa = f"Despesa dentro do limite diario de {despesa.categoria}."
        elif reembolsado > ZERO:
            status = "parcial"
            justificativa = f"Reembolso parcial pelo limite diario de {despesa.categoria}."
        else:
            status = "recusado"
            justificativa = f"Limite diario de {despesa.categoria} esgotado por itens anteriores."

        resultados[idx] = ItemResultado(
            id=despesa.id,
            status=status,
            valor_original=despesa.valor,
            valor_reembolsado=reembolsado,
            justificativa=justificativa,
        )

    return resultados


def processar_despesas(entrada: EntradaNormalizada) -> tuple[bool, list[ItemResultado]]:
    """Executa o pipeline completo RF-02 a RF-07 preservando a ordem original dos itens."""
    elegiveis, recusados_rf02 = avaliar_elegibilidade_basica(entrada)
    elegiveis, recusados_rf03 = filtrar_duplicatas(elegiveis)
    elegiveis, recusados_rf04 = filtrar_nota_fiscal(elegiveis)

    em_viagem = identificar_viagem(elegiveis)
    resultados_tetos = aplicar_tetos(elegiveis, em_viagem)

    por_indice: dict[int, ItemResultado] = {
        **recusados_rf02,
        **recusados_rf03,
        **recusados_rf04,
        **resultados_tetos,
    }
    itens_ordenados = [por_indice[idx] for idx in range(len(entrada.despesas))]
    return em_viagem, itens_ordenados
