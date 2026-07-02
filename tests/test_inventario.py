"""Testes do módulo de inventário (usa SQLite em memória)."""
import os, tempfile, pathlib
# Banco de teste em pasta temporaria do SO (funciona em Windows e Linux)
_db = pathlib.Path(tempfile.gettempdir()) / "test_inventario.db"
os.environ["DATABASE_URL"] = "sqlite:///" + _db.as_posix()

from decimal import Decimal
import pytest

from inventario.database import Base, engine, SessionLocal
from inventario import schemas, crud
from inventario.crud import RegraNegocioError


@pytest.fixture()
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    s = SessionLocal()
    crud.criar_categoria(s, schemas.CategoriaCreate(nome="Cimento"))
    crud.criar_local(s, schemas.LocalCreate(nome="Deposito", tipo="DEPOSITO"))
    crud.criar_local(s, schemas.LocalCreate(nome="Canteiro A", tipo="CANTEIRO"))
    yield s
    s.close()


def _insumo(db):
    return crud.criar_insumo(db, schemas.InsumoCreate(
        codigo="CIM-001", descricao="Cimento CP-II", categoria_id=1,
        unidade_medida="SC", preco_referencia=Decimal("30"), estoque_minimo=Decimal("50")))


def test_crud_insumo(db):
    i = _insumo(db)
    assert i.id is not None
    crud.atualizar_insumo(db, i.id, schemas.InsumoUpdate(preco_referencia=Decimal("35")))
    assert crud.obter_insumo(db, i.id).preco_referencia == Decimal("35")


def test_codigo_duplicado(db):
    _insumo(db)
    with pytest.raises(RegraNegocioError):
        _insumo(db)


def test_entrada_saida_e_saldo(db):
    i = _insumo(db)
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=i.id, tipo="ENTRADA", local_destino_id=1, quantidade=Decimal("100")))
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=i.id, tipo="SAIDA", local_origem_id=1, quantidade=Decimal("40")))
    rel = crud.relatorio_pesquisa(db)
    linha = rel.linhas[0]
    assert linha.saldo_total == Decimal("60")


def test_saida_sem_saldo_falha(db):
    i = _insumo(db)
    with pytest.raises(RegraNegocioError):
        crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
            insumo_id=i.id, tipo="SAIDA", local_origem_id=1, quantidade=Decimal("10")))


def test_transferencia(db):
    i = _insumo(db)
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=i.id, tipo="ENTRADA", local_destino_id=1, quantidade=Decimal("100")))
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=i.id, tipo="TRANSFERENCIA", local_origem_id=1, local_destino_id=2,
        quantidade=Decimal("30")))
    saldos = {s.local_id: s.quantidade for s in crud.saldos_do_insumo(db, i.id)}
    assert saldos[1] == Decimal("70")
    assert saldos[2] == Decimal("30")


def test_relatorio_abaixo_minimo(db):
    i = _insumo(db)  # minimo 50
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=i.id, tipo="ENTRADA", local_destino_id=1, quantidade=Decimal("10")))
    rel = crud.relatorio_pesquisa(db, apenas_abaixo_minimo=True)
    assert rel.total_itens == 1
    assert rel.linhas[0].abaixo_minimo is True
