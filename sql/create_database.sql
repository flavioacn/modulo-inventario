-- =====================================================================
-- Criação do banco de dados do Módulo de Inventário
-- Rode este script UMA VEZ, conectado ao banco "postgres" como superusuário.
--
-- Opção A (psql):
--   psql -U postgres -f sql/create_database.sql
--
-- Opção B (pgAdmin):
--   Abra o Query Tool conectado ao banco "postgres" e execute a linha abaixo.
-- =====================================================================

CREATE DATABASE scc_inventario
    WITH ENCODING = 'UTF8'
         TEMPLATE = template0
         LC_COLLATE = 'pt_BR.UTF-8'
         LC_CTYPE = 'pt_BR.UTF-8';

-- Se o seu PostgreSQL no Windows reclamar do LC_COLLATE acima,
-- use esta versão simplificada (apague o bloco acima e use só esta linha):
--   CREATE DATABASE scc_inventario WITH ENCODING = 'UTF8';
