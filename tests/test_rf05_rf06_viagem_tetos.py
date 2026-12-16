from datetime import date
from decimal import Decimal

from reembolso.engine import aplicar_tetos, identificar_viagem, processar_despesas
from reembolso.models import Colaborador, DespesaEntrada, EntradaNormalizada, Periodo


def _despesa(
    *,
    id: str = "d-1",
    data: date = date(2026, 7, 3),
    categoria: str = "alimentacao",
    descricao: str = "Refeicao",
    fornecedor: str = "Restaurante X",
    valor: Decimal = Decimal("50.00"),
    tem_nota_fiscal: bool = True,
) -> DespesaEntrada:
    return DespesaEntrada(
        id=id,
        data=data,
        categoria=categoria,
        descricao=descricao,
        fornecedor=fornecedor,
        valor=valor,
        tem_nota_fiscal=tem_nota_fiscal,
    )


def test_rf05_identifica_viagem_quando_ha_hospedagem_elegivel() -> None:
    elegiveis = [
        (0, _despesa(id="d-1", categoria="alimentacao")),
        (1, _despesa(id="d-2", categoria="hospedagem", valor=Decimal("200.00"))),
    ]
    assert identificar_viagem(elegiveis) is True


def test_rf05_nao_identifica_viagem_sem_hospedagem_elegivel() -> None:
    elegiveis = [
        (0, _despesa(id="d-1", categoria="alimentacao")),
        (1, _despesa(id="d-2", categoria="transporte_urbano")),
    ]
    assert identificar_viagem(elegiveis) is False


def test_rf05_hospedagem_recusada_por_nf_nao_ativa_viagem() -> None:
    entrada = EntradaNormalizada(
        colaborador=Colaborador(id="c-1", nome="Ana", centro_custo="CC-1"),
        periodo=Periodo(competencia="2026-07", inicio=date(2026, 7, 1), fim=date(2026, 7, 31)),
        despesas=[
            _despesa(
                id="d-hosp",
                data=date(2026, 7, 22),
                categoria="hospedagem",
                descricao="Airbnb 3 noites",
                valor=Decimal("690.00"),
                tem_nota_fiscal=False,
            ),
            _despesa(
                id="d-alim",
                data=date(2026, 7, 3),
                categoria="alimentacao",
                valor=Decimal("72.50"),
                tem_nota_fiscal=True,
            ),
        ],
    )

    em_viagem, itens = processar_despesas(entrada)

    assert em_viagem is False
    assert itens[0].status == "recusado"
    assert itens[1].status == "parcial"
    assert itens[1].valor_reembolsado == Decimal("60.00")


def test_rf06_fifo_alimentacao_sem_viagem_parcial_e_recusado() -> None:
    elegiveis = [
        (0, _despesa(id="d-001", data=date(2026, 7, 3), valor=Decimal("72.50"))),
        (1, _despesa(id="d-002", data=date(2026, 7, 3), valor=Decimal("38.00"))),
    ]

    resultados = aplicar_tetos(elegiveis, em_viagem=False)

    assert resultados[0].status == "parcial"
    assert resultados[0].valor_reembolsado == Decimal("60.00")
    assert resultados[1].status == "recusado"
    assert resultados[1].valor_reembolsado == Decimal("0.00")


def test_rf06_fifo_alimentacao_com_viagem_aplica_bonus_50_porcento() -> None:
    elegiveis = [
        (0, _despesa(id="d-001", data=date(2026, 7, 3), valor=Decimal("72.50"))),
        (1, _despesa(id="d-002", data=date(2026, 7, 3), valor=Decimal("38.00"))),
    ]

    resultados = aplicar_tetos(elegiveis, em_viagem=True)

    assert resultados[0].status == "aprovado"
    assert resultados[0].valor_reembolsado == Decimal("72.50")
    assert resultados[1].status == "parcial"
    assert resultados[1].valor_reembolsado == Decimal("17.50")


def test_rf06_transporte_urbano_sem_e_com_viagem_e_dias_independentes() -> None:
    elegiveis_sem_viagem = [
        (
            0,
            _despesa(
                id="d-1",
                data=date(2026, 7, 6),
                categoria="transporte_urbano",
                valor=Decimal("100.00"),
            ),
        ),
        (
            1,
            _despesa(
                id="d-2",
                data=date(2026, 7, 7),
                categoria="transporte_urbano",
                valor=Decimal("50.00"),
            ),
        ),
    ]

    res_sem = aplicar_tetos(elegiveis_sem_viagem, em_viagem=False)
    assert res_sem[0].status == "parcial"
    assert res_sem[0].valor_reembolsado == Decimal("80.00")
    assert res_sem[1].status == "aprovado"
    assert res_sem[1].valor_reembolsado == Decimal("50.00")

    res_com = aplicar_tetos(elegiveis_sem_viagem, em_viagem=True)
    assert res_com[0].status == "aprovado"
    assert res_com[0].valor_reembolsado == Decimal("100.00")
    assert res_com[1].status == "aprovado"
    assert res_com[1].valor_reembolsado == Decimal("50.00")


def test_rf05_viagem_aplica_bonus_para_todo_o_periodo_inclusive_datas_anteriores() -> None:
    entrada = EntradaNormalizada(
        colaborador=Colaborador(id="c-1", nome="Marina", centro_custo="CC-1"),
        periodo=Periodo(competencia="2026-07", inicio=date(2026, 7, 1), fim=date(2026, 7, 31)),
        despesas=[
            _despesa(
                id="d-antes",
                data=date(2026, 7, 2),
                categoria="alimentacao",
                valor=Decimal("85.00"),
            ),
            _despesa(
                id="d-hosp",
                data=date(2026, 7, 14),
                categoria="hospedagem",
                descricao="Hotel - 1 diaria",
                valor=Decimal("250.00"),
            ),
            _despesa(
                id="d-depois",
                data=date(2026, 7, 31),
                categoria="alimentacao",
                valor=Decimal("61.00"),
            ),
        ],
    )

    em_viagem, itens = processar_despesas(entrada)

    assert em_viagem is True
    assert [item.status for item in itens] == ["aprovado", "aprovado", "aprovado"]
    assert [item.valor_reembolsado for item in itens] == [
        Decimal("85.00"),
        Decimal("250.00"),
        Decimal("61.00"),
    ]
