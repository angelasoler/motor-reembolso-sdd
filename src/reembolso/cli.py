"""Interface de linha de comando (CLI) do motor de reembolso."""

import argparse
import sys
from pathlib import Path

from reembolso.engine import processar_despesas
from reembolso.parser import EntradaInvalidaError, carregar_entrada
from reembolso.serializer import montar_resultado, serializar_json


def _construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reembolso",
        description="Motor de cálculo de reembolso de despesas corporativas.",
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    calc = subparsers.add_parser(
        "calcular",
        help="Calcula o reembolso a partir de um arquivo JSON de despesas.",
    )
    calc.add_argument(
        "--input",
        dest="input_path",
        required=True,
        help="Caminho do arquivo JSON de entrada.",
    )
    calc.add_argument(
        "--output",
        dest="output_path",
        required=True,
        help="Caminho do arquivo JSON de saída.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada da CLI `reembolso`."""
    parser = _construir_parser()
    args = parser.parse_args(argv)

    if args.comando == "calcular":
        try:
            entrada = carregar_entrada(Path(args.input_path))
            em_viagem, itens = processar_despesas(entrada)
            resultado = montar_resultado(entrada, em_viagem, itens)
            conteudo = serializar_json(resultado)
            Path(args.output_path).write_text(conteudo, encoding="utf-8")
        except (EntradaInvalidaError, OSError) as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
        return 0

    parser.print_help(sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
