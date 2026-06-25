"""Diagnostico de conexao com o PostgreSQL.

Verifica, em ordem:
  1) se o driver psycopg2 esta instalado;
  2) se o servidor PostgreSQL responde e a senha esta correta;
  3) se o banco (DB_NAME) existe;
  4) se as tabelas ja foram criadas.
Gera mensagens claras apontando a correcao de cada problema.
"""
import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

host = os.getenv("DB_HOST", "localhost")
port = os.getenv("DB_PORT", "5432")
name = os.getenv("DB_NAME", "scc_inventario")
user = os.getenv("DB_USER", "postgres")
pwd = os.getenv("DB_PASSWORD", "")

print("=== Diagnostico PostgreSQL ===")
print(f"host={host}  port={port}  banco={name}  usuario={user}  "
      f"senha={'(definida)' if pwd else '(VAZIA!)'}")

# 1) driver
try:
    import psycopg2
    print(f"[OK]  Driver psycopg2 instalado (versao {psycopg2.__version__.split()[0]})")
except Exception as e:
    print(f"[ERRO] psycopg2 NAO instalado: {e}")
    print("       -> Solucao: rode setup_postgres.bat (instala o driver).")
    sys.exit(0)

# 2) servidor + autenticacao (conecta no banco 'postgres')
try:
    conn = psycopg2.connect(host=host, port=port, user=user, password=pwd,
                            dbname="postgres", connect_timeout=5)
    print("[OK]  Servidor respondeu e a senha foi aceita.")
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
    existe = cur.fetchone() is not None
    if existe:
        print(f"[OK]  O banco '{name}' existe.")
    else:
        print(f"[ERRO] O banco '{name}' NAO existe.")
        print("       -> Solucao: rode sql/create_database.sql (cria o banco).")
    conn.close()
    if not existe:
        sys.exit(0)
except psycopg2.OperationalError as e:
    msg = str(e).strip()
    print(f"[ERRO] Nao conectou ao servidor: {msg}")
    low = msg.lower()
    if "password authentication" in low:
        print("       -> Solucao: senha incorreta. Ajuste DB_PASSWORD no arquivo .env.")
    elif "could not connect" in low or "refused" in low or "could not translate" in low:
        print("       -> Solucao: o servico do PostgreSQL pode estar parado, "
              "ou host/porta errados no .env.")
    else:
        print("       -> Verifique host, porta, usuario e senha no arquivo .env.")
    sys.exit(0)

# 3) conecta no banco do app e checa tabelas
try:
    conn = psycopg2.connect(host=host, port=port, user=user, password=pwd,
                            dbname=name, connect_timeout=5)
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = 'public'")
    n = cur.fetchone()[0]
    if n > 0:
        print(f"[OK]  Conectou em '{name}'. Tabelas criadas: {n}.")
        print("      Tudo certo! Rode run.bat e abra http://localhost:8000")
    else:
        print(f"[ERRO] Banco '{name}' vazio (sem tabelas).")
        print("       -> Solucao: rode setup_postgres.bat (cria as tabelas).")
    conn.close()
except Exception as e:
    print(f"[ERRO] Falha ao acessar o banco '{name}': {str(e).strip()}")

print("=== Fim do diagnostico ===")
