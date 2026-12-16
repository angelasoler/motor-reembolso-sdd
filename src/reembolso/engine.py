"""Motor de regras de cálculo de reembolso (RF-02 a RF-07)."""

from datetime import date
from decimal import Decimal

from reembolso.models import (
    DespesaEntrada,
    EntradaNormalizada,
    ItemResultado,
    Periodo,
)

ZERO = Decimal("0.00")
LIMITE_SEM_NF = Decimal("100.00")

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
