"""Motor de regras de cálculo de reembolso (RF-02 a RF-07)."""

from decimal import Decimal

from reembolso.models import (
    DespesaEntrada,
    EntradaNormalizada,
    ItemResultado,
    Periodo,
)

ZERO = Decimal("0.00")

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
