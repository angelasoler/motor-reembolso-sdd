"""Cálculo de totalizadores (RF-08) e serialização JSON de saída."""

import json
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from reembolso.models import (
    EntradaNormalizada,
    ItemResultado,
    ResultadoReembolso,
)

ZERO = Decimal("0.00")
CENTAVOS = Decimal("0.01")


def _quantizar(valor: Decimal) -> Decimal:
    return valor.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def _decimal_para_numero(valor: Decimal) -> float:
    return float(_quantizar(valor))


def montar_resultado(
    entrada: EntradaNormalizada,
    em_viagem: bool,
    itens: list[ItemResultado],
) -> ResultadoReembolso:
    """Aplica RF-08: calcula totais excluindo estornos (valor_original <= 0)."""
    positivos = [item for item in itens if item.valor_original > ZERO]

    total_solicitado = _quantizar(sum((item.valor_original for item in positivos), ZERO))
    total_reembolsavel = _quantizar(sum((item.valor_reembolsado for item in positivos), ZERO))
    total_recusado = _quantizar(total_solicitado - total_reembolsavel)

    return ResultadoReembolso(
        colaborador=entrada.colaborador,
        periodo=entrada.periodo,
        em_viagem=em_viagem,
        total_solicitado=total_solicitado,
        total_reembolsavel=total_reembolsavel,
        total_recusado=total_recusado,
        itens=list(itens),
    )


def serializar_resultado(resultado: ResultadoReembolso) -> dict[str, Any]:
    """Converte ResultadoReembolso para dicionário compatível com o contrato JSON."""
    return {
        "colaborador": {
            "id": resultado.colaborador.id,
            "nome": resultado.colaborador.nome,
            "centro_custo": resultado.colaborador.centro_custo,
        },
        "periodo": {
            "competencia": resultado.periodo.competencia,
            "inicio": resultado.periodo.inicio.isoformat(),
            "fim": resultado.periodo.fim.isoformat(),
        },
        "em_viagem": resultado.em_viagem,
        "total_solicitado": _decimal_para_numero(resultado.total_solicitado),
        "total_reembolsavel": _decimal_para_numero(resultado.total_reembolsavel),
        "total_recusado": _decimal_para_numero(resultado.total_recusado),
        "itens": [
            {
                "id": item.id,
                "status": item.status,
                "valor_original": _decimal_para_numero(item.valor_original),
                "valor_reembolsado": _decimal_para_numero(item.valor_reembolsado),
                "justificativa": item.justificativa,
            }
            for item in resultado.itens
        ],
    }


def serializar_json(resultado: ResultadoReembolso) -> str:
    """Serializa ResultadoReembolso em string JSON formatada."""
    payload = serializar_resultado(resultado)
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
