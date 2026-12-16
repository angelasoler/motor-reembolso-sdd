"""Modelos de dados imutáveis do motor de cálculo de reembolso."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

StatusItem = Literal["aprovado", "parcial", "recusado"]


@dataclass(frozen=True)
class Colaborador:
    id: str
    nome: str
    centro_custo: str


@dataclass(frozen=True)
class Periodo:
    competencia: str
    inicio: date
    fim: date


@dataclass(frozen=True)
class DespesaEntrada:
    id: str
    data: date
    categoria: str
    descricao: str
    fornecedor: str
    valor: Decimal
    tem_nota_fiscal: bool


@dataclass(frozen=True)
class EntradaNormalizada:
    colaborador: Colaborador
    periodo: Periodo
    despesas: list[DespesaEntrada]


@dataclass(frozen=True)
class ItemResultado:
    id: str
    status: StatusItem
    valor_original: Decimal
    valor_reembolsado: Decimal
    justificativa: str


@dataclass(frozen=True)
class ResultadoReembolso:
    colaborador: Colaborador
    periodo: Periodo
    em_viagem: bool
    total_solicitado: Decimal
    total_reembolsavel: Decimal
    total_recusado: Decimal
    itens: list[ItemResultado]
