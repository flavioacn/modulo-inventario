const fs=require("fs");
const h=require("./_helpers.js");
const {docx,H1,H2,H3,P,bullet,num,table,baseStyles,numbering,section,capa,TableOfContents,Paragraph,TextRun,PageBreak}=h;
const {Document,Packer}=docx;

const children=[];
capa("Documentação Funcional","Módulo de Inventário de Insumos",[
  ["Documento","Especificação Funcional"],
  ["Módulo","Inventário (Estoque de Insumos)"],
  ["Versão","1.2"],
  ["Data","26/06/2026"],
  ["Status","Aprovado para desenvolvimento"],
  ["Público-alvo","Gestores, almoxarifes, engenheiros, equipe de TI"],
]).forEach(c=>children.push(c));

children.push(new Paragraph({heading:docx.HeadingLevel.HEADING_1,children:[new TextRun("Sumário")]}));
children.push(new TableOfContents("Sumário",{hyperlink:true,headingStyleRange:"1-2"}));
children.push(new Paragraph({children:[new PageBreak()]}));

children.push(H1("1. Objetivo"));
children.push(P("Este documento descreve, do ponto de vista funcional, o módulo de Inventário do sistema de gestão para empresa de engenharia/construção civil. O módulo tem por finalidade controlar os insumos de construção — o que se encontra disponível no depósito central como estoque e o que está alocado em cada canteiro de obra — permitindo o cadastro, edição, exclusão e consulta de insumos (CRUD), o registro de movimentações de estoque e a geração de relatórios de pesquisa de insumos."));
children.push(P("O módulo foi concebido para operar de forma autônoma, mas projetado para, futuramente, integrar-se aos demais módulos do sistema (Compras, Financeiro e Projetos de Engenharia), servindo como fonte única de verdade sobre a posição de estoque dos insumos."));

children.push(H1("2. Escopo"));
children.push(H2("2.1 Funcionalidades incluídas"));
[ "Cadastro, edição, exclusão e consulta (CRUD) de insumos de construção civil.",
  "Cadastro de categorias de insumos e de locais de estoque (depósito e canteiros).",
  "Controle de saldo de cada insumo por local de armazenamento.",
  "Registro de movimentações: entrada, saída, transferência entre locais e ajuste de inventário.",
  "Relatório de pesquisa de insumos com filtros (texto, categoria, local e abaixo do mínimo) e saldo consolidado.",
  "Impressão do relatório de pesquisa em layout próprio para papel/PDF.",
  "Exportação de insumos para planilha Excel (.xlsx) no layout padrão de cadastro.",
  "Importação de insumos a partir de planilha Excel, criando novos e atualizando existentes (com relatório por linha).",
  "Painel (dashboard) com indicadores e alerta de itens abaixo do estoque mínimo.",
  "API REST para consumo por outros sistemas/módulos.",
].forEach(t=>children.push(bullet(t)));
children.push(H2("2.2 Fora do escopo desta versão"));
[ "Controle de compras, cotações e fornecedores (módulo Compras).",
  "Contas a pagar e fluxo financeiro (módulo Financeiro).",
  "Cronograma físico-financeiro de obras (módulo Projetos).",
  "Autenticação e gestão de usuários/perfis (previsto para evolução).",
].forEach(t=>children.push(bullet(t)));
children.push(H2("2.3 Visão de integração futura"));
children.push(P("Embora fora do escopo de implementação atual, o modelo de dados e a API foram desenhados prevendo o cruzamento de dados com: pedidos de compra (origem das entradas de estoque), contas a pagar (valorização do estoque) e cronograma de projeto (consumo de insumos por obra/canteiro)."));

children.push(H1("3. Glossário e definições"));
children.push(table([2600,6760],[
  ["Termo","Definição"],
  ["Insumo","Material ou item utilizado na obra (cimento, areia, aço, fios, EPI, etc.)."],
  ["Depósito","Local central de armazenamento de estoque, não vinculado a uma obra específica."],
  ["Canteiro","Local de uma obra onde os insumos são consumidos; vinculado a um código de obra."],
  ["Saldo","Quantidade disponível de um insumo em um local específico."],
  ["Movimentação","Operação que altera o saldo: entrada, saída, transferência ou ajuste."],
  ["Estoque mínimo","Quantidade de referência abaixo da qual o insumo é sinalizado para reposição."],
  ["Unidade de medida","Forma de medir o insumo (UN, SC, M, M², M³, KG, L, RL, etc.)."],
]));

