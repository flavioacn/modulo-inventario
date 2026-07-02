# CLAUDE.md — Guia do projeto para o Claude Code

Este arquivo orienta o Claude (e qualquer dev) a continuar a evolução deste sistema.
Leia-o por completo antes de alterar código. Mantenha-o atualizado a cada mudança relevante.

## 1. O que é o sistema

Módulo de **Inventário de insumos para construção civil**. Controla o que existe no
**depósito** (estoque central) e em cada **canteiro de obra**, com CRUD de insumos,
movimentações de estoque, relatório de pesquisa (imprimível) e importação/exportação
via Excel. É um **módulo autônomo** (banco de dados próprio, roda sozinho), mas também
pode ser **montado dentro do hub `scc-core`** (`../scc-core`), que concentra login e
controle de acesso por perfil para este e os futuros módulos (Compras, Financeiro,
Projetos). Ver §2 e §6 para os detalhes de como o encaixe funciona.

Empresa: prestação de serviço para engenharia. Preferências do desenvolvedor: **Python**
e **PostgreSQL** (aberto a sugestões). Idioma do produto e da documentação: **português (BR)**.

## 2. Stack e arquitetura

- Python 3.10+ · **FastAPI** · **SQLAlchemy 2.0** · **Pydantic 2** · **Jinja2 + Bootstrap 5**
- **PostgreSQL** em produção; **SQLite** automático para testes/local
- **openpyxl** para import/export Excel · **pytest** para testes

Arquitetura em camadas (as telas web e a API compartilham a MESMA camada de regras).
O pacote Python chama-se **`inventario`** (não `app`) — isso é proposital: o hub
`scc-core` importa módulos como pacotes Python no mesmo processo, então cada módulo
precisa de um nome único para não colidir com o de outro módulo montado junto.

```
inventario/
  main.py        # ponto de entrada STANDALONE: cria o FastAPI app, StaticFiles, create_all
  config.py      # _build_database_url() + MODULE_PREFIX (ver §6)
  database.py    # engine, SessionLocal, Base, get_db()
  models.py      # ORM. PK portável: BigInteger().with_variant(Integer,"sqlite")
  schemas.py     # Pydantic (entrada/saída)
  crud.py        # TODAS as regras de negócio (web e API chamam aqui)
  excel_io.py    # geração/leitura de planilha Excel (modelo, exportação, importação)
  routers/
    api.py       # API REST JSON sob "{MODULE_PREFIX}/api"
    web.py       # páginas HTML (Jinja2), sob "{MODULE_PREFIX}"
  templates/     # base.html (CSS de impressão), insumos/, relatorios/, etc.
sql/             # schema.sql, seed.sql, create_database.sql
tests/           # test_inventario.py (pytest, SQLite em pasta temporária do SO)
docs/            # Documentação funcional/técnica (.docx) + geradores .js (Node + docx)
pyproject.toml   # empacota o pacote `inventario` para instalação editável pelo hub
```

Caminhos de `templates/` e `static/` são resolvidos via `Path(__file__)` (não
dependem do cwd do processo) — necessário porque, quando montado pelo hub, o cwd é
o do hub, não o desta pasta.

## 3. Modelo de dados (multi-local com saldo por local)

Tabelas: `categoria`, `local_estoque` (tipo DEPOSITO|CANTEIRO, com `obra_codigo`),
`insumo` (código único, categoria_id, unidade, preço, estoque_minimo, ativo),
`saldo_estoque` (UNIQUE insumo+local, quantidade >= 0), `movimentacao` (kardex:
ENTRADA/SAIDA/TRANSFERENCIA/AJUSTE). View `vw_saldo_insumo` consolida saldo/valor/abaixo_minimo.

Enums no Postgres são nativos (schema.sql); no ORM são `String` por portabilidade — a
inserção de string em coluna enum nativa funciona via parâmetro.

## 4. Regras de negócio (implementadas em crud.py)

- RN01 Código do insumo é único. · RN02 Código, descrição e unidade obrigatórios.
- RN03 Saldo por local nunca negativo. · RN04 Saída/Transferência exigem saldo na origem.
- RN05 ENTRADA→destino; SAIDA→origem; TRANSFERENCIA→origem≠destino; AJUSTE→destino.
- RN06 Quantidade da movimentação > 0. · RN07 Movimentação + saldos na MESMA transação.
- RN08 Excluir insumo com histórico = inativa (exclusão lógica); sem histórico, apaga.
- RN09 AJUSTE define o saldo do destino = quantidade informada.
- RN10 "Abaixo do mínimo" = saldo total < estoque_minimo. · RN11 Valor = saldo × preço.

