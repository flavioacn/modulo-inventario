"""Schemas Pydantic (validação de entrada/saída da API)."""
from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict


# ---------- Categoria ----------
class CategoriaBase(BaseModel):
    nome: str = Field(..., max_length=120)
    descricao: Optional[str] = None
    ativo: bool = True


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaOut(CategoriaBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Local de estoque ----------
class LocalBase(BaseModel):
    nome: str = Field(..., max_length=150)
    tipo: str = Field(..., pattern="^(DEPOSITO|CANTEIRO)$")
    obra_codigo: Optional[str] = None
    endereco: Optional[str] = None
    responsavel: Optional[str] = None
    ativo: bool = True


class LocalCreate(LocalBase):
    pass


class LocalOut(LocalBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Insumo ----------
class InsumoBase(BaseModel):
    codigo: str = Field(..., max_length=60)
    descricao: str = Field(..., max_length=255)
    categoria_id: Optional[int] = None
    unidade_medida: str = Field(..., max_length=10)
    preco_referencia: Decimal = Decimal("0")
    estoque_minimo: Decimal = Decimal("0")
    observacao: Optional[str] = None
    ativo: bool = True


class InsumoCreate(InsumoBase):
    pass


class InsumoUpdate(BaseModel):
    descricao: Optional[str] = None
    categoria_id: Optional[int] = None
    unidade_medida: Optional[str] = None
    preco_referencia: Optional[Decimal] = None
    estoque_minimo: Optional[Decimal] = None
    observacao: Optional[str] = None
    ativo: Optional[bool] = None


class InsumoOut(InsumoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: Optional[dt.datetime] = None
    updated_at: Optional[dt.datetime] = None


# ---------- Movimentação ----------
class MovimentacaoCreate(BaseModel):
    insumo_id: int
    tipo: str = Field(..., pattern="^(ENTRADA|SAIDA|TRANSFERENCIA|AJUSTE)$")
    local_origem_id: Optional[int] = None
    local_destino_id: Optional[int] = None
    quantidade: Decimal = Field(..., gt=0)
    documento: Optional[str] = None
    observacao: Optional[str] = None
    usuario: Optional[str] = None


class MovimentacaoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    insumo_id: int
    tipo: str
    local_origem_id: Optional[int]
    local_destino_id: Optional[int]
    quantidade: Decimal
    data_movimentacao: Optional[dt.datetime]
    documento: Optional[str]
    observacao: Optional[str]
    usuario: Optional[str]


# ---------- Relatório / Pesquisa ----------
class LinhaRelatorio(BaseModel):
    insumo_id: int
    codigo: str
    descricao: str
    categoria: Optional[str]
    unidade_medida: str
    estoque_minimo: Decimal
    saldo_total: Decimal
    valor_total: Decimal
    abaixo_minimo: bool


class RelatorioPesquisa(BaseModel):
    total_itens: int
    valor_total_geral: Decimal
    linhas: List[LinhaRelatorio]
