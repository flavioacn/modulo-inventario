const fs=require("fs");
const h=require("./_helpers.js");
const {docx,H1,H2,H3,P,bullet,num,table,baseStyles,numbering,section,capa,TableOfContents,Paragraph,TextRun,PageBreak}=h;
const {Document,Packer,AlignmentType,BorderStyle,WidthType,ShadingType}=docx;

// bloco de código monoespaçado
function code(lines){
  return new Paragraph({
    spacing:{before:60,after:120},
    shading:{type:ShadingType.CLEAR,fill:"F1F3F5"},
    indent:{left:200,right:200},
    children:lines.flatMap((l,i)=>[...(i?[new TextRun({break:1})]:[]),new TextRun({text:l,font:"Consolas",size:18})]),
  });
}

const children=[];
capa("Documentação Técnica","Módulo de Inventário de Insumos",[
  ["Documento","Especificação Técnica"],
  ["Módulo","Inventário (Estoque de Insumos)"],
  ["Versão","1.0"],
  ["Data","23/06/2026"],
  ["Stack","Python · FastAPI · SQLAlchemy · PostgreSQL"],
  ["Público-alvo","Equipe de desenvolvimento e DBA"],
]).forEach(c=>children.push(c));

children.push(new Paragraph({heading:docx.HeadingLevel.HEADING_1,children:[new TextRun("Sumário")]}));
children.push(new TableOfContents("Sumário",{hyperlink:true,headingStyleRange:"1-2"}));
children.push(new Paragraph({children:[new PageBreak()]}));

// 1. Visão geral
children.push(H1("1. Visão geral da arquitetura"));
children.push(P("O módulo segue uma arquitetura em camadas, com separação clara de responsabilidades, facilitando a manutenção e a futura integração como serviço dentro de um sistema maior."));
children.push(table([2600,6760],[
  ["Camada","Responsabilidade"],
  ["Apresentação (web)","Templates Jinja2 + Bootstrap 5; telas de CRUD, movimentação e relatório (app/routers/web.py)."],
  ["API REST","Endpoints JSON para integração com outros módulos (app/routers/api.py)."],
  ["Regras de negócio","Validações e lógica de saldo/movimentação (app/crud.py)."],
  ["Validação/contratos","Schemas Pydantic de entrada e saída (app/schemas.py)."],
  ["Persistência","Modelos ORM SQLAlchemy e sessão de banco (app/models.py, app/database.py)."],
  ["Banco de dados","PostgreSQL (produção) / SQLite (testes locais)."],
]));
children.push(P("As camadas web e API compartilham a mesma camada de regras de negócio (crud.py), garantindo que a interface e os integradores externos apliquem exatamente as mesmas regras."));

// 2. Stack
children.push(H1("2. Stack tecnológica"));
children.push(table([3000,2400,3960],[
  ["Componente","Versão","Função"],
  ["Python","3.10+","Linguagem base."],
  ["FastAPI","0.111","Framework web/API."],
  ["Uvicorn","0.30","Servidor ASGI."],
  ["SQLAlchemy","2.0","ORM e acesso a dados."],
  ["psycopg2","2.9","Driver PostgreSQL."],
  ["Pydantic","2.7","Validação de dados/contratos."],
  ["Jinja2","3.1","Templates HTML."],
  ["Bootstrap","5.3","UI (via CDN)."],
  ["pytest","8.2","Testes automatizados."],
]));

// 3. Modelo de dados
children.push(H1("3. Modelo de dados"));
children.push(H2("3.1 Diagrama entidade-relacionamento (textual)"));
children.push(code([
  "categoria 1 ───< insumo",
  "insumo    1 ───< saldo_estoque >─── 1 local_estoque",
  "insumo    1 ───< movimentacao",
  "local_estoque 1 ───< movimentacao (origem)",
  "local_estoque 1 ───< movimentacao (destino)",
  "",
  "Cardinalidades:",
  "- Uma categoria possui muitos insumos.",
  "- Um insumo possui um saldo por local (saldo_estoque: UNIQUE insumo+local).",
  "- Um insumo possui muitas movimentações.",
  "- Cada movimentação referencia um local de origem e/ou destino.",
]));
children.push(H2("3.2 Dicionário de dados"));

children.push(H3("Tabela: categoria"));
children.push(table([2400,2100,4860],[
  ["Coluna","Tipo","Descrição"],
  ["id","BIGSERIAL PK","Identificador."],
  ["nome","VARCHAR(120) UNIQUE","Nome da categoria."],
  ["descricao","TEXT","Descrição opcional."],
  ["ativo","BOOLEAN","Indica se está ativa."],
  ["created_at","TIMESTAMPTZ","Data de criação."],
]));