children.push(H1("4. Atores e perfis"));
children.push(table([2600,3200,3560],[
  ["Ator","Descrição","Principais atividades"],
  ["Almoxarife","Responsável pelo depósito.","Cadastra insumos, registra entradas/saídas, faz ajustes de inventário."],
  ["Engenheiro / Encarregado","Responsável pela obra.","Consulta saldo do canteiro, solicita transferências, acompanha consumo."],
  ["Gestor","Visão gerencial.","Consulta e imprime relatórios, valor de estoque e itens abaixo do mínimo."],
  ["Sistema externo / Módulo","Outros módulos integrados.","Consome a API para registrar entradas (compras) e ler saldos."],
]));
children.push(P("Observação: nesta versão não há controle de acesso por perfil; todos os usuários acessam todas as telas. A separação por perfil está prevista para versão futura.",{italics:true}));

children.push(H1("5. Regras de negócio"));
children.push(table([1400,7960],[
  ["Código","Regra"],
  ["RN01","O código do insumo é único em todo o sistema; não pode haver dois insumos com o mesmo código."],
  ["RN02","Todo insumo possui obrigatoriamente código, descrição e unidade de medida."],
  ["RN03","O saldo de um insumo em um local nunca pode ser negativo."],
  ["RN04","Uma SAÍDA ou TRANSFERÊNCIA só é permitida se houver saldo suficiente no local de origem."],
  ["RN05","ENTRADA exige local de destino; SAÍDA exige local de origem; TRANSFERÊNCIA exige origem e destino distintos; AJUSTE exige local de destino."],
  ["RN06","A quantidade de qualquer movimentação deve ser maior que zero."],
  ["RN07","Toda movimentação atualiza automaticamente o(s) saldo(s) do(s) local(is) envolvido(s), de forma atômica (tudo ou nada)."],
  ["RN08","Um insumo com movimentações registradas não é excluído fisicamente; é inativado (exclusão lógica) para preservar o histórico."],
  ["RN09","O AJUSTE define o saldo do local de destino igual à quantidade informada (acerto de inventário físico)."],
  ["RN10","Um insumo é considerado 'abaixo do mínimo' quando o saldo total (todos os locais) for menor que o estoque mínimo cadastrado."],
  ["RN11","O valor de estoque de um insumo é calculado como saldo × preço de referência."],
]));

children.push(H1("6. Requisitos funcionais"));
children.push(table([1400,7960],[
  ["Código","Requisito"],
  ["RF01","Permitir cadastrar um novo insumo informando código, descrição, categoria, unidade, preço de referência, estoque mínimo e observação."],
  ["RF02","Permitir editar os dados de um insumo existente (exceto o código, que é imutável)."],
  ["RF03","Permitir excluir um insumo; havendo histórico, o sistema o inativa em vez de apagar."],
  ["RF04","Permitir consultar e pesquisar insumos por código ou descrição e filtrar por categoria."],
  ["RF05","Permitir cadastrar categorias e locais de estoque (depósito/canteiro)."],
  ["RF06","Permitir registrar movimentações de entrada, saída, transferência e ajuste."],
  ["RF07","Atualizar e exibir o saldo de cada insumo por local."],
  ["RF08","Gerar relatório de pesquisa com saldo consolidado, valor e indicação de itens abaixo do mínimo."],
  ["RF09","Filtrar o relatório por texto, categoria, local e somente itens abaixo do mínimo."],
  ["RF10","Apresentar painel com total de insumos, locais, valor total em estoque e itens abaixo do mínimo."],
  ["RF11","Disponibilizar API REST para todas as operações de CRUD, movimentação e relatório."],
  ["RF12","Permitir imprimir o relatório de pesquisa por meio de um botão 'Imprimir', gerando um documento limpo (sem menu e sem os campos de filtro) com cabeçalho contendo o título, a data/hora de emissão e os filtros aplicados."],
  ["RF13","Permitir exportar os insumos para uma planilha Excel (.xlsx) no layout padrão de cadastro, permitindo edição externa e reimportação."],
  ["RF14","Permitir importar insumos a partir de uma planilha Excel: identifica cada insumo pelo código (cria se novo, atualiza se existente), cria categorias inexistentes e apresenta um relatório de resultado por linha (criado, atualizado ou erro)."],
]));

children.push(H1("7. Casos de uso"));
const uc=(cod,nome,ator,pre,fluxo,pos)=>{
  children.push(H3(`${cod} — ${nome}`));
  children.push(P("Ator principal: "+ator,{bold:true}));
  children.push(P("Pré-condições: "+pre));
  children.push(P("Fluxo principal:",{bold:true}));
  fluxo.forEach(f=>children.push(num(f)));
  children.push(P("Pós-condição: "+pos,{italics:true}));
};
uc("UC01","Cadastrar insumo","Almoxarife","O usuário acessa a tela de insumos.",
  ["O usuário seleciona 'Novo insumo'.","Informa código, descrição, unidade e demais dados.",
   "O sistema valida a unicidade do código (RN01) e os campos obrigatórios (RN02).",
   "O sistema grava o insumo e retorna à lista."],
  "Insumo cadastrado e disponível para movimentação.");
