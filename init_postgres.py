"""Inicializa o banco PostgreSQL a partir dos scripts SQL do projeto.

Aplica sql/schema.sql (tipos enum, tabelas, indices e a view de saldo) e,
em seguida, sql/seed.sql (dados de exemplo). Use depois de criar o banco
'scc_inventario' e de configurar o DATABASE_URL no arquivo .env.

Uso:  venv\\Scripts\\python.exe init_postgres.py
"""
import pathlib
import sys

from sqlalchemy import create_engine

from inventario.config import get_settings

settings = get_settings()
url = settings.DATABASE_URL

if url.startswith("sqlite"):
    print("ERRO: o DATABASE_URL ainda aponta para SQLite.")
    print("Edite o arquivo .env e configure a conexao do PostgreSQL antes de rodar.")
    sys.exit(1)

base = pathlib.Path(__file__).parent / "sql"
schema_sql = (base / "schema.sql").read_text(encoding="utf-8")
seed_sql = (base / "seed.sql").read_text(encoding="utf-8")

print(f"Conectando em: {url.split('@')[-1]}")
try:
    engine = create_engine(url)
    raw = engine.raw_connection()
except Exception as e:
    print("ERRO ao conectar no PostgreSQL:", e)
    print("Verifique se o banco foi criado (sql/create_database.sql) e a senha no .env.")
    sys.exit(1)

try:
    cur = raw.cursor()
    print("Aplicando estrutura (schema.sql)...")
    cur.execute(schema_sql)
    print("Inserindo dados de exemplo (seed.sql)...")
    cur.execute(seed_sql)
    raw.commit()
    print("\nBanco PostgreSQL inicializado com sucesso!")
    print("Agora rode run.bat (ou: venv\\Scripts\\python.exe -m uvicorn inventario.main:app --reload)")
except Exception as e:
    raw.rollback()
    print("ERRO ao inicializar o banco:", e)
    sys.exit(1)
finally:
    raw.close()
