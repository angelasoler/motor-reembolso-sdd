from datetime import date
from decimal import Decimal

import pytest

from reembolso.engine import aplicar_tetos, extrair_diarias
from reembolso.models import DespesaEntrada


def _hospedagem(
    *,
    id: str = "d-hosp",
    descricao: str = "Hotel",
    valor: Decimal = Decimal("480.00"),
) -> DespesaEntrada:
    return DespesaEntrada(
        id=id,
        data=date(2026, 7, 14),
        categoria="hospedagem",
        descricao=descricao,
        fornecedor="Hotel Copa Sul",
        valor=valor,
        tem_nota_fiscal=True,
    )


@pytest.mark.parametrize(
    ("descricao", "esperado"),
    [
        ("Hotel Rio - 2 diarias", 2),
        ("3 DIÁRIAS em Sao Paulo", 3),
        ("Airbnb 3 noites", 3),
        ("1 Noite", 1),
        ("Estadia 4 Diarias", 4),
        ("Hospedagem centro", 1),
        ("0 diarias", 1),
        ("-2 noites", 1),
    ],
)
def test_rf07_extrair_diarias(descricao: str, esperado: int) -> None:
    assert extrair_diarias(descricao) == esperado


def test_rf07_hospedagem_2_diarias_aprovada_integralmente_sem_viagem() -> None:
    elegiveis = [(0, _hospedagem(descricao="Hotel Rio - 2 diarias", valor=Decimal("480.00")))]

    resultados = aplicar_tetos(elegiveis, em_viagem=False)

    assert resultados[0].status == "aprovado"
    assert resultados[0].valor_reembolsado == Decimal("480.00")


def test_rf07_hospedagem_fallback_1_diaria_parcial_sem_viagem() -> None:
    elegiveis = [(0, _hospedagem(descricao="Hospedagem sem indicacao", valor=Decimal("400.00")))]

    resultados = aplicar_tetos(elegiveis, em_viagem=False)

    assert resultados[0].status == "parcial"
    assert resultados[0].valor_reembolsado == Decimal("250.00")


def test_rf07_hospedagem_com_viagem_usa_teto_375_por_diaria() -> None:
    elegiveis = [
        (0, _hospedagem(id="d-1", descricao="Hospedagem centro", valor=Decimal("400.00"))),
        (1, _hospedagem(id="d-2", descricao="Hotel - 2 noites", valor=Decimal("800.00"))),
        (2, _hospedagem(id="d-3", descricao="Hotel - 2 diárias", valor=Decimal("750.00"))),
    ]

    resultados = aplicar_tetos(elegiveis, em_viagem=True)

    assert resultados[0].status == "parcial"
    assert resultados[0].valor_reembolsado == Decimal("375.00")
    assert resultados[1].status == "parcial"
    assert resultados[1].valor_reembolsado == Decimal("750.00")
    assert resultados[2].status == "aprovado"
    assert resultados[2].valor_reembolsado == Decimal("750.00")
