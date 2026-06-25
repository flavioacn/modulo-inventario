# Prompt para o módulo Code do Claude

> Copie todo o conteúdo abaixo (a partir de "Você é um engenheiro...") e cole no
> Claude Code. Ele descreve o sistema completo para que o Claude gere/evolua o código.

---

Você é um engenheiro de software sênior em Python. Construa (ou evolua) um **módulo de
inventário de insumos para construção civil**, autônomo, mas projetado para futuramente
integrar-se a outros módulos (Compras, Financeiro e Projetos de Engenharia) de um sistema
maior. Priorize código limpo, em camadas, com testes.

## Objetivo de negócio
Controlar os insumos de obra: o que está disponível no **depósito** (estoque central) e o
que está em cada **canteiro de obra**. O sistema deve oferecer CRUD de insumos, controle de
saldo por local, movimentações de estoque e um relatório de pesquisa de insumos.

## Stack obrigatória
- Python 3.10+ e **FastAPI**
- **SQLAlchemy 2.0** (ORM)
- **PostgreSQL** em produção; permitir **SQLite** automático para testes locais
  (selecionar pela variável de ambiente `DATABASE_URL`)
- **Jinja2 + Bootstrap 5** para a interface web
- **Pydantic 2** para validação/contratos
- **pytest** para testes

## Arquitetura (camadas)
```
app/
  main.py        # cria o app FastAPI, monta routers e StaticFiles, cria tabelas
  config.py      # lê DATABASE_URL/APP_NAME do ambiente (.env via python-dotenv)
  database.py    # engine, SessionLocal, Base, dependency get_db()
  models.py      # modelos ORM
  schemas.py     # schemas Pydantic
  crud.py        # TODAS as regras de negócio (web e API usam esta camada)
  routers/
    api.py       # API REST JSON sob prefixo /api
    web.py       # páginas HTML (Jinja2)
  templates/     # base.html + telas
sql/schema.sql   # schema PostgreSQL (DDL) + view de saldo
tests/           # pytest
```

## Modelo de dados (multi-local com saldo por local)
Crie as tabelas:

1. **categoria**: id, nome (único), descricao, ativo, created_at.
2. **local_estoque**: id, nome (único), tipo (`DEPOSITO`|`CANTEIRO`), obra_codigo,
   endereco, responsavel, ativo, created_at.
3. **insumo**: id, codigo (único), descricao, categoria_id (FK), unidade_medida
   (UN/PC/M/M2/M3/KG/SC/L/RL/CX), preco_referencia NUMERIC(14,2), estoque_minimo
   NUMERIC(14,3), observacao, ativo, created_at, updated_at.
4. **saldo_estoque**: id, insumo_id (FK), local_id (FK), quantidade NUMERIC(14,3),
   updated_at. Constraint UNIQUE(insumo_id, local_id) e CHECK quantidade >= 0.
5. **movimentacao** (kardex): id, insumo_id (FK), tipo
   (`ENTRADA`|`SAIDA`|`TRANSFERENCIA`|`AJUSTE`), local_origem_id (FK), local_destino_id
   (FK), quantidade NUMERIC(14,3) CHECK > 0, data_movimentacao, documento, observacao,
   usuario, created_at.

Crie também a view **vw_saldo_insumo** que consolida o saldo total por insumo (soma de
todos os locais), o valor total (saldo × preco_referencia) e a flag `abaixo_minimo`.

> Dica de portabilidade: para os PKs use `BigInteger().with_variant(Integer, "sqlite")`
> para que o autoincremento funcione tanto no PostgreSQL quanto no SQLite.

## Regras de negócio (implementar em crud.py)
- **RN01** Código do insumo é único.
- **RN02** Código, descrição e unidade são obrigatórios.
- **RN03** Saldo por local nunca pode ficar negativo.
- **RN04** SAÍDA/TRANSFERÊNCIA exigem saldo suficiente na origem.
- **RN05** ENTRADA exige destino; SAÍDA exige origem; TRANSFERÊNCIA exige origem≠destino;
  AJUSTE exige destino.
