from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from reembolso.models import (
    Colaborador,
    DespesaEntrada,
    EntradaNormalizada,
    ItemResultado,
    Periodo,
    ResultadoReembolso,
)
from reembolso.parser import EntradaInvalidaError, carregar_entrada, parse_entrada


def _payload_valido(despesas: list[dict] | None = None) -> str:
    if despesas is None:
        despesas = [
            {
                "id": "d-001",
                "data": "2026-07-03",
                "categoria": " ALIMENTACAO ",
                "descricao": "Almoco",
                "fornecedor": "Restaurante Tavola",
                "valor": 33.333,
                "tem_nota_fiscal": True,
            }
        ]
    import json

    return json.dumps(
        {
            "colaborador": {
                "id": "c-0417",
                "nome": "Marina Volpi",
                "centro_custo": "CC-ENG-PLATAFORMA",
            },
            "periodo": {
                "competencia": "2026-07",
                "inicio": "2026-07-01",
                "fim": "2026-07-31",
            },
            "despesas": despesas,
        }
    )


def test_modelos_sao_imutaveis() -> None:
    colab = Colaborador(id="c-1", nome="Ana", centro_custo="CC-1")
    with pytest.raises(AttributeError):
        colab.nome = "Outro"  # type: ignore[misc]

    item = ItemResultado(
        id="d-1",
        status="aprovado",
        valor_original=Decimal("10.00"),
        valor_reembolsado=Decimal("10.00"),
        justificativa="OK",
    )
    resultado = ResultadoReembolso(
        colaborador=colab,
        periodo=Periodo(competencia="2026-07", inicio=date(2026, 7, 1), fim=date(2026, 7, 31)),
        em_viagem=False,
        total_solicitado=Decimal("10.00"),
        total_reembolsavel=Decimal("10.00"),
        total_recusado=Decimal("0.00"),
        itens=[item],
    )
    assert resultado.total_solicitado == Decimal("10.00")


def test_rf01_normaliza_categoria_e_arredonda_decimal_half_up() -> None:
    entrada = parse_entrada(_payload_valido())

    assert isinstance(entrada, EntradaNormalizada)
    assert entrada.colaborador.id == "c-0417"
    assert entrada.periodo.inicio == date(2026, 7, 1)
    assert entrada.periodo.fim == date(2026, 7, 31)
    assert len(entrada.despesas) == 1

    despesa = entrada.despesas[0]
    assert isinstance(despesa, DespesaEntrada)
    assert despesa.categoria == "alimentacao"
    assert isinstance(despesa.valor, Decimal)
    assert despesa.valor == Decimal("33.33")


def test_rf01_arredondamento_meio_para_cima_e_precisao_sem_float() -> None:
    conteudo = """
    {
      "colaborador": {"id": "c-1", "nome": "Joao", "centro_custo": "CC-1"},
      "periodo": {"competencia": "2026-07", "inicio": "2026-07-01", "fim": "2026-07-31"},
      "despesas": [
        {
          "id": "d-1",
          "data": "2026-07-10",
          "categoria": "  Transporte_Urbano ",
          "descricao": "Corrida",
          "fornecedor": "TaxiApp",
          "valor": 10.005,
          "tem_nota_fiscal": false
        },
        {
          "id": "d-2",
          "data": "2026-07-11",
          "categoria": "HOSPEDAGEM",
          "descricao": "Hotel",
          "fornecedor": "Hotel X",
          "valor": 100,
          "tem_nota_fiscal": true
        }
      ]
    }
    """
    entrada = parse_entrada(conteudo)
    assert entrada.despesas[0].categoria == "transporte_urbano"
    assert entrada.despesas[0].valor == Decimal("10.01")
    assert entrada.despesas[1].categoria == "hospedagem"
    assert entrada.despesas[1].valor == Decimal("100.00")


def test_lista_despesas_vazia_e_valida() -> None:
    entrada = parse_entrada(_payload_valido(despesas=[]))
    assert entrada.despesas == []


def test_erro_arquivo_ausente(tmp_path: Path) -> None:
    inexistente = tmp_path / "nao_existe.json"
    with pytest.raises(EntradaInvalidaError, match="arquivo"):
        carregar_entrada(inexistente)


@pytest.mark.parametrize(
    "conteudo",
    [
        "{json malformado",
        "[]",
        '{"colaborador": {}, "periodo": {}}',
        '{"colaborador": {"id": "1"}, "periodo": {"competencia": "2026-07", '
        '"inicio": "2026-07-01", "fim": "2026-07-31"}, "despesas": []}',
        '{"colaborador": {"id": "1", "nome": "A", "centro_custo": "C"}, '
        '"periodo": {"competencia": "2026-07", "inicio": "data-invalida", '
        '"fim": "2026-07-31"}, "despesas": []}',
        '{"colaborador": {"id": "1", "nome": "A", "centro_custo": "C"}, '
        '"periodo": {"competencia": "2026-07", "inicio": "2026-07-01", '
        '"fim": "2026-07-31"}, "despesas": "nao-e-lista"}',
        '{"colaborador": {"id": "1", "nome": "A", "centro_custo": "C"}, '
        '"periodo": {"competencia": "2026-07", "inicio": "2026-07-01", '
        '"fim": "2026-07-31"}, "despesas": [{"id": "d1", "data": "2026-07-01", '
        '"categoria": "alimentacao", "descricao": "x", "fornecedor": "y", '
        '"valor": "abc", "tem_nota_fiscal": true}]}',
        '{"colaborador": {"id": "1", "nome": "A", "centro_custo": "C"}, '
        '"periodo": {"competencia": "2026-07", "inicio": "2026-07-01", '
        '"fim": "2026-07-31"}, "despesas": [{"id": "d1", "data": "2026-07-01", '
        '"categoria": "alimentacao", "descricao": "x", "fornecedor": "y", '
        '"valor": 10.0, "tem_nota_fiscal": "sim"}]}',
    ],
)
def test_erro_entrada_invalida(conteudo: str) -> None:
    with pytest.raises(EntradaInvalidaError):
        parse_entrada(conteudo)