children.push(H3("Tabela: local_estoque"));
children.push(table([2400,2100,4860],[
  ["Coluna","Tipo","Descrição"],
  ["id","BIGSERIAL PK","Identificador."],
  ["nome","VARCHAR(150) UNIQUE","Nome do local."],
  ["tipo","ENUM tipo_local","DEPOSITO ou CANTEIRO."],
  ["obra_codigo","VARCHAR(60)","Código da obra (integração com Projetos)."],
  ["endereco","VARCHAR(255)","Endereço do local."],
  ["responsavel","VARCHAR(150)","Responsável pelo local."],
  ["ativo","BOOLEAN","Indica se está ativo."],
  ["created_at","TIMESTAMPTZ","Data de criação."],
]));

children.push(H3("Tabela: insumo"));
children.push(table([2400,2100,4860],[
  ["Coluna","Tipo","Descrição"],
  ["id","BIGSERIAL PK","Identificador."],
  ["codigo","VARCHAR(60) UNIQUE","Código interno / SKU (RN01)."],
  ["descricao","VARCHAR(255)","Descrição do insumo."],
  ["categoria_id","BIGINT FK","Categoria (categoria.id)."],
  ["unidade_medida","VARCHAR(10)","UN, SC, M, M2, M3, KG, L, RL..."],
  ["preco_referencia","NUMERIC(14,2)","Preço unitário de referência."],
  ["estoque_minimo","NUMERIC(14,3)","Quantidade mínima de alerta."],
  ["observacao","TEXT","Observações."],
  ["ativo","BOOLEAN","Ativo/inativo (exclusão lógica)."],
  ["created_at / updated_at","TIMESTAMPTZ","Datas de criação/alteração."],
]));

children.push(H3("Tabela: saldo_estoque"));
children.push(table([2400,2100,4860],[
  ["Coluna","Tipo","Descrição"],
  ["id","BIGSERIAL PK","Identificador."],
  ["insumo_id","BIGINT FK","Insumo (insumo.id)."],
  ["local_id","BIGINT FK","Local (local_estoque.id)."],
  ["quantidade","NUMERIC(14,3)","Saldo atual (>= 0, RN03)."],
  ["updated_at","TIMESTAMPTZ","Última atualização."],
  ["(constraint)","UNIQUE(insumo_id, local_id)","Um saldo por insumo/local."],
]));

children.push(H3("Tabela: movimentacao (kardex)"));
children.push(table([2400,2100,4860],[
  ["Coluna","Tipo","Descrição"],
  ["id","BIGSERIAL PK","Identificador."],
  ["insumo_id","BIGINT FK","Insumo movimentado."],
  ["tipo","ENUM tipo_movimentacao","ENTRADA, SAIDA, TRANSFERENCIA, AJUSTE."],
  ["local_origem_id","BIGINT FK","Origem (saída/transferência)."],
  ["local_destino_id","BIGINT FK","Destino (entrada/transferência/ajuste)."],
  ["quantidade","NUMERIC(14,3)","Quantidade (> 0, RN06)."],
  ["data_movimentacao","TIMESTAMPTZ","Data/hora da operação."],
  ["documento","VARCHAR(120)","NF, requisição, ordem (integração)."],
  ["observacao / usuario","TEXT / VARCHAR","Observação e autor."],
]));

children.push(H2("3.3 Tipos enumerados"));
children.push(table([3000,6360],[
  ["Tipo","Valores"],
  ["tipo_local","DEPOSITO, CANTEIRO"],
  ["tipo_movimentacao","ENTRADA, SAIDA, TRANSFERENCIA, AJUSTE"],
]));
children.push(H2("3.4 View de apoio"));
children.push(P("A view vw_saldo_insumo consolida o saldo total por insumo (somando todos os locais), calcula o valor total (saldo × preço de referência) e o indicador 'abaixo do mínimo', simplificando a geração de relatórios e a consulta por outros módulos."));

// 4. Lógica de movimentação
children.push(H1("4. Lógica de movimentação e saldo"));
children.push(P("A função registrar_movimentacao (app/crud.py) concentra a regra de atualização de saldo. A operação é transacional: a movimentação e a atualização dos saldos são gravadas em uma única transação (RN07)."));
children.push(table([2600,6760],[
  ["Tipo","Comportamento sobre o saldo"],
  ["ENTRADA","Soma a quantidade ao saldo do local de destino."],
  ["SAIDA","Subtrai do saldo do local de origem (valida saldo suficiente — RN04)."],
  ["TRANSFERENCIA","Subtrai da origem e soma ao destino (origem ≠ destino)."],
  ["AJUSTE","Define o saldo do local de destino igual à quantidade informada (RN09)."],
]));
children.push(P("Saldos inexistentes são criados sob demanda com quantidade zero. Tentativas que violem as regras lançam a exceção RegraNegocioError, convertida em HTTP 400 na API e em mensagem na interface web."));