uc("UC02","Editar / excluir insumo","Almoxarife","Existe ao menos um insumo cadastrado.",
  ["O usuário localiza o insumo na lista.","Para editar, altera os dados e salva.",
   "Para excluir, confirma a ação; se houver histórico, o sistema inativa o insumo (RN08)."],
  "Insumo atualizado ou inativado, preservando o histórico.");
uc("UC03","Registrar movimentação","Almoxarife / Engenheiro","Insumo e locais cadastrados.",
  ["O usuário seleciona o insumo, o tipo de movimentação e os locais.","Informa a quantidade.",
   "O sistema valida saldo e regras (RN03–RN06).","O sistema grava a movimentação e atualiza os saldos (RN07)."],
  "Saldos dos locais atualizados e movimentação registrada no histórico.");
uc("UC04","Consultar / pesquisar / imprimir insumos (relatório)","Gestor","Insumos cadastrados.",
  ["O usuário acessa o relatório de pesquisa.","Aplica filtros por texto, categoria, local ou 'abaixo do mínimo'.",
   "O sistema calcula saldo consolidado e valor.","O sistema exibe os resultados, destacando itens abaixo do mínimo (RN10).",
   "Opcionalmente, o usuário clica em 'Imprimir' para gerar uma versão em papel/PDF do relatório, já com os filtros aplicados no cabeçalho."],
  "Relatório exibido (e, se solicitado, impresso) conforme os filtros aplicados.");
uc("UC05","Importar / exportar insumos (Excel)","Almoxarife","Acesso à tela de insumos.",
  ["O usuário baixa o modelo de planilha (ou exporta os insumos atuais).",
   "Preenche/edita os dados no Excel e salva o arquivo (.xlsx).",
   "Na tela de importação, envia a planilha.",
   "O sistema valida cada linha, cria/atualiza os insumos pelo código (RN01) e cria categorias novas.",
   "O sistema exibe o relatório com a quantidade de criados, atualizados e erros, e o detalhe por linha."],
  "Insumos criados/atualizados em lote, com relatório de resultado.");

children.push(H1("8. Requisitos não funcionais"));
children.push(table([2600,6760],[
  ["Categoria","Requisito"],
  ["Tecnologia","Backend em Python (FastAPI) e banco de dados PostgreSQL."],
  ["Usabilidade","Interface web responsiva, em português, acessível por navegador."],
  ["Impressão","Relatório com layout próprio para impressão, sem dependências externas (impressão pelo navegador)."],
  ["Integridade","Movimentações e saldos atualizados de forma transacional (atômica)."],
  ["Integrabilidade","API REST documentada (OpenAPI/Swagger) para consumo por outros módulos."],
  ["Manutenibilidade","Código em camadas (modelos, regras, API, interface) e testes automatizados."],
  ["Portabilidade","Execução local (SQLite) para testes e PostgreSQL em produção sem alterar o código."],
  ["Auditabilidade","Histórico completo de movimentações (kardex) preservado."],
]));

children.push(H1("9. Telas do sistema"));
children.push(table([2600,6760],[
  ["Tela","Função"],
  ["Painel","Indicadores gerais e lista de itens abaixo do estoque mínimo."],
  ["Insumos","Listagem, busca, filtros e ações de novo/editar/excluir, além de exportar e importar via Excel."],
  ["Cadastro de insumo","Formulário de criação/edição e visão de saldo por local."],
  ["Movimentações","Lançamento de entrada/saída/transferência/ajuste e histórico."],
  ["Locais","Cadastro e listagem de depósitos e canteiros."],
  ["Categorias","Cadastro e listagem de categorias de insumos."],
  ["Relatório de pesquisa","Consulta consolidada com filtros (texto, categoria, local, abaixo do mínimo) e botão 'Imprimir' para gerar versão em papel/PDF."],
  ["Importar insumos","Envio de planilha Excel, com download do modelo e relatório de importação por linha."],
]));

const doc=new Document({styles:baseStyles(),numbering:numbering(),
  features:{updateFields:true},sections:[section("Documentação Funcional — Inventário",children)]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync("Documentacao_Funcional_Inventario.docx",b);console.log("OK funcional");});
