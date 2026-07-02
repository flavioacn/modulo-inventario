"""Modelos ORM (SQLAlchemy) do módulo de inventário."""
import datetime as dt

from sqlalchemy import (
    Boolean, CheckConstraint, Column, DateTime, ForeignKey, Index,
    Numeric, String, Text, UniqueConstraint, BigInteger, Integer,
)
from sqlalchemy.orm import relationship

from inventario.database import Base

# PK BIGINT no Postgres, INTEGER (autoincremento) no SQLite
PK = BigInteger().with_variant(Integer, "sqlite")
FK = BigInteger().with_variant(Integer, "sqlite")

# Valores válidos (mantidos como string para portabilidade SQLite/Postgres)
TIPOS_LOCAL = ("DEPOSITO", "CANTEIRO")
TIPOS_MOV = ("ENTRADA", "SAIDA", "TRANSFERENCIA", "AJUSTE")
UNIDADES = ("UN", "PC", "M", "M2", "M3", "KG", "SC", "L", "RL", "CX")


def agora():
    return dt.datetime.now(dt.timezone.utc)


class Categoria(Base):
    __tablename__ = "categoria"
    id = Column(PK, primary_key=True)
    nome = Column(String(120), nullable=False, unique=True)
    descricao = Column(Text)
    ativo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=agora)

    insumos = relationship("Insumo", back_populates="categoria")


class LocalEstoque(Base):
    __tablename__ = "local_estoque"
    id = Column(PK, primary_key=True)
    nome = Column(String(150), nullable=False, unique=True)
    tipo = Column(String(20), nullable=False)  # DEPOSITO | CANTEIRO
    obra_codigo = Column(String(60))
    endereco = Column(String(255))
    responsavel = Column(String(150))
    ativo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=agora)

    __table_args__ = (
        CheckConstraint("tipo IN ('DEPOSITO','CANTEIRO')", name="ck_local_tipo"),
    )


class Insumo(Base):
    __tablename__ = "insumo"
    id = Column(PK, primary_key=True)
    codigo = Column(String(60), nullable=False, unique=True)
    descricao = Column(String(255), nullable=False)
    categoria_id = Column(FK, ForeignKey("categoria.id", ondelete="SET NULL"))
    unidade_medida = Column(String(10), nullable=False)
    preco_referencia = Column(Numeric(14, 2), nullable=False, default=0)
    estoque_minimo = Column(Numeric(14, 3), nullable=False, default=0)
    observacao = Column(Text)
    ativo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=agora)
    updated_at = Column(DateTime(timezone=True), default=agora, onupdate=agora)

    categoria = relationship("Categoria", back_populates="insumos")
    saldos = relationship("SaldoEstoque", back_populates="insumo", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_insumo_descricao", "descricao"),)


class SaldoEstoque(Base):
    __tablename__ = "saldo_estoque"
    id = Column(PK, primary_key=True)
    insumo_id = Column(FK, ForeignKey("insumo.id", ondelete="CASCADE"), nullable=False)
    local_id = Column(FK, ForeignKey("local_estoque.id", ondelete="CASCADE"), nullable=False)
    quantidade = Column(Numeric(14, 3), nullable=False, default=0)
    updated_at = Column(DateTime(timezone=True), default=agora, onupdate=agora)

    insumo = relationship("Insumo", back_populates="saldos")
    local = relationship("LocalEstoque")

    __table_args__ = (
        UniqueConstraint("insumo_id", "local_id", name="uq_saldo_insumo_local"),
        CheckConstraint("quantidade >= 0", name="ck_saldo_nao_negativo"),
    )


class Movimentacao(Base):
    __tablename__ = "movimentacao"
    id = Column(PK, primary_key=True)
    insumo_id = Column(FK, ForeignKey("insumo.id", ondelete="RESTRICT"), nullable=False)
    tipo = Column(String(20), nullable=False)  # ENTRADA|SAIDA|TRANSFERENCIA|AJUSTE
    local_origem_id = Column(FK, ForeignKey("local_estoque.id", ondelete="RESTRICT"))
    local_destino_id = Column(FK, ForeignKey("local_estoque.id", ondelete="RESTRICT"))
    quantidade = Column(Numeric(14, 3), nullable=False)
    data_movimentacao = Column(DateTime(timezone=True), default=agora)
    documento = Column(String(120))
    observacao = Column(Text)
    usuario = Column(String(120))
    created_at = Column(DateTime(timezone=True), default=agora)

    insumo = relationship("Insumo")
    local_origem = relationship("LocalEstoque", foreign_keys=[local_origem_id])
    local_destino = relationship("LocalEstoque", foreign_keys=[local_destino_id])

    __table_args__ = (
        CheckConstraint("quantidade > 0", name="ck_mov_qtd_positiva"),
        CheckConstraint("tipo IN ('ENTRADA','SAIDA','TRANSFERENCIA','AJUSTE')", name="ck_mov_tipo"),
    )
