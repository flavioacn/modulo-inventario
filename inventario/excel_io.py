"""Importação e exportação de insumos via planilha Excel (.xlsx).

Layout único usado tanto para o modelo de importação quanto para a exportação,
permitindo o ciclo: exportar -> editar no Excel -> importar de volta.
"""
from __future__ import annotations

import io
from decimal import Decimal, InvalidOperation
from typing import List, Dict, Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

from inventario.models import UNIDADES

# Coluna interna -> título exibido no cabeçalho da planilha
COLUNAS = [
    ("codigo",           "Código*"),
    ("descricao",        "Descrição*"),
    ("categoria",        "Categoria"),
    ("unidade_medida",   "Unidade*"),
    ("preco_referencia", "Preço de referência"),
    ("estoque_minimo",   "Estoque mínimo"),
    ("observacao",       "Observação"),
    ("ativo",            "Ativo (Sim/Não)"),
]
CAMPOS = [c[0] for c in COLUNAS]
TITULOS = [c[1] for c in COLUNAS]
ABA = "Insumos"

_HEAD_FILL = PatternFill("solid", fgColor="1F4E79")
_HEAD_FONT = Font(bold=True, color="FFFFFF", size=11)
_THIN = Side(style="thin", color="BBBBBB")
_BORDER = Border(left=_THIN, right=_THIN, top=_THIN, bottom=_THIN)
_LARGURAS = [16, 40, 24, 12, 18, 16, 36, 16]


def _monta_aba_insumos(ws, linhas: List[Dict[str, Any]]):
    # Cabeçalho
    for j, titulo in enumerate(TITULOS, start=1):
        c = ws.cell(row=1, column=j, value=titulo)
        c.fill = _HEAD_FILL
        c.font = _HEAD_FONT
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = _BORDER
    for j, larg in enumerate(_LARGURAS, start=1):
        ws.column_dimensions[ws.cell(row=1, column=j).column_letter].width = larg
    ws.freeze_panes = "A2"

    # Dados
    for i, linha in enumerate(linhas, start=2):
        for j, campo in enumerate(CAMPOS, start=1):
            ws.cell(row=i, column=j, value=linha.get(campo, "")).border = _BORDER

    # Validação de dados (unidade e ativo) para até 1000 linhas
    dv_un = DataValidation(type="list", formula1='"%s"' % ",".join(UNIDADES), allow_blank=True)
    dv_at = DataValidation(type="list", formula1='"Sim,Não"', allow_blank=True)
    ws.add_data_validation(dv_un)
    ws.add_data_validation(dv_at)
    dv_un.add(f"D2:D1000")   # coluna Unidade
    dv_at.add(f"H2:H1000")   # coluna Ativo


def _aba_instrucoes(wb, categorias: List[str]):
    ws = wb.create_sheet("Instruções")
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 80
    ws["A1"] = "Coluna"; ws["B1"] = "Como preencher"
    for c in ("A1", "B1"):
        ws[c].font = _HEAD_FONT; ws[c].fill = _HEAD_FILL
    info = [
        ("Código*", "Obrigatório e único. Identifica o insumo. Se já existir, o insumo será ATUALIZADO; senão, CRIADO."),
        ("Descrição*", "Obrigatória. Nome/descrição do insumo."),
        ("Categoria", "Opcional. Nome da categoria. Se não existir, será criada automaticamente."),
        ("Unidade*", "Obrigatória. Valores válidos: " + ", ".join(UNIDADES) + "."),
        ("Preço de referência", "Opcional. Número (use vírgula ou ponto). Ex.: 32,50. Padrão 0."),
        ("Estoque mínimo", "Opcional. Número. Padrão 0."),
        ("Observação", "Opcional. Texto livre."),
        ("Ativo (Sim/Não)", "Opcional. 'Sim' (padrão) ou 'Não'."),
    ]
    r = 2
    for col, txt in info:
        ws.cell(row=r, column=1, value=col).font = Font(bold=True)
        ws.cell(row=r, column=2, value=txt).alignment = Alignment(wrap_text=True, vertical="top")
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="Categorias existentes:").font = Font(bold=True)
    ws.cell(row=r, column=2, value=", ".join(categorias) if categorias else "(nenhuma)")


def gerar_planilha(linhas: List[Dict[str, Any]], categorias: List[str]) -> bytes:
    """Gera o .xlsx (modelo em branco se linhas=[] ; exportação se preenchido)."""
    wb = Workbook()
    ws = wb.active
    ws.title = ABA
    _monta_aba_insumos(ws, linhas)
    _aba_instrucoes(wb, categorias)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def ler_planilha(conteudo: bytes) -> List[Dict[str, Any]]:
    """Lê o arquivo enviado e retorna uma lista de dicionários (uma por linha).

    Mapeia as colunas pelos títulos do cabeçalho (tolerante à ordem).
    Cada item inclui a chave especial '_linha' com o número da linha na planilha.
    """
    wb = load_workbook(io.BytesIO(conteudo), data_only=True)
    ws = wb[ABA] if ABA in wb.sheetnames else wb.active

    # Mapa título -> campo (normalizando)
    def norm(s):
        return str(s or "").strip().lower().rstrip("*").strip()
    titulo_para_campo = {norm(t): c for c, t in COLUNAS}
    # aceita tambem o proprio nome do campo como cabeçalho
    for c in CAMPOS:
        titulo_para_campo.setdefault(c, c)

    header = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), None)
    if not header:
        return []
    col_idx = {}
    for idx, h in enumerate(header):
        campo = titulo_para_campo.get(norm(h))
        if campo:
            col_idx[campo] = idx

    linhas = []
    for n, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if row is None or all((v is None or str(v).strip() == "") for v in row):
            continue
        item = {"_linha": n}
        for campo, idx in col_idx.items():
            val = row[idx] if idx < len(row) else None
            item[campo] = ("" if val is None else str(val).strip())
        linhas.append(item)
    return linhas


def to_decimal(valor, padrao="0") -> Decimal:
    """Converte texto em Decimal aceitando formatos PT-BR e EN.

    Ex.: "32,50" -> 32.50 ; "1.234,56" -> 1234.56 ; "32.50" -> 32.50 ; "100" -> 100
    """
    if valor in (None, ""):
        return Decimal(padrao)
    s = str(valor).strip()
    if "," in s:                      # vírgula é o separador decimal
        s = s.replace(".", "").replace(",", ".")
    try:
        return Decimal(s)
    except (InvalidOperation, ValueError):
        return Decimal(padrao)