- **RN06** Quantidade de movimentação > 0.
- **RN07** Movimentação e atualização de saldos ocorrem na **mesma transação** (atômica).
- **RN08** Excluir insumo com histórico faz **exclusão lógica** (ativo=False), preservando
  o kardex; sem histórico, pode excluir fisicamente.
- **RN09** AJUSTE define o saldo do destino igual à quantidade informada.
- **RN10** "Abaixo do mínimo" = saldo total < estoque_minimo.
- **RN11** Valor de estoque = saldo × preco_referencia.

Crie uma exceção `RegraNegocioError`; na API converta para HTTP 400 e na web exiba mensagem.

Lógica de `registrar_movimentacao`:
- ENTRADA: soma no destino.
- SAIDA: valida e subtrai da origem.
- TRANSFERENCIA: subtrai da origem e soma no destino.
- AJUSTE: define saldo do destino = quantidade.
Saldos inexistentes são criados sob demanda com quantidade 0.

## API REST (prefixo /api, documentada em /docs)
- `GET/POST /api/insumos`, `GET/PUT/DELETE /api/insumos/{id}` (filtros: busca, categoria_id)
- `GET/POST /api/categorias`
- `GET/POST /api/locais`
- `POST/GET /api/movimentacoes` (GET filtra por insumo_id)
- `GET /api/relatorio/pesquisa` (filtros: busca, categoria_id, local_id, apenas_abaixo_minimo)
- `GET /health`

## Interface web (Jinja2 + Bootstrap)
Telas: Painel (indicadores + itens abaixo do mínimo), Insumos (lista/busca/filtro + CRUD),
Formulário de insumo (com saldo por local), Movimentações (lançamento + histórico),
Locais, Categorias e Relatório de pesquisa (filtros + destaque para abaixo do mínimo).
Use POST-redirect-GET (status 303) após gravações; idioma português; tabelas responsivas.

## Relatório de pesquisa
Retorna, por insumo: código, descrição, categoria, unidade, estoque_minimo, saldo_total,
valor_total e abaixo_minimo. Quando `local_id` for informado, o saldo deve considerar apenas
aquele local. Inclua total de itens e valor total geral.

## Testes (pytest)
Cubra: CRUD de insumo, unicidade de código, entrada/saída e cálculo de saldo, bloqueio de
saída sem saldo, transferência entre locais e filtro "abaixo do mínimo". Use SQLite para os
testes (aponte `DATABASE_URL` para um arquivo temporário, ex.: `/tmp/test.db`).

## Extras
- `requirements.txt`, `.env.example` (com exemplo de `DATABASE_URL` Postgres e nota sobre
  SQLite), `seed_demo.py` (popula categorias, locais, insumos e algumas movimentações),
  `README.md` com instruções de execução local e com PostgreSQL.

## Integração futura (deixe preparado, não implemente agora)
- O campo `documento` da movimentação guardará o nº do pedido de compra / NF (módulo Compras).
- O campo `obra_codigo` do local associa o canteiro a uma obra (módulo Projetos), permitindo
  o cruzamento físico × financeiro.
- O valor de estoque alimentará a valorização e o contas a pagar (módulo Financeiro).
Sugira (em comentários/README) evoluções: autenticação JWT com perfis, versionamento da API
(`/api/v1`), migrações com Alembic e publicação de eventos (ex.: "saldo abaixo do mínimo").

## Critérios de aceite
1. `pip install -r requirements.txt && uvicorn app.main:app --reload` sobe sem erros.
2. `/docs` lista todos os endpoints; CRUD e movimentação funcionam via API e via web.
3. As movimentações atualizam corretamente os saldos por local.
4. O relatório destaca itens abaixo do mínimo e calcula o valor total.
5. `pytest -q` passa em todos os testes.

Gere todos os arquivos, explique brevemente as decisões e finalize rodando os testes.
