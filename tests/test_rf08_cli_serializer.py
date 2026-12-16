import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from reembolso.cli import main
from reembolso.models import (
    Colaborador,
    DespesaEntrada,
    EntradaNormalizada,
    ItemResultado,
    Periodo,
)
from reembolso.serializer import montar_resultado, serializar_json, serializar_resultado


def _entrada_base(despesas: list[DespesaEntrada] | None = None) -> EntradaNormalizada:
    return EntradaNormalizada(
        colaborador=Colaborador(
            id="c-0417",
            nome="Marina Volpi",
            centro_custo="CC-ENG-PLATAFORMA",
        ),
        periodo=Periodo(
            competencia="2026-07",
            inicio=date(2026, 7, 1),
            fim=date(2026, 7, 31),
        ),
        despesas=despesas or [],
    )


def test_rf08_exclui_estornos_dos_totalizadores_mas_mantem_nos_itens() -> None:
    itens = [
        ItemResultado(
            id="d-001",
            status="aprovado",
            valor_original=Decimal("72.50"),
            valor_reembolsado=Decimal("72.50"),
            justificativa="Aprovado.",
        ),
        ItemResultado(
            id="d-002",
            status="parcial",
            valor_original=Decimal("38.00"),
            valor_reembolsado=Decimal("17.50"),
            justificativa="Parcial.",
        ),
        ItemResultado(
            id="d-009",
            status="recusado",
            valor_original=Decimal("-45.00"),
            valor_reembolsado=Decimal("0.00"),
            justificativa="Estorno.",
        ),
        ItemResultado(
            id="d-010",
            status="recusado",
            valor_original=Decimal("0.00"),
            valor_reembolsado=Decimal("0.00"),
            justificativa="Valor zero.",
        ),
    ]

    resultado = montar_resultado(_entrada_base(), em_viagem=True, itens=itens)

    assert resultado.total_solicitado == Decimal("110.50")
    assert resultado.total_reembolsavel == Decimal("90.00")
    assert resultado.total_recusado == Decimal("20.50")
    assert resultado.total_reembolsavel + resultado.total_recusado == resultado.total_solicitado
    assert [i.id for i in resultado.itens] == ["d-001", "d-002", "d-009", "d-010"]


def test_rf08_lista_vazia_gera_totais_zero_e_em_viagem_falso() -> None:
    resultado = montar_resultado(_entrada_base([]), em_viagem=False, itens=[])
    payload = serializar_resultado(resultado)

    assert payload["em_viagem"] is False
    assert payload["total_solicitado"] == 0.0
    assert payload["total_reembolsavel"] == 0.0
    assert payload["total_recusado"] == 0.0
    assert payload["itens"] == []


def test_rf08_serializacao_json_emite_numeros_e_datas_iso() -> None:
    itens = [
        ItemResultado(
            id="d-001",
            status="aprovado",
            valor_original=Decimal("72.50"),
            valor_reembolsado=Decimal("72.50"),
            justificativa="Despesa dentro do limite diario de alimentacao.",
        )
    ]
    resultado = montar_resultado(_entrada_base(), em_viagem=False, itens=itens)

    texto = serializar_json(resultado)
    dados = json.loads(texto)

    assert dados["colaborador"] == {
        "id": "c-0417",
        "nome": "Marina Volpi",
        "centro_custo": "CC-ENG-PLATAFORMA",
    }
    assert dados["periodo"] == {
        "competencia": "2026-07",
        "inicio": "2026-07-01",
        "fim": "2026-07-31",
    }
    assert isinstance(dados["total_solicitado"], (int, float))
    assert dados["total_solicitado"] == 72.5
    assert dados["total_reembolsavel"] == 72.5
    assert dados["total_recusado"] == 0.0
    assert dados["itens"][0]["valor_original"] == 72.5
    assert dados["itens"][0]["valor_reembolsado"] == 72.5


def test_cli_calcular_gera_arquivo_json_valido(tmp_path: Path) -> None:
    entrada_path = tmp_path / "entrada.json"
    saida_path = tmp_path / "saida.json"
    entrada_path.write_text(
        json.dumps(
            {
                "colaborador": {
                    "id": "c-1",
                    "nome": "Ana",
                    "centro_custo": "CC-1",
                },
                "periodo": {
                    "competencia": "2026-07",
                    "inicio": "2026-07-01",
                    "fim": "2026-07-31",
                },
                "despesas": [
                    {
                        "id": "d-1",
                        "data": "2026-07-05",
                        "categoria": "alimentacao",
                        "descricao": "Almoco",
                        "fornecedor": "Restaurante A",
                        "valor": 50.0,
                        "tem_nota_fiscal": True,
                    },
                    {
                        "id": "d-2",
                        "data": "2026-07-06",
                        "categoria": "transporte_urbano",
                        "descricao": "Estorno",
                        "fornecedor": "TaxiApp",
                        "valor": -20.0,
                        "tem_nota_fiscal": False,
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    codigo = main(["calcular", "--input", str(entrada_path), "--output", str(saida_path)])

    assert codigo == 0
    assert saida_path.exists()
    dados = json.loads(saida_path.read_text(encoding="utf-8"))
    assert dados["em_viagem"] is False
    assert dados["total_solicitado"] == 50.0
    assert dados["total_reembolsavel"] == 50.0
    assert dados["total_recusado"] == 0.0
    assert [item["id"] for item in dados["itens"]] == ["d-1", "d-2"]
    assert dados["itens"][0]["status"] == "aprovado"
    assert dados["itens"][1]["status"] == "recusado"


def test_cli_arquivo_inexistente_retorna_erro_sem_gerar_saida(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    entrada_path = tmp_path / "nao-existe.json"
    saida_path = tmp_path / "saida.json"

    codigo = main(["calcular", "--input", str(entrada_path), "--output", str(saida_path)])

    assert codigo != 0
    assert not saida_path.exists()
    stderr = capsys.readouterr().err
    assert stderr.strip() != ""


def test_cli_json_malformado_retorna_erro_sem_gerar_saida(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    entrada_path = tmp_path / "quebrado.json"
    saida_path = tmp_path / "saida.json"
    entrada_path.write_text("{json invalido", encoding="utf-8")

    codigo = main(["calcular", "--input", str(entrada_path), "--output", str(saida_path)])

    assert codigo != 0
    assert not saida_path.exists()
    stderr = capsys.readouterr().err
    assert stderr.strip() != ""
