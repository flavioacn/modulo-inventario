"""Rotas web (HTML/Jinja2) com telas de CRUD e relatório."""
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from inventario import crud, excel_io, schemas
from inventario.config import get_settings
from inventario.crud import RegraNegocioError
from inventario.database import get_db

settings = get_settings()
PREFIXO = settings.MODULE_PREFIX

router = APIRouter(prefix=PREFIXO, tags=["web"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))
templates.env.globals["prefixo"] = PREFIXO


def _dec(v, padrao="0") -> Decimal:
    try:
        return Decimal(str(v).replace(",", ".")) if v not in (None, "") else Decimal(padrao)
    except (InvalidOperation, ValueError):
        return Decimal(padrao)


# ---------- Dashboard ----------
@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    rel = crud.relatorio_pesquisa(db)
    abaixo = [l for l in rel.linhas if l.abaixo_minimo]
    return templates.TemplateResponse(request, "index.html", {
        "request": request, "rel": rel, "abaixo": abaixo,
        "qtd_insumos": len(rel.linhas), "qtd_locais": len(crud.listar_locais(db)),
    })


# ---------- Insumos ----------
@router.get("/insumos", response_class=HTMLResponse)
def insumos_list(request: Request, busca: Optional[str] = None,
                 categoria_id: Optional[int] = None, db: Session = Depends(get_db)):
    insumos = crud.listar_insumos(db, busca=busca, categoria_id=categoria_id)
    return templates.TemplateResponse(request, "insumos/list.html", {
        "request": request, "insumos": insumos, "categorias": crud.listar_categorias(db),
        "busca": busca or "", "categoria_id": categoria_id})


@router.get("/insumos/novo", response_class=HTMLResponse)
def insumo_novo_form(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "insumos/form.html", {
        "request": request, "insumo": None, "categorias": crud.listar_categorias(db),
        "unidades": schemas_unidades(), "erro": None})


@router.post("/insumos/novo")
def insumo_novo_salvar(request: Request, codigo: str = Form(...), descricao: str = Form(...),
                       unidade_medida: str = Form(...), categoria_id: Optional[str] = Form(None),
                       preco_referencia: str = Form("0"), estoque_minimo: str = Form("0"),
                       observacao: str = Form(""), db: Session = Depends(get_db)):
    try:
        dados = schemas.InsumoCreate(
            codigo=codigo.strip(), descricao=descricao.strip(),
            categoria_id=int(categoria_id) if categoria_id else None,
            unidade_medida=unidade_medida, preco_referencia=_dec(preco_referencia),
            estoque_minimo=_dec(estoque_minimo), observacao=observacao or None)
        crud.criar_insumo(db, dados)
    except (RegraNegocioError, Exception) as e:
        return templates.TemplateResponse(request, "insumos/form.html", {
            "request": request, "insumo": None, "categorias": crud.listar_categorias(db),
            "unidades": schemas_unidades(), "erro": str(e)}, status_code=400)
    return RedirectResponse(f"{PREFIXO}/insumos", status_code=303)


@router.get("/insumos/{insumo_id}/editar", response_class=HTMLResponse)
def insumo_editar_form(insumo_id: int, request: Request, db: Session = Depends(get_db)):
    insumo = crud.obter_insumo(db, insumo_id)
    saldos = crud.saldos_do_insumo(db, insumo_id)
    return templates.TemplateResponse(request, "insumos/form.html", {
        "request": request, "insumo": insumo, "saldos": saldos,
        "categorias": crud.listar_categorias(db), "unidades": schemas_unidades(), "erro": None})


@router.post("/insumos/{insumo_id}/editar")
def insumo_editar_salvar(insumo_id: int, request: Request, descricao: str = Form(...),
                         unidade_medida: str = Form(...), categoria_id: Optional[str] = Form(None),
                         preco_referencia: str = Form("0"), estoque_minimo: str = Form("0"),
                         observacao: str = Form(""), ativo: Optional[str] = Form(None),
                         db: Session = Depends(get_db)):
    dados = schemas.InsumoUpdate(
        descricao=descricao.strip(),
        categoria_id=int(categoria_id) if categoria_id else None,
        unidade_medida=unidade_medida, preco_referencia=_dec(preco_referencia),
        estoque_minimo=_dec(estoque_minimo), observacao=observacao or None,
        ativo=(ativo == "on"))
    crud.atualizar_insumo(db, insumo_id, dados)
    return RedirectResponse(f"{PREFIXO}/insumos", status_code=303)


@router.post("/insumos/{insumo_id}/excluir")
def insumo_excluir(insumo_id: int, request: Request, db: Session = Depends(get_db)):
    msg = None
    try:
        crud.excluir_insumo(db, insumo_id)
    except RegraNegocioError as e:
        msg = str(e)
    insumos = crud.listar_insumos(db)
    return templates.TemplateResponse(request, "insumos/list.html", {
        "request": request, "insumos": insumos, "categorias": crud.listar_categorias(db),
        "busca": "", "categoria_id": None, "msg": msg})


# ---------- Importação / Exportação (Excel) ----------
_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


@router.get("/insumos/modelo")
def insumos_modelo(db: Session = Depends(get_db)):
    cats = [c.nome for c in crud.listar_categorias(db)]
    conteudo = excel_io.gerar_planilha([], cats)
    return Response(conteudo, media_type=_XLSX,
                    headers={"Content-Disposition": "attachment; filename=modelo_insumos.xlsx"})


@router.get("/insumos/exportar")
def insumos_exportar(db: Session = Depends(get_db)):
    cats = [c.nome for c in crud.listar_categorias(db)]
    conteudo = excel_io.gerar_planilha(crud.dados_exportacao(db), cats)
    return Response(conteudo, media_type=_XLSX,
                    headers={"Content-Disposition": "attachment; filename=insumos.xlsx"})


