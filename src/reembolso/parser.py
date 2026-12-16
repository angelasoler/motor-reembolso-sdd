"""Parser e normalizador de entrada JSON (RF-01)."""

import json
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from reembolso.models import (
    Colaborador,
    DespesaEntrada,
    EntradaNormalizada,
    Periodo,
)

DUAS_CASAS = Decimal("0.01")


class EntradaInvalidaError(ValueError):
    """Erro lançado quando o arquivo ou payload JSON de entrada é inválido."""


def arredondar_moeda(valor: Decimal) -> Decimal:
    """Arredonda Decimal para 2 casas decimais usando ROUND_HALF_UP."""
    return valor.quantize(DUAS_CASAS, rounding=ROUND_HALF_UP)


def _exigir_dict(valor: Any, contexto: str) -> dict[str, Any]:
    if not isinstance(valor, dict):
        raise EntradaInvalidaError(f"Campo '{contexto}' deve ser um objeto JSON.")
    return valor


def _exigir_str(obj: dict[str, Any], campo: str, contexto: str) -> str:
    if campo not in obj or not isinstance(obj[campo], str):
        raise EntradaInvalidaError(f"Campo obrigatório '{contexto}.{campo}' ausente ou inválido.")
    return obj[campo]


def _exigir_data(obj: dict[str, Any], campo: str, contexto: str) -> date:
    bruto = _exigir_str(obj, campo, contexto)
    try:
        return date.fromisoformat(bruto)
    except ValueError as exc:
        raise EntradaInvalidaError(
            f"Data inválida em '{contexto}.{campo}': {bruto!r} (esperado YYYY-MM-DD)."
        ) from exc


def _exigir_decimal(obj: dict[str, Any], campo: str, contexto: str) -> Decimal:
    if campo not in obj:
        raise EntradaInvalidaError(f"Campo obrigatório '{contexto}.{campo}' ausente.")
    bruto = obj[campo]
    if isinstance(bruto, bool) or not isinstance(bruto, Decimal):
        raise EntradaInvalidaError(f"Campo '{contexto}.{campo}' deve ser numérico.")
    try:
        return arredondar_moeda(bruto)
    except InvalidOperation as exc:
        raise EntradaInvalidaError(f"Valor numérico inválido em '{contexto}.{campo}'.") from exc


def _exigir_bool(obj: dict[str, Any], campo: str, contexto: str) -> bool:
    if campo not in obj or not isinstance(obj[campo], bool):
        raise EntradaInvalidaError(f"Campo obrigatório '{contexto}.{campo}' deve ser booleano.")
    return obj[campo]


def parse_entrada(conteudo: str) -> EntradaNormalizada:
    """Faz o parsing e a normalização (RF-01) de uma string JSON de entrada."""
    try:
        dados = json.loads(conteudo, parse_float=Decimal, parse_int=Decimal)
    except json.JSONDecodeError as exc:
        raise EntradaInvalidaError(f"JSON malformado: {exc.msg}") from exc

    raiz = _exigir_dict(dados, "raiz")
    for obrigatorio in ("colaborador", "periodo", "despesas"):
        if obrigatorio not in raiz:
            raise EntradaInvalidaError(f"Campo obrigatório '{obrigatorio}' ausente na entrada.")

    colab_raw = _exigir_dict(raiz["colaborador"], "colaborador")
    colaborador = Colaborador(
        id=_exigir_str(colab_raw, "id", "colaborador"),
        nome=_exigir_str(colab_raw, "nome", "colaborador"),
        centro_custo=_exigir_str(colab_raw, "centro_custo", "colaborador"),
    )

    periodo_raw = _exigir_dict(raiz["periodo"], "periodo")
    periodo = Periodo(
        competencia=_exigir_str(periodo_raw, "competencia", "periodo"),
        inicio=_exigir_data(periodo_raw, "inicio", "periodo"),
        fim=_exigir_data(periodo_raw, "fim", "periodo"),
    )

    despesas_raw = raiz["despesas"]
    if not isinstance(despesas_raw, list):
        raise EntradaInvalidaError("Campo 'despesas' deve ser uma lista.")

    despesas: list[DespesaEntrada] = []
    for idx, item_raw in enumerate(despesas_raw):
        ctx = f"despesas[{idx}]"
        item = _exigir_dict(item_raw, ctx)
        despesas.append(
            DespesaEntrada(
                id=_exigir_str(item, "id", ctx),
                data=_exigir_data(item, "data", ctx),
                categoria=_exigir_str(item, "categoria", ctx).strip().lower(),
                descricao=_exigir_str(item, "descricao", ctx),
                fornecedor=_exigir_str(item, "fornecedor", ctx),
                valor=_exigir_decimal(item, "valor", ctx),
                tem_nota_fiscal=_exigir_bool(item, "tem_nota_fiscal", ctx),
            )
        )

    return EntradaNormalizada(colaborador=colaborador, periodo=periodo, despesas=despesas)


def carregar_entrada(caminho: Path) -> EntradaNormalizada:
    """Lê um arquivo JSON do disco e retorna a entrada normalizada."""
    try:
        conteudo = caminho.read_text(encoding="utf-8")
    except OSError as exc:
        raise EntradaInvalidaError(f"Não foi possível ler o arquivo '{caminho}': {exc}") from exc
    return parse_entrada(conteudo)
