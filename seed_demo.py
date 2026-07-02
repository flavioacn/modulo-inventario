"""Popula o banco com dados de exemplo (categorias, locais, insumos, movimentações)."""
from decimal import Decimal
from inventario.database import Base, engine, SessionLocal
from inventario import models, schemas, crud

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if not crud.listar_categorias(db):
    cats = ["Cimento e Agregados", "Aço e Estrutura", "Elétrica", "Hidráulica", "EPI"]
    for n in cats:
        crud.criar_categoria(db, schemas.CategoriaCreate(nome=n))

if not crud.listar_locais(db):
    crud.criar_local(db, schemas.LocalCreate(nome="Depósito Central", tipo="DEPOSITO"))
    crud.criar_local(db, schemas.LocalCreate(nome="Canteiro Obra Vila Nova", tipo="CANTEIRO", obra_codigo="OBR-001"))
    crud.criar_local(db, schemas.LocalCreate(nome="Canteiro Obra Centro", tipo="CANTEIRO", obra_codigo="OBR-002"))

if not crud.listar_insumos(db):
    dados = [
        ("CIM-001", "Cimento CP-II 50kg", 1, "SC", "32.50", "50"),
        ("ARE-001", "Areia média lavada", 1, "M3", "95.00", "10"),
        ("ACO-010", "Vergalhão CA-50 10mm", 2, "KG", "7.80", "200"),
        ("FIO-250", "Fio flexível 2,5mm rolo 100m", 3, "RL", "145.00", "5"),
        ("EPI-CAP", "Capacete de segurança", 5, "UN", "18.00", "30"),
    ]
    for cod, desc, cat, un, preco, minimo in dados:
        crud.criar_insumo(db, schemas.InsumoCreate(
            codigo=cod, descricao=desc, categoria_id=cat, unidade_medida=un,
            preco_referencia=Decimal(preco), estoque_minimo=Decimal(minimo)))

    # Entrada no depósito e transferência para canteiro
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=1, tipo="ENTRADA", local_destino_id=1, quantidade=Decimal("100"), documento="NF-1001"))
    crud.registrar_movimentacao(db, schemas.MovimentacaoCreate(
        insumo_id=1, tipo="TRANSFERENCIA", local_origem_id=1, local_destino_id=2, quantidade=Decimal("30")))

print("Seed concluído.")
db.close()
