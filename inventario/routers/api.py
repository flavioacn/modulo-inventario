"""API REST (JSON) - pronta para consumo por outros módulos."""
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from inventario import crud, schemas
from inventario.config import get_settings
from inventario.crud import RegraNegocioError
from inventario.database import get_db

router = APIRouter(prefix=f"{get_settings().MODULE_PREFIX}/api", tags=["api"])


# ---------- Insumos (CRUD) ----------
@router.get("/insumos", response_model=List[schemas.InsumoOut])
def api_listar_insumos(busca: Optional[str] = None, categoria_id: Optional[int] = None,
                       db: Session = Depends(get_db)):
    return crud.listar_insumos(db, busca=busca, categoria_id=categoria_id)


@router.post("/insumos", response_model=schemas.InsumoOut, status_code=201)
def api_criar_insumo(dados: schemas.InsumoCreate, db: Session = Depends(get_db)):
    try:
        return crud.criar_insumo(db, dados)
    except RegraNegocioError as e:
        raise HTTPException(400, str(e))


@router.get("/insumos/{insumo_id}", response_model=schemas.InsumoOut)
def api_obter_insumo(insumo_id: int, db: Session = Depends(get_db)):
    obj = crud.obter_insumo(db, insumo_id)
    if not obj:
        raise HTTPException(404, "Insumo não encontrado.")
    return obj


@router.put("/insumos/{insumo_id}", response_model=schemas.InsumoOut)
def api_atualizar_insumo(insumo_id: int, dados: schemas.InsumoUpdate,
                         db: Session = Depends(get_db)):
    try:
        return crud.atualizar_insumo(db, insumo_id, dados)
    except RegraNegocioError as e:
        raise HTTPException(400, str(e))


@router.delete("/insumos/{insumo_id}", status_code=204)
def api_excluir_insumo(insumo_id: int, db: Session = Depends(get_db)):
    try:
        crud.excluir_insumo(db, insumo_id)
    except RegraNegocioError as e:
        raise HTTPException(400, str(e))


# ---------- Categorias ----------
@router.get("/categorias", response_model=List[schemas.CategoriaOut])
def api_listar_categorias(db: Session = Depends(get_db)):
    return crud.listar_categorias(db)


@router.post("/categorias", response_model=schemas.CategoriaOut, status_code=201)
def api_criar_categoria(dados: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    return crud.criar_categoria(db, dados)


# ---------- Locais ----------
@router.get("/locais", response_model=List[schemas.LocalOut])
def api_listar_locais(db: Session = Depends(get_db)):
    return crud.listar_locais(db)


@router.post("/locais", response_model=schemas.LocalOut, status_code=201)
def api_criar_local(dados: schemas.LocalCreate, db: Session = Depends(get_db)):
    return crud.criar_local(db, dados)


# ---------- Movimentações ----------
@router.post("/movimentacoes", response_model=schemas.MovimentacaoOut, status_code=201)
def api_criar_mov(dados: schemas.MovimentacaoCreate, db: Session = Depends(get_db)):
    try:
        return crud.registrar_movimentacao(db, dados)
    except RegraNegocioError as e:
        raise HTTPException(400, str(e))


@router.get("/movimentacoes", response_model=List[schemas.MovimentacaoOut])
def api_listar_mov(insumo_id: Optional[int] = None, db: Session = Depends(get_db)):
    return crud.listar_movimentacoes(db, insumo_id=insumo_id)


# ---------- Relatório / Pesquisa ----------
@router.get("/relatorio/pesquisa", response_model=schemas.RelatorioPesquisa)
def api_relatorio(busca: Optional[str] = None, categoria_id: Optional[int] = None,
                  local_id: Optional[int] = None,
                  apenas_abaixo_minimo: bool = Query(False),
                  db: Session = Depends(get_db)):
    return crud.relatorio_pesquisa(db, busca=busca, categoria_id=categoria_id,
                                   local_id=local_id,
                                   apenas_abaixo_minimo=apenas_abaixo_minimo)
