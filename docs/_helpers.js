const docx = require("docx");
const {
  Paragraph, TextRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  BorderStyle, WidthType, ShadingType, PageNumber, Header, Footer, TableOfContents,
  PageBreak, LevelFormat,
} = docx;

const BRAND = "1F4E79", BRAND2 = "2E75B6", HEADFILL = "D6E4F0", ZEBRA = "F2F6FB";
const CW = 9360; // content width US Letter

function H1(t){return new Paragraph({heading:HeadingLevel.HEADING_1,children:[new TextRun(t)]});}
function H2(t){return new Paragraph({heading:HeadingLevel.HEADING_2,children:[new TextRun(t)]});}
function H3(t){return new Paragraph({heading:HeadingLevel.HEADING_3,children:[new TextRun(t)]});}
function P(t,opts={}){return new Paragraph({spacing:{after:120},children:[new TextRun({text:t,...opts})]});}
function bullet(t){return new Paragraph({numbering:{reference:"b",level:0},spacing:{after:60},children:[new TextRun(t)]});}
function num(t){return new Paragraph({numbering:{reference:"n",level:0},spacing:{after:60},children:[new TextRun(t)]});}

function cell(text,{w,fill,bold,head,align}={}){
  const border={style:BorderStyle.SINGLE,size:1,color:"BBBBBB"};
  return new TableCell({
    borders:{top:border,bottom:border,left:border,right:border},
    width:{size:w,type:WidthType.DXA},
    shading:fill?{fill,type:ShadingType.CLEAR}:undefined,
    margins:{top:60,bottom:60,left:110,right:110},
    children:[new Paragraph({alignment:align||AlignmentType.LEFT,
      children:[new TextRun({text:String(text),bold:bold||head,color:head?"FFFFFF":"000000",size:20})]})],
  });
}
// rows: array of arrays; widths sums to CW; first row header
function table(widths,rows){
  const trs=rows.map((r,i)=>new TableRow({
    tableHeader:i===0,
    children:r.map((c,j)=>cell(c,{w:widths[j],head:i===0,fill:i===0?BRAND2:(i%2===0?ZEBRA:undefined)})),
  }));
  return new Table({width:{size:CW,type:WidthType.DXA},columnWidths:widths,rows:trs});
}

function baseStyles(){
  return {
    default:{document:{run:{font:"Calibri",size:22}}},
    paragraphStyles:[
      {id:"Title",name:"Title",basedOn:"Normal",next:"Normal",
       run:{size:48,bold:true,color:BRAND,font:"Calibri"},paragraph:{spacing:{after:120}}},
      {id:"Heading1",name:"Heading 1",basedOn:"Normal",next:"Normal",quickFormat:true,
       run:{size:30,bold:true,color:BRAND,font:"Calibri"},
       paragraph:{spacing:{before:300,after:140},outlineLevel:0,
         border:{bottom:{style:BorderStyle.SINGLE,size:6,color:BRAND2,space:2}}}},
      {id:"Heading2",name:"Heading 2",basedOn:"Normal",next:"Normal",quickFormat:true,
       run:{size:25,bold:true,color:BRAND2,font:"Calibri"},paragraph:{spacing:{before:220,after:100},outlineLevel:1}},
      {id:"Heading3",name:"Heading 3",basedOn:"Normal",next:"Normal",quickFormat:true,
       run:{size:22,bold:true,color:"333333",font:"Calibri"},paragraph:{spacing:{before:160,after:80},outlineLevel:2}},
    ],
  };
}
function numbering(){
  return {config:[
    {reference:"b",levels:[{level:0,format:LevelFormat.BULLET,text:"•",alignment:AlignmentType.LEFT,
      style:{paragraph:{indent:{left:560,hanging:280}}}}]},
    {reference:"n",levels:[{level:0,format:LevelFormat.DECIMAL,text:"%1.",alignment:AlignmentType.LEFT,
      style:{paragraph:{indent:{left:560,hanging:280}}}}]},
  ]};
}
function section(title, children){
  return {
    properties:{page:{size:{width:12240,height:15840},margin:{top:1440,right:1440,bottom:1440,left:1440}}},
    headers:{default:new Header({children:[new Paragraph({alignment:AlignmentType.RIGHT,
      border:{bottom:{style:BorderStyle.SINGLE,size:4,color:"CCCCCC",space:2}},
      children:[new TextRun({text:title,color:"888888",size:16})]})]})},
    footers:{default:new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,
      children:[new TextRun({text:"Página ",size:16,color:"888888"}),
        new TextRun({children:[PageNumber.CURRENT],size:16,color:"888888"}),
        new TextRun({text:" de ",size:16,color:"888888"}),
        new TextRun({children:[PageNumber.TOTAL_PAGES],size:16,color:"888888"})]})]})},
    children,
  };
}
function capa(titulo, subtitulo, meta){
  return [
    new Paragraph({spacing:{before:1800,after:0},children:[new TextRun({text:"Sistema de Inventário",size:28,color:BRAND2,bold:true})]}),
    new Paragraph({spacing:{after:0},children:[new TextRun({text:"Construção Civil",size:28,color:"888888"})]}),
    new Paragraph({spacing:{before:1200,after:120},children:[new TextRun({text:titulo,size:56,bold:true,color:BRAND})]}),
    new Paragraph({spacing:{after:1400},children:[new TextRun({text:subtitulo,size:26,color:"555555"})]}),
    table([3120,6240], meta),
    new Paragraph({children:[new PageBreak()]}),
  ];
}
module.exports={docx,H1,H2,H3,P,bullet,num,table,baseStyles,numbering,section,capa,
  TableOfContents,Paragraph,TextRun,PageBreak,AlignmentType,CW};
