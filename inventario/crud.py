"""Camada de regras de negócio e acesso a dados."""
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from inventario import models, schemas


class RegraNegocioError(Exception):
    """Erro de validação de regra de negócio (ex.: saldo insuficiente)."""


# ===================== CATEGORIA =====================
def listar_categorias(db: Session) -> List[models.Categoria]:
    return db.query(models.Categoria).order_by(models.Categoria.nome).all()


def criar_categoria(db: Session, dados: schemas.CategoriaCreate) -> models.Categoria:
    obj = models.Categoria(**dados.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj


# ===================== LOCAL =====================
def listar_locais(db: Session) -> List[models.LocalEstoque]:
    return db.query(models.LocalEstoque).order_by(models.LocalEstoque.nome).all()


def obter_local(db: Session, local_id: int) -> Optional[models.LocalEstoque]:
    return db.get(models.LocalEstoque, local_id)


def criar_local(db: Session, dados: schemas.LocalCreate) -> models.LocalEstoque:
    obj = models.LocalEstoque(**dados.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj


# ===================== INSUMO (CRUD) =====================
def listar_insumos(db: Session, busca: Optional[str] = None,
                   categoria_id: Optional[int] = None,
                   apenas_ativos: bool = False) -> List[models.Insumo]:
    q = db.query(models.Insumo)
    if busca:
        termo = f"%{busca.lower()}%"
        q = q.filter(func.lower(models.Insumo.descricao).like(termo)
                     | func.lower(models.Insumo.codigo).like(termo))
    if categoria_id:
        q = q.filter(models.Insumo.categoria_id == categoria_id)
    if apenas_ativos:
        q = q.filter(models.Insumo.ativo.is_(True))
    return q.order_by(models.Insumo.descricao).all()


def obter_insumo(db: Session, insumo_id: int) -> Optional[models.Insumo]:
    return db.get(models.Insumo, insumo_id)


def obter_insumo_por_codigo(db: Session, codigo: str) -> Optional[models.Insumo]:
    return db.query(models.Insumo).filter(models.Insumo.codigo == codigo).first()


def criar_insumo(db: Session, dados: schemas.InsumoCreate) -> models.Insumo:
    if obter_insumo_por_codigo(db, dados.codigo):
        raise RegraNegocioError(f"Já existe insumo com código '{dados.codigo}'.")
    obj = models.Insumo(**dados.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj


def atualizar_insumo(db: Session, insumo_id: int, dados: schemas.InsumoUpdate) -> models.Insumo:
    obj = obter_insumo(db, insumo_id)
    if not obj:
        raise RegraNegocioError("Insumo não encontrado.")
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(obj, campo, valor)
    db.commit(); db.refresh(obj)
    return obj


def excluir_insumo(db: Session, insumo_id: int) -> None:
    obj = obter_insumo(db, insumo_id)
    if not obj:
        raise RegraNegocioError("Insumo não encontrado.")
    tem_mov = db.query(models.Movimentacao).filter(
        models.Movimentacao.insumo_id == insumo_id).first()
    if tem_mov:
        # Preserva histórico: inativa em vez de apagar fisicamente.
        obj.ativo = False
        db.commit()
        raise RegraNegocioError(
            "Insumo possui movimentações e foi INATIVADO (exclusão lógica) "
            "para preservar o histórico.")
    db.delete(obj); db.commit()


# ===================== SALDO =====================
def _get_or_create_saldo(db: Session, insumo_id: int, local_id: int) -> models.SaldoEstoque:
    saldo = db.query(models.SaldoEstoque).filter_by(
        insumo_id=insumo_id, local_id=local_id).first()
    if not saldo:
        saldo = models.SaldoEstoque(insumo_id=insumo_id, local_id=local_id,
                                    quantidade=Decimal("0"))
        db.add(saldo); db.flush()
    return saldo


def saldos_do_insumo(db: Session, insumo_id: int):
    return db.query(models.SaldoEstoque).filter_by(insumo_id=insumo_id).all()


# ===================== MOVIMENTAÇÃO =====================
def registrar_movimentacao(db: Session, dados: schemas.MovimentacaoCreate) -> models.Movimentacao:
    """Registra movimentação e atualiza os saldos por local atomicamente."""
    insumo = obter_insumo(db, dados.insumo_id)
    if not insumo:
        raise RegraNegocioError("Insumo não encontrado.")
    qtd = Decimal(str(dados.quantidade))

    if dados.tipo == "ENTRADA":
        if not dados.local_destino_id:
            raise RegraNegocioError("ENTRADA exige local de destino.")
        s = _get_or_create_saldo(db, insumo.id, dados.local_destino_id)
        s.quantidade = s.quantidade + qtd

    elif dados.tipo == "SAIDA":
        if not dados.local_origem_id:
            raise RegraNegocioError("SAÍDA exige local de origem.")
        s = _get_or_create_saldo(db, insumo.id, dados.local_origem_id)
        if s.quantidade < qtd:
            raise RegraNegocioError(
                f"Saldo insuficiente no local (disponível {s.quantidade}).")
        s.quantidade = s.quantidade - qtd

    elif dados.tipo == "TRANSFERENCIA":
        if not (dados.local_origem_id and dados.local_destino_id):
            raise RegraNegocioError("TRANSFERÊNCIA exige origem e destino.")
        if dados.local_origem_id == dados.local_destino_id:
            raise RegraNegocioError("Origem e destino devem ser diferentes.")
        s_orig = _get_or_create_saldo(db, insumo.id, dados.local_origem_id)
        if s_orig.quantidade < qtd:
            raise RegraNegocioError(
                f"Saldo insuficiente na origem (disponível {s_orig.quantidade}).")
        s_dest = _get_or_create_saldo(db, insumo.id, dados.local_destino_id)
        s_orig.quantidade = s_orig.quantidade - qtd
        s_dest.quantidade = s_dest.quantidade + qtd

    elif dados.tipo == "AJUSTE":
        # Define o saldo do local de destino para a quantidade informada.
        if not dados.local_destino_id:
            raise RegraNegocioError("AJUSTE exige local de destino.")
        s = _get_or_create_saldo(db, insumo.id, dados.local_destino_id)
        s.quantidade = qtd
    else:
        raise RegraNegocioError("Tipo de movimentação inválido.")

    mov = models.Movimentacao(**dados.model_dump())
    db.add(mov)
    db.commit()
    db.refresh(mov)
    return mov


def listar_movimentacoes(db: Session, insumo_id: Optional[int] = None, limite: int = 200):
    q = db.query(models.Movimentacao)
    if insumo_id:
        q = q.filter(models.Movimentacao.insumo_id == insumo_id)
    return q.order_by(models.Movimentacao.data_movimentacao.desc()).limit(limite).all()


# ===================== RELATÓRIO / PESQUISA =====================
def relatorio_pesquisa(db: Session, busca: Optional[str] = None,
                       categoria_id: Optional[int] = None,
                       local_id: Optional[int] = None,
                       apenas_abaixo_minimo: bool = False) -> schemas.RelatorioPesquisa:
    """Saldo consolidado por insumo, com filtros. Se local_id, restringe ao local."""
    soma_local = func.coalesce(func.sum(models.SaldoEstoque.quantidade), 0)

    join_cond = models.SaldoEstoque.insumo_id == models.Insumo.id
    q = (db.query(
            models.Insumo.id, models.Insumo.codigo, models.Insumo.descricao,
            models.Categoria.nome, models.Insumo.unidade_medida,
            models.Insumo.estoque_minimo, models.Insumo.preco_referencia,
            soma_local.label("saldo_total"))
         .outerjoin(models.Categoria, models.Categoria.id == models.Insumo.categoria_id))

    if local_id:
        q = q.outerjoin(models.SaldoEstoque,
                        (join_cond) & (models.SaldoEstoque.local_id == local_id))
    else:
        q = q.outerjoin(models.SaldoEstoque, join_cond)

    if busca:
        termo = f"%{busca.lower()}%"
        q = q.filter(func.lower(models.Insumo.descricao).like(termo)
                     | func.lower(models.Insumo.codigo).like(termo))
    if categoria_id:
        q = q.filter(models.Insumo.categoria_id == categoria_id)

    q = q.group_by(models.Insumo.id, models.Categoria.nome).order_by(models.Insumo.descricao)

    linhas: List[schemas.LinhaRelatorio] = []
    valor_geral = Decimal("0")
    for row in q.all():
        saldo = Decimal(str(row.saldo_total or 0))
        valor = saldo * Decimal(str(row.preco_referencia or 0))
        abaixo = saldo < Decimal(str(row.estoque_minimo or 0))
        if apenas_abaixo_minimo and not abaixo:
            continue
        valor_geral += valor
        linhas.append(schemas.LinhaRelatorio(
            insumo_id=row.id, codigo=row.codigo, descricao=row.descricao,
            categoria=row.nome, unidade_medida=row.unidade_medida,
            estoque_minimo=Decimal(str(row.estoque_minimo or 0)),
            saldo_total=saldo, valor_total=valor, abaixo_minimo=abaixo))

    return schemas.RelatorioPesquisa(
        total_itens=len(linhas), valor_total_geral=valor_geral, linhas=linhas)


# ===================== IMPORTAÇÃO / EXPORTAÇÃO (Excel) =====================
def get_or_create_categoria(db: Session, nome: Optional[str]) -> Optional[models.Categoria]:
    """Retorna a categoria pelo nome (case-insensitive); cria se não existir."""
    if not nome or not str(nome).strip():
        return None
    nome = str(nome).strip()
    cat = (db.query(models.Categoria)
           .filter(func.lower(models.Categoria.nome) == nome.lower()).first())
    if not cat:
        cat = models.Categoria(nome=nome)
        db.add(cat)
        db.flush()
    return cat


def dados_exportacao(db: Session) -> List[dict]:
    """Lista os insumos no formato de linhas para a planilha de exportação."""
    linhas = []
    for i in listar_insumos(db):
        linhas.append({
            "codigo": i.codigo,
            "descricao": i.descricao,
            "categoria": i.categoria.nome if i.categoria else "",
            "unidade_medida": i.unidade_medida,
            "preco_referencia": float(i.preco_referencia or 0),
            "estoque_minimo": float(i.estoque_minimo or 0),
            "observacao": i.observacao or "",
            "ativo": "Sim" if i.ativo else "Não",
        })
    return linhas


def _parse_ativo(valor) -> bool:
    s = str(valor or "").strip().lower()
    return s not in ("não", "nao", "n", "false", "0", "inativo")


def importar_insumos(db: Session, linhas: List[dict]) -> dict:
    """Cria/atualiza insumos a partir das linhas lidas da planilha.

    Regra: upsert pelo código (existe -> atualiza; não existe -> cria).
    Cada linha roda em um savepoint próprio: um erro em uma linha não
    invalida as demais. Retorna um resumo com contagens e o detalhe por linha.
    """
    from inventario.excel_io import to_decimal

    itens, criados, atualizados, erros = [], 0, 0, 0
    for ln in linhas:
        nlin = ln.get("_linha", "?")
        codigo = (ln.get("codigo") or "").strip()
        descricao = (ln.get("descricao") or "").strip()
        unidade = (ln.get("unidade_medida") or "").strip().upper()
        try:
            with db.begin_nested():   # savepoint por linha
                if not codigo:
                    raise RegraNegocioError("Código é obrigatório.")
                if not descricao:
                    raise RegraNegocioError("Descrição é obrigatória.")
                if unidade not in models.UNIDADES:
                    raise RegraNegocioError(
                        f"Unidade '{unidade}' inválida (use: {', '.join(models.UNIDADES)}).")

                categoria = get_or_create_categoria(db, ln.get("categoria"))
                preco = to_decimal(ln.get("preco_referencia"))
                minimo = to_decimal(ln.get("estoque_minimo"))
                ativo = _parse_ativo(ln.get("ativo", "Sim"))
                obs = (ln.get("observacao") or "").strip() or None

                existente = obter_insumo_por_codigo(db, codigo)
                if existente:
                    existente.descricao = descricao
                    existente.categoria_id = categoria.id if categoria else None
                    existente.unidade_medida = unidade
                    existente.preco_referencia = preco
                    existente.estoque_minimo = minimo
                    existente.observacao = obs
                    existente.ativo = ativo
                    acao = "atualizado"
                else:
                    db.add(models.Insumo(
                        codigo=codigo, descricao=descricao,
                        categoria_id=categoria.id if categoria else None,
                        unidade_medida=unidade, preco_referencia=preco,
                        estoque_minimo=minimo, observacao=obs, ativo=ativo))
                    acao = "criado"
            # savepoint confirmado
            if acao == "criado":
                criados += 1
            else:
                atualizados += 1
            itens.append({"linha": nlin, "codigo": codigo, "status": acao, "mensagem": "OK"})
        except Exception as e:  # noqa: BLE001 - reporta o erro da linha e segue
            erros += 1
            itens.append({"linha": nlin, "codigo": codigo,
                          "status": "erro", "mensagem": str(e)})

    db.commit()
    return {"total": len(linhas), "criados": criados,
            "atualizados": atualizados, "erros": erros, "itens": itens}
