# Rodar local usando o PostgreSQL

Pré-requisito: já ter rodado o `setup.bat` uma vez (ambiente `venv` criado) e ter o
PostgreSQL instalado e em execução.

## Passo a passo

### 1. Criar o banco de dados
Conecte no PostgreSQL como usuário `postgres` e execute o script `sql/create_database.sql`.

- **pgAdmin:** abra o *Query Tool* conectado ao banco `postgres` e rode o conteúdo do arquivo.
- **psql:**
  ```
  psql -U postgres -f sql/create_database.sql
  ```

> Se o Windows reclamar do `LC_COLLATE`, use a versão simplificada comentada dentro do
> próprio arquivo: `CREATE DATABASE scc_inventario WITH ENCODING = 'UTF8';`

### 2. Informar a senha
Abra o arquivo **`.env`** e troque `SUA_SENHA_AQUI` pela senha do usuário `postgres`:
```
DATABASE_URL=postgresql+psycopg2://postgres:MINHASENHA@localhost:5432/scc_inventario
```

### 3. Instalar o driver e criar as tabelas
Dê um duplo-clique em **`setup_postgres.bat`**.
Ele instala o driver do PostgreSQL e cria toda a estrutura (tabelas, tipos e a view de
saldo) já com dados de exemplo.

### 4. Iniciar o sistema
Dê um duplo-clique em **`run.bat`** e abra `http://localhost:8000`.

## Como alternar entre PostgreSQL e SQLite
É só editar a linha `DATABASE_URL` no `.env`:
- **PostgreSQL:** `postgresql+psycopg2://postgres:SENHA@localhost:5432/scc_inventario`
- **SQLite (local):** `sqlite:///./inventario.db`

## Problemas comuns
- **`password authentication failed`** → senha errada no `.env`.
- **`database "scc_inventario" does not exist`** → faltou o passo 1.
- **`could not connect to server`** → o serviço do PostgreSQL não está rodando.
- Erros ficam registrados em `setup_log.txt`.
