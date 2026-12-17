import json
import subprocess
from decimal import Decimal
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EXEMPLO_INPUT = ROOT_DIR / "exemplos" / "despesas-exemplo.json"

ITENS_ESPERADOS: list[tuple[str, str, Decimal, Decimal]] = [
    ("d-001", "aprovado", Decimal("72.50"), Decimal("72.50")),
    ("d-002", "parcial", Decimal("38.00"), Decimal("17.50")),
    ("d-003", "aprovado", Decimal("100.00"), Decimal("100.00")),
    ("d-004", "recusado", Decimal("100.01"), Decimal("0.00")),
    ("d-005", "recusado", Decimal("89.00"), Decimal("0.00")),
    ("d-006", "aprovado", Decimal("54.90"), Decimal("54.90")),
    ("d-007", "recusado", Decimal("54.90"), Decimal("0.00")),
    ("d-008", "recusado", Decimal("41.00"), Decimal("0.00")),
    ("d-009", "recusado", Decimal("-45.00"), Decimal("0.00")),
    ("d-010", "aprovado", Decimal("480.00"), Decimal("480.00")),
    ("d-011", "aprovado", Decimal("33.33"), Decimal("33.33")),
    ("d-012", "aprovado", Decimal("47.20"), Decimal("47.20")),
    ("d-013", "recusado", Decimal("690.00"), Decimal("0.00")),
    ("d-014", "aprovado", Decimal("61.00"), Decimal("61.00")),
]


def test_e2e_cli_despesas_exemplo(tmp_path: Path) -> None:
    output_path = tmp_path / "resultado.json"

    proc = subprocess.run(
        [
            "reembolso",
            "calcular",
            "--input",
            str(EXEMPLO_INPUT),
            "--output",
            str(output_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0, f"CLI falhou com stderr: {proc.stderr}"
    assert output_path.exists()

    entrada = json.loads(
        EXEMPLO_INPUT.read_text(encoding="utf-8"),
        parse_float=Decimal,
        parse_int=Decimal,
    )
    saida = json.loads(
        output_path.read_text(encoding="utf-8"),
        parse_float=Decimal,
        parse_int=Decimal,
    )

    assert saida["colaborador"] == entrada["colaborador"]
    assert saida["periodo"] == entrada["periodo"]
    assert saida["em_viagem"] is True

    assert isinstance(saida["total_solicitado"], Decimal)
    assert isinstance(saida["total_reembolsavel"], Decimal)
    assert isinstance(saida["total_recusado"], Decimal)

    assert saida["total_solicitado"] == Decimal("1861.84")
    assert saida["total_reembolsavel"] == Decimal("866.43")
    assert saida["total_recusado"] == Decimal("995.41")
    assert saida["total_reembolsavel"] + saida["total_recusado"] == saida["total_solicitado"]

    itens = saida["itens"]
    assert len(itens) == 14
    assert [item["id"] for item in itens] == [esperado[0] for esperado in ITENS_ESPERADOS]

    for item, (item_id, status, valor_original, valor_reembolsado) in zip(
        itens, ITENS_ESPERADOS, strict=True
    ):
        assert item["id"] == item_id
        assert item["status"] == status
        assert isinstance(item["valor_original"], Decimal)
        assert isinstance(item["valor_reembolsado"], Decimal)
        assert item["valor_original"] == valor_original
        assert item["valor_reembolsado"] == valor_reembolsado
        assert isinstance(item["justificativa"], str)
        assert item["justificativa"].strip() != ""

    por_id = {item["id"]: item["justificativa"].lower() for item in itens}
    assert "categoria" in por_id["d-005"]
    assert "periodo" in por_id["d-008"]
    assert "estorno" in por_id["d-009"] or "valor" in por_id["d-009"]
    assert "duplicad" in por_id["d-007"]
    assert "nota fiscal" in por_id["d-004"]
    assert "nota fiscal" in por_id["d-013"]
