# Módulo de Inventário — Construção Civil

Sistema web para controle de inventário de insumos de construção civil, com CRUD
completo, controle de saldo por local (depósito e canteiros de obra), movimentações
de estoque (entrada, saída, transferência e ajuste) e relatório de pesquisa de insumos.

Projetado para evoluir como **módulo** integrável a um sistema maior de construção
civil (Compras, Financeiro, Projetos), expondo uma **API REST** própria.

## Stack
- Python 3.10+ / FastAPI
- SQLAlchemy 2 (ORM)
- PostgreSQL 13+ (produção) — SQLite automático para testes locais
- Jinja2 + Bootstrap 5 (frontend web)

## Estrutura
```
inventario-construcao/
├── app/
│   ├── main.py            # aplicação FastAPI
│   ├── config.py          # configurações (.env)
│   ├── database.py        # engine/sessão SQLAlchemy
│   ├── models.py          # modelos ORM
│   ├── schemas.py         # schemas Pydantic
│   ├── crud.py            # regras de negócio
│   ├── routers/
│   │   ├── api.py         # API REST (/api/...)
│   │   └── web.py         # páginas HTML
│   └── templates/         # telas Jinja2
├── sql/
│   ├── schema.sql         # schema PostgreSQL
│   └── seed.sql           # dados de exemplo
├── tests/                 # testes pytest
├── seed_demo.py           # popula o banco com exemplos
├── requirements.txt
└── .env.example
```

## Como rodar (local, sem Postgres)
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_demo.py            # opcional: dados de exemplo (usa SQLite)
uvicorn inventario.main:app --reload
```
Acesse: http://localhost:8000 — documentação da API em http://localhost:8000/docs

## Como rodar com PostgreSQL
1. Crie o banco e o usuário:
   ```sql
   CREATE DATABASE inventario;
   CREATE USER inventario WITH PASSWORD 'senha';
   GRANT ALL PRIVILEGES ON DATABASE inventario TO inventario;
   ```
2. Aplique o schema: `psql -U inventario -d inventario -f sql/schema.sql`
3. Copie `.env.example` para `.env` e ajuste `DATABASE_URL`.
4. `uvicorn inventario.main:app --reload`

## Testes
```bash
pytest -q
```

## API (resumo)
| Método | Rota | Descrição |
|--------|------|-----------|
| GET    | /api/insumos | Lista/pesquisa insumos |
| POST   | /api/insumos | Cria insumo |
| GET    | /api/insumos/{id} | Consulta insumo |
| PUT    | /api/insumos/{id} | Atualiza insumo |
| DELETE | /api/insumos/{id} | Exclui/inativa insumo |
| POST   | /api/movimentacoes | Registra movimentação (atualiza saldos) |
| GET    | /api/relatorio/pesquisa | Relatório consolidado de saldo |

Consulte `docs/` para a documentação funcional e técnica completas.