@router.get("/insumos/importar", response_class=HTMLResponse)
def insumos_importar_form(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "insumos/importar.html",
        {"request": request, "resultado": None, "erro": None})


@router.post("/insumos/importar", response_class=HTMLResponse)
async def insumos_importar(request: Request, arquivo: UploadFile = File(...),
                           db: Session = Depends(get_db)):
    erro = resultado = None
    try:
        conteudo = await arquivo.read()
        linhas = excel_io.ler_planilha(conteudo)
        if not linhas:
            erro = "A planilha não contém linhas de dados (aba 'Insumos')."
        else:
            resultado = crud.importar_insumos(db, linhas)
    except Exception as e:  # noqa: BLE001
        erro = f"Não foi possível ler a planilha: {e}"
    return templates.TemplateResponse(request, "insumos/importar.html",
        {"request": request, "resultado": resultado, "erro": erro})


# ---------- Locais ----------
@router.get("/locais", response_class=HTMLResponse)
def locais_list(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "locais/list.html", {
        "request": request, "locais": crud.listar_locais(db)})


@router.post("/locais/novo")
def local_novo(nome: str = Form(...), tipo: str = Form(...), obra_codigo: str = Form(""),
               endereco: str = Form(""), responsavel: str = Form(""),
               db: Session = Depends(get_db)):
    crud.criar_local(db, schemas.LocalCreate(
        nome=nome.strip(), tipo=tipo, obra_codigo=obra_codigo or None,
        endereco=endereco or None, responsavel=responsavel or None))
    return RedirectResponse(f"{PREFIXO}/locais", status_code=303)


# ---------- Categorias ----------
@router.get("/categorias", response_class=HTMLResponse)
def categorias_list(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "categorias/list.html", {
        "request": request, "categorias": crud.listar_categorias(db)})


@router.post("/categorias/novo")
def categoria_novo(nome: str = Form(...), descricao: str = Form(""),
                   db: Session = Depends(get_db)):
    crud.criar_categoria(db, schemas.CategoriaCreate(nome=nome.strip(),
                                                     descricao=descricao or None))
    return RedirectResponse(f"{PREFIXO}/categorias", status_code=303)


# ---------- Movimentações ----------
@router.get("/movimentacoes", response_class=HTMLResponse)
def mov_list(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "movimentacoes/list.html", {
        "request": request, "movs": crud.listar_movimentacoes(db),
        "insumos": crud.listar_insumos(db, apenas_ativos=True),
        "locais": crud.listar_locais(db), "erro": None})


@router.post("/movimentacoes/novo")
def mov_novo(request: Request, insumo_id: int = Form(...), tipo: str = Form(...),
             quantidade: str = Form(...), local_origem_id: Optional[str] = Form(None),
             local_destino_id: Optional[str] = Form(None), documento: str = Form(""),
             observacao: str = Form(""), db: Session = Depends(get_db)):
    try:
        dados = schemas.MovimentacaoCreate(
            insumo_id=insumo_id, tipo=tipo, quantidade=_dec(quantidade),
            local_origem_id=int(local_origem_id) if local_origem_id else None,
            local_destino_id=int(local_destino_id) if local_destino_id else None,
            documento=documento or None, observacao=observacao or None, usuario="web")
        crud.registrar_movimentacao(db, dados)
    except (RegraNegocioError, Exception) as e:
        return templates.TemplateResponse(request, "movimentacoes/list.html", {
            "request": request, "movs": crud.listar_movimentacoes(db),
            "insumos": crud.listar_insumos(db, apenas_ativos=True),
            "locais": crud.listar_locais(db), "erro": str(e)}, status_code=400)
    return RedirectResponse(f"{PREFIXO}/movimentacoes", status_code=303)


# ---------- Relatório / Pesquisa ----------
@router.get("/relatorio", response_class=HTMLResponse)
def relatorio(request: Request, busca: Optional[str] = None,
              categoria_id: Optional[int] = None, local_id: Optional[int] = None,
              apenas_abaixo_minimo: Optional[str] = None, db: Session = Depends(get_db)):
    apenas = apenas_abaixo_minimo == "on"
    categorias = crud.listar_categorias(db)
    locais = crud.listar_locais(db)
    rel = crud.relatorio_pesquisa(db, busca=busca, categoria_id=categoria_id,
                                  local_id=local_id, apenas_abaixo_minimo=apenas)

    # Descricao dos filtros aplicados (para o cabecalho de impressao)
    partes = []
    if busca:
        partes.append(f'texto "{busca}"')
    if categoria_id:
        cat = next((c.nome for c in categorias if c.id == categoria_id), None)
        partes.append(f"categoria: {cat}" if cat else "categoria")
    if local_id:
        loc = next((l.nome for l in locais if l.id == local_id), None)
        partes.append(f"local: {loc}" if loc else "local")
    else:
        partes.append("todos os locais (saldo total)")
    if apenas:
        partes.append("apenas abaixo do mínimo")
    filtros_aplicados = "; ".join(partes) if partes else "nenhum"

    from datetime import datetime
    return templates.TemplateResponse(request, "relatorios/pesquisa.html", {
        "request": request, "rel": rel, "categorias": categorias,
        "locais": locais, "busca": busca or "",
        "categoria_id": categoria_id, "local_id": local_id,
        "apenas_abaixo_minimo": apenas,
        "app_name": get_settings().APP_NAME,
        "gerado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "filtros_aplicados": filtros_aplicados})


def schemas_unidades():
    from inventario.models import UNIDADES
    return UNIDADES
