from datetime import date
from decimal import Decimal

from reembolso.engine import filtrar_duplicatas, filtrar_nota_fiscal
from reembolso.models import DespesaEntrada


def _despesa(
    *,
    id: str = "d-1",
    data: date = date(2026, 7, 10),
    categoria: str = "alimentacao",
    fornecedor: str = "Bistro Central",
    valor: Decimal = Decimal("54.90"),
    tem_nota_fiscal: bool = True,
) -> DespesaEntrada:
    return DespesaEntrada(
        id=id,
        data=data,
        categoria=categoria,
        descricao="Despesa teste",
        fornecedor=fornecedor,
        valor=valor,
        tem_nota_fiscal=tem_nota_fiscal,
    )


def test_rf03_recusa_duplicata_exata_mantendo_primeira() -> None:
    elegiveis = [
        (0, _despesa(id="d-006")),
        (1, _despesa(id="d-007")),
    ]

    restantes, recusados = filtrar_duplicatas(elegiveis)

    assert [idx for idx, _ in restantes] == [0]
    assert set(recusados.keys()) == {1}
    assert recusados[1].id == "d-007"
    assert recusados[1].status == "recusado"
    assert recusados[1].valor_original == Decimal("54.90")
    assert recusados[1].valor_reembolsado == Decimal("0.00")
    assert "duplic" in recusados[1].justificativa.lower()


def test_rf03_normaliza_fornecedor_para_detectar_duplicidade() -> None:
    elegiveis = [
        (0, _despesa(id="d-1", fornecedor="  Bistro Central  ")),
        (1, _despesa(id="d-2", fornecedor="bistro central")),
        (2, _despesa(id="d-3", fornecedor="BISTRO CENTRAL")),
    ]

    restantes, recusados = filtrar_duplicatas(elegiveis)

    assert [idx for idx, _ in restantes] == [0]
    assert set(recusados.keys()) == {1, 2}


def test_rf03_nao_marca_duplicata_quando_muda_data_categoria_fornecedor_ou_valor() -> None:
    elegiveis = [
        (0, _despesa(id="d-1")),
        (1, _despesa(id="d-2", data=date(2026, 7, 11))),
        (2, _despesa(id="d-3", categoria="transporte_urbano")),
        (3, _despesa(id="d-4", fornecedor="Outro Lugar")),
        (4, _despesa(id="d-5", valor=Decimal("54.91"))),
    ]

    restantes, recusados = filtrar_duplicatas(elegiveis)

    assert [idx for idx, _ in restantes] == [0, 1, 2, 3, 4]
    assert recusados == {}


def test_rf04_aceita_valor_igual_a_100_sem_nota_fiscal() -> None:
    elegiveis = [(0, _despesa(id="d-003", valor=Decimal("100.00"), tem_nota_fiscal=False))]

    restantes, recusados = filtrar_nota_fiscal(elegiveis)

    assert [idx for idx, _ in restantes] == [0]
    assert recusados == {}


def test_rf04_recusa_valor_acima_de_100_sem_nota_fiscal() -> None:
    elegiveis = [(0, _despesa(id="d-004", valor=Decimal("100.01"), tem_nota_fiscal=False))]

    restantes, recusados = filtrar_nota_fiscal(elegiveis)

    assert restantes == []
    assert set(recusados.keys()) == {0}
    assert recusados[0].id == "d-004"
    assert recusados[0].status == "recusado"
    assert recusados[0].valor_original == Decimal("100.01")
    assert recusados[0].valor_reembolsado == Decimal("0.00")
    assert "nota fiscal" in recusados[0].justificativa.lower()


def test_rf04_aceita_valor_acima_de_100_com_nota_fiscal() -> None:
    elegiveis = [(0, _despesa(id="d-010", valor=Decimal("480.00"), tem_nota_fiscal=True))]

    restantes, recusados = filtrar_nota_fiscal(elegiveis)

    assert [idx for idx, _ in restantes] == [0]
    assert recusados == {}