Erros de regra usam a exceção `RegraNegocioError` (crud.py): vira HTTP 400 na API e
mensagem na web. A função `registrar_movimentacao` concentra a lógica de saldo.

## 5. Funcionalidades já entregues

- CRUD de insumos, categorias e locais; movimentações; painel com alerta de mínimo.
- **Relatório de pesquisa** (/relatorio) com filtros: texto, categoria, local, abaixo do
  mínimo. Botão **Imprimir** (window.print) + CSS `@media print` em `base.html`
  (classes `.no-print` escondem menu/filtros; `.print-only` mostram cabeçalho com
  app_name, data/hora e filtros aplicados).
- **Import/Export Excel** (inventario/excel_io.py): rotas `/insumos/modelo`, `/insumos/exportar`,
  `/insumos/importar` (GET form + POST). Importação faz **upsert por código** (cria/atualiza),
  **cria categorias** inexistentes, valida por linha em **savepoint (begin_nested)** e
  retorna resumo (criados/atualizados/erros + detalhe por linha). Layout único de planilha
  (aba "Insumos" + aba "Instruções"), serve para exportar→editar→reimportar.
- **API REST** sob /api (CRUD, movimentações, relatório), documentada em /docs.

## 6. Configuração (.env) — IMPORTANTE

`config.py::_build_database_url()` resolve nesta ordem:
1. `DATABASE_URL` se definido (use para SQLite ou casos avançados);
2. Campos separados **`DB_HOST/DB_PORT/DB_NAME/DB_USER/DB_PASSWORD`** — a senha é
   codificada com `urllib.parse.quote_plus` (caracteres como `@ : /` funcionam SEM
   precisar codificar à mão). **Este é o motivo de existirem os campos DB_*:** a senha
   do usuário começa com `@`, que quebrava a URL.
3. Senão, SQLite local: `sqlite:///./inventario.db`.

O arquivo `.env` **NÃO é versionado** (está no .gitignore, contém a senha). Existe
`.env.example` como modelo. `config.py` carrega esse `.env` com **`dotenv_values()`
para um dict LOCAL** (caminho explícito via `Path(__file__)`), e NUNCA com
`load_dotenv()` (que escreve em `os.environ`, global ao processo). Isso é
proposital e corrige um bug real: sob `uvicorn --reload` no Windows, o processo
**supervisor** do reload importa o app (para descobrir quais arquivos observar) e
depois **spawna o worker real como filho, que herda o `os.environ` do
supervisor**. Se o `.env` deste módulo fosse carregado com `load_dotenv()` (escrevendo
em `os.environ`), essa escrita feita durante a importação-de-inspeção do
supervisor vazava para o worker — e, pior, para QUALQUER outro módulo/hub que
rodasse no mesmo processo depois, fazendo o hub enxergar o banco do módulo por
engano. Usar um dict local (não `os.environ`) elimina esse vazamento por completo.
Não troque `_get(...)`/`dotenv_values` de volta para `os.getenv(...)`/`load_dotenv()`.

**`MODULE_PREFIX`** (env var, padrão `""`): prefixo sob o qual as rotas deste módulo
respondem. Vazio quando roda standalone (rotas em `/insumos`, `/locais`, etc.). O hub
`scc-core` define `MODULE_PREFIX=/inventario` (via `os.environ`, antes de importar o
pacote) para montar as mesmas rotas em `/inventario/insumos`, `/inventario/locais`
etc. Isso é o que faz `APIRouter(prefix=settings.MODULE_PREFIX, ...)` em `web.py`/
`api.py`, o global de template `prefixo` (usado em todos os `href`/`action`) e os
`RedirectResponse` funcionarem nos dois cenários sem duplicar código.

## 7. Como rodar, testar e configurar

```bash
# Local (SQLite), Linux/Mac:
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_demo.py                  # dados de exemplo (opcional)
uvicorn inventario.main:app --reload # http://localhost:8000  e  /docs

# Testes:
pytest -q                      # usa SQLite em pasta temporária do SO (portável)

# PostgreSQL:
#  1) psql -U postgres -f sql/create_database.sql   (cria banco scc_inventario)
#  2) preencher DB_PASSWORD no .env
#  3) pip install -r requirements-postgres.txt && python init_postgres.py
#  4) uvicorn inventario.main:app --reload
```

Scripts Windows (duplo-clique): `setup.bat` (venv+deps+testes), `run.bat` (servidor),
`setup_postgres.bat` (driver+tabelas), `diagnostico.bat` (checa conexão → `diag_log.txt`),
`abrir_no_vscode.bat`, `push_github.bat`.