// 5. API
children.push(H1("5. API REST"));
children.push(P("A API é exposta sob o prefixo /api e documentada automaticamente em /docs (Swagger UI) e /redoc (OpenAPI)."));
children.push(table([1200,3300,4860],[
  ["Método","Rota","Descrição"],
  ["GET","/api/insumos","Lista/pesquisa insumos (busca, categoria_id)."],
  ["POST","/api/insumos","Cria insumo."],
  ["GET","/api/insumos/{id}","Consulta um insumo."],
  ["PUT","/api/insumos/{id}","Atualiza um insumo."],
  ["DELETE","/api/insumos/{id}","Exclui (ou inativa) um insumo."],
  ["GET","/api/categorias","Lista categorias."],
  ["POST","/api/categorias","Cria categoria."],
  ["GET","/api/locais","Lista locais."],
  ["POST","/api/locais","Cria local."],
  ["POST","/api/movimentacoes","Registra movimentação e atualiza saldos."],
  ["GET","/api/movimentacoes","Lista movimentações (filtro por insumo)."],
  ["GET","/api/relatorio/pesquisa","Relatório consolidado (busca, categoria, local, abaixo do mínimo)."],
  ["GET","/health","Verificação de saúde do serviço."],
]));
children.push(H2("5.1 Exemplo de chamada"));
children.push(code([
  "# Criar insumo",
  'curl -X POST http://localhost:8000/api/insumos \\',
  '  -H "Content-Type: application/json" \\',
  '  -d \'{"codigo":"CIM-001","descricao":"Cimento CP-II 50kg",',
  '       "unidade_medida":"SC","preco_referencia":32.50,"estoque_minimo":50}\'',
  "",
  "# Registrar entrada no depósito",
  'curl -X POST http://localhost:8000/api/movimentacoes \\',
  '  -H "Content-Type: application/json" \\',
  '  -d \'{"insumo_id":1,"tipo":"ENTRADA","local_destino_id":1,"quantidade":100}\'',
]));

// 6. Estrutura de pastas
children.push(H1("6. Estrutura do projeto"));
children.push(code([
  "inventario-construcao/",
  "├── app/",
  "│   ├── main.py        # aplicação FastAPI",
  "│   ├── config.py      # configurações (.env)",
  "│   ├── database.py    # engine/sessão SQLAlchemy",
  "│   ├── models.py      # modelos ORM",
  "│   ├── schemas.py     # schemas Pydantic",
  "│   ├── crud.py        # regras de negócio",
  "│   ├── routers/       # api.py (REST) + web.py (HTML)",
  "│   └── templates/     # telas Jinja2",
  "├── sql/               # schema.sql + seed.sql",
  "├── tests/             # testes pytest",
  "├── seed_demo.py       # dados de exemplo",
  "├── requirements.txt",
  "└── .env.example",
]));

// 7. Instalação
children.push(H1("7. Instalação e execução"));
children.push(H2("7.1 Ambiente local (SQLite, sem Postgres)"));
children.push(code([
  "python -m venv venv",
  "source venv/bin/activate     # Windows: venv\\Scripts\\activate",
  "pip install -r requirements.txt",
  "python seed_demo.py          # opcional: dados de exemplo",
  "uvicorn app.main:app --reload",
  "# abrir http://localhost:8000  e  /docs",
]));
children.push(H2("7.2 Produção com PostgreSQL"));
children.push(code([
  "createdb inventario",
  "psql -d inventario -f sql/schema.sql",
  "cp .env.example .env   # ajustar DATABASE_URL",
  "uvicorn app.main:app --host 0.0.0.0 --port 8000",
]));
children.push(P("Variável principal: DATABASE_URL no formato postgresql+psycopg2://usuario:senha@host:5432/inventario."));

// 8. Testes
children.push(H1("8. Testes automatizados"));
children.push(P("A suíte (tests/test_inventario.py) cobre o CRUD de insumo, unicidade de código, entrada/saída e cálculo de saldo, bloqueio de saída sem saldo, transferência entre locais e o filtro de itens abaixo do mínimo. Execução: pytest -q."));

// 9. Integração modular
children.push(H1("9. Estratégia de integração modular"));
children.push(P("O módulo foi desenhado para se integrar aos demais módulos do sistema de engenharia:"));
children.push(table([2600,6760],[
  ["Módulo","Ponto de integração"],
  ["Compras","Pedido de compra recebido gera uma ENTRADA no depósito; o campo 'documento' guarda o número do pedido/NF."],
  ["Financeiro","O valor de estoque (saldo × preço) e as entradas alimentam a valorização e o contas a pagar."],
  ["Projetos","O campo 'obra_codigo' do local associa o canteiro a uma obra; o consumo (saídas) permite o cruzamento físico × financeiro do cronograma."],
]));
children.push(P("Recomendações de evolução: adicionar autenticação/perfis (JWT), versionamento da API (/api/v1), migrações com Alembic, e publicação de eventos (ex.: 'saldo abaixo do mínimo') para os demais módulos."));

const doc=new Document({styles:baseStyles(),numbering:numbering(),
  features:{updateFields:true},sections:[section("Documentação Técnica — Inventário",children)]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync("Documentacao_Tecnica_Inventario.docx",b);console.log("OK tecnica");});
