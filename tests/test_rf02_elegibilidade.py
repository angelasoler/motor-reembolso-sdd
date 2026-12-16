from datetime import date
from decimal import Decimal

import pytest

from reembolso.engine import (
    CATEGORIAS_PERMITIDAS,
    avaliar_elegibilidade_basica,
    validar_elegibilidade_basica,
)
from reembolso.models import Colaborador, DespesaEntrada, EntradaNormalizada, Periodo


def _periodo_julho() -> Periodo:
    return Periodo(competencia="2026-07", inicio=date(2026, 7, 1), fim=date(2026, 7, 31))


def _despesa(
    *,
    id: str = "d-1",
    data: date = date(2026, 7, 10),
    categoria: str = "alimentacao",
    valor: Decimal = Decimal("50.00"),
) -> DespesaEntrada:
    return DespesaEntrada(
        id=id,
        data=data,
        categoria=categoria,
        descricao="Despesa teste",
        fornecedor="Fornecedor X",
        valor=valor,
        tem_nota_fiscal=True,
    )


@pytest.mark.parametrize("valor", [Decimal("-45.00"), Decimal("-0.01"), Decimal("0.00")])
def test_rf02_recusa_valor_nao_positivo(valor: Decimal) -> None:
    res = validar_elegibilidade_basica(_despesa(valor=valor), _periodo_julho())

    assert res is not None
    assert res.status == "recusado"
    assert res.valor_original == valor
    assert res.valor_reembolsado == Decimal("0.00")
    assert res.justificativa


def test_rf02_aceita_valor_minimo_positivo() -> None:
    res = validar_elegibilidade_basica(_despesa(valor=Decimal("0.01")), _periodo_julho())
    assert res is None


@pytest.mark.parametrize("data_valida", [date(2026, 7, 1), date(2026, 7, 15), date(2026, 7, 31)])
def test_rf02_aceita_datas_dentro_do_periodo_inclusivo(data_valida: date) -> None:
    res = validar_elegibilidade_basica(_despesa(data=data_valida), _periodo_julho())
    assert res is None


@pytest.mark.parametrize("data_fora", [date(2026, 6, 30), date(2026, 4, 15), date(2026, 8, 1)])
def test_rf02_recusa_datas_fora_do_periodo(data_fora: date) -> None:
    res = validar_elegibilidade_basica(_despesa(data=data_fora), _periodo_julho())

    assert res is not None
    assert res.status == "recusado"
    assert res.valor_reembolsado == Decimal("0.00")
    assert "periodo" in res.justificativa.lower()


@pytest.mark.parametrize("categoria", sorted(CATEGORIAS_PERMITIDAS))
def test_rf02_aceita_categorias_permitidas(categoria: str) -> None:
    res = validar_elegibilidade_basica(_despesa(categoria=categoria), _periodo_julho())
    assert res is None


@pytest.mark.parametrize("categoria_invalida", ["coworking", "lazer", ""])
def test_rf02_recusa_categoria_fora_da_politica(categoria_invalida: str) -> None:
    res = validar_elegibilidade_basica(_despesa(categoria=categoria_invalida), _periodo_julho())

    assert res is not None
    assert res.status == "recusado"
    assert res.valor_reembolsado == Decimal("0.00")
    assert "categoria" in res.justificativa.lower()


def test_rf02_precedencia_valor_antes_de_periodo_e_categoria() -> None:
    despesa = _despesa(
        valor=Decimal("0.00"),
        data=date(2026, 6, 1),
        categoria="coworking",
    )
    res = validar_elegibilidade_basica(despesa, _periodo_julho())

    assert res is not None
    assert res.status == "recusado"
    assert "valor" in res.justificativa.lower()


def test_rf02_avaliar_elegibilidade_basica_preserva_indices() -> None:
    entrada = EntradaNormalizada(
        colaborador=Colaborador(id="c-1", nome="Ana", centro_custo="CC-1"),
        periodo=_periodo_julho(),
        despesas=[
            _despesa(id="d-0", categoria="coworking"),
            _despesa(id="d-1", categoria="alimentacao"),
            _despesa(id="d-2", valor=Decimal("-10.00")),
            _despesa(id="d-3", data=date(2026, 7, 31), categoria="hospedagem"),
        ],
    )

    elegiveis, recusados = avaliar_elegibilidade_basica(entrada)

    assert [idx for idx, _ in elegiveis] == [1, 3]
    assert [d.id for _, d in elegiveis] == ["d-1", "d-3"]
    assert set(recusados.keys()) == {0, 2}
    assert recusados[0].id == "d-0"
    assert recusados[2].id == "d-2"