**Rodando dentro do hub** (`../scc-core`): não use este `run.bat` — o hub instala
este módulo em modo editável (`pip install -e .`, ver `pyproject.toml`) e sobe tudo
junto com `uvicorn hub.main:app`. Ver `../scc-core/CLAUDE.md`.

## 8. Convenções

- Idioma pt-BR em código de domínio, mensagens e templates.
- Toda regra de negócio fica em `crud.py` (não duplicar em web.py/api.py).
- Numéricos: `Decimal`. Parse de número PT-BR: `excel_io.to_decimal` (vírgula decimal).
- Jinja2: usar a assinatura **nova** `templates.TemplateResponse(request, "arquivo.html", {...})`
  (a assinatura antiga quebra em versões novas de Starlette — bug "unhashable dict").
- Dependências com faixa (`>=`) para ter wheels em Python 3.10–3.13. Driver Postgres é
  opcional (requirements-postgres.txt) para não quebrar o setup local.
- **Sempre que alterar funcionalidade, atualizar as documentações** em `docs/` (ver §10).

## 9. Fluxo de trabalho (git)

- Branch atual: `master`. Repositório alvo: `flavioacn/modulo-inventario` (privado).
- Antes de commitar: rodar `pytest -q` e garantir que `.env` está ignorado
  (`git check-ignore .env` deve listar o arquivo).
- Push: `push_github.bat` ou `git push -u origin master`.

## 10. Documentação (docx)

Os Word em `docs/` são **gerados** por `gen_funcional.js` e `gen_tecnica.js` (helpers em
`_helpers.js`), usando Node + a lib `docx`:

```bash
cd docs && npm install docx
node gen_funcional.js && node gen_tecnica.js
```

Ao adicionar/alterar funcionalidade, edite o gerador correspondente (RF, casos de uso,
telas, seções técnicas) e regenere. Versão atual da documentação: **1.2**.

## 11. Roadmap / próximos passos sugeridos

- ~~Autenticação e perfis~~ — feito no hub `../scc-core` (login central, perfis e
  acesso por módulo administráveis; este módulo só define `MODULE_PREFIX`, ver §6).
- Versionamento da API (`/api/v1`) e migrações com **Alembic** (hoje usa create_all).
- Testes de API/web com TestClient (hoje os testes cobrem a camada crud).
- Integração: Compras (ENTRADA a partir de pedido/NF no campo `documento`),
  Financeiro (valorização do estoque), Projetos (consumo por `obra_codigo`).
- Eventos/notificações de "saldo abaixo do mínimo".

## 12. Armadilhas conhecidas

- Senha com caractere especial no `.env`: use os campos `DB_*` (não a URL crua).
- `psycopg2-binary` precisa de versão com wheel para o seu Python (>=2.9.10 no 3.13);
  por isso o driver é opcional e fica em requirements-postgres.txt.
- Não usar a assinatura antiga de `TemplateResponse` (ver §8).
- Não trocar `dotenv_values(...)` (dict local) por `load_dotenv()` (escreve em
  `os.environ`, global) em `config.py` — quebra especificamente sob
  `uvicorn --reload` no Windows quando rodando embutido no hub (ver §6).

## 13. Primeiros comandos no Claude Code (cole ao abrir o projeto)

Ao iniciar o Claude Code nesta pasta (`claude`), estes prompts ajudam a retomar:

1. "Leia o CLAUDE.md e me dê um resumo do projeto, do modelo de dados e das regras
   de negócio. Depois confirme como rodar o servidor e os testes."
2. "Verifique o ambiente: se não houver venv, crie-o e instale requirements.txt.
   Em seguida rode `pytest -q` e me mostre o resultado."
3. "Suba o servidor com `uvicorn inventario.main:app --reload` e confirme que /docs abre."

Sugestões de evolução (escolha uma por vez; ver Roadmap §11):
- "Troque o create_all por migrações com Alembic, sem quebrar o setup local."
- "Adicione testes de API/web com TestClient para as principais rotas."
- "Prepare a integração com Compras: endpoint que registra ENTRADA a partir de um
   pedido/NF, gravando o número no campo `documento`."

Regras de trabalho (siga sempre):
- Rode `pytest -q` antes de cada commit; garanta que `git check-ignore .env` lista o `.env`.
- A cada mudança de funcionalidade, atualize `docs/` (regenere os .docx) e este `CLAUDE.md`.
- Toda regra de negócio vai em `crud.py`; use `Decimal` para números.
