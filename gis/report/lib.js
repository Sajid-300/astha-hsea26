const fs=require('fs');
const D=require('docx');
const {Document,Packer,Paragraph,TextRun,HeadingLevel,AlignmentType,Table,TableRow,TableCell,WidthType,ShadingType,ImageRun,LevelFormat,Footer,PageNumber}=D;
const FONT='Times New Roman', BODY=22, W=9638;
const TITLE='Astha';
function runs(t,o={}){const out=[]; String(t).split(/(\*\*[^*]+\*\*)/).forEach(s=>{if(!s)return; if(s.startsWith('**')) out.push(new TextRun({text:s.slice(2,-2),bold:true,size:o.size,italics:o.it})); else out.push(new TextRun({text:s,size:o.size,italics:o.it,color:o.color}));}); return out;}
const p=(t,o={})=>new Paragraph({spacing:{after:o.after??110,line:276},alignment:o.align??AlignmentType.JUSTIFIED,keepNext:o.keepNext,children:runs(t,o)});
const h1=t=>new Paragraph({heading:HeadingLevel.HEADING_1,children:[new TextRun(t)]});
const h2=t=>new Paragraph({heading:HeadingLevel.HEADING_2,children:[new TextRun(t)]});
const b=t=>new Paragraph({numbering:{reference:'bul',level:0},alignment:AlignmentType.JUSTIFIED,spacing:{after:50,line:276},children:runs(t)});
const n=(t,ref='num')=>new Paragraph({numbering:{reference:ref,level:0},alignment:AlignmentType.JUSTIFIED,spacing:{after:50,line:276},children:runs(t)});
const sp=(a=80)=>new Paragraph({spacing:{after:a},children:[]});
function table(rows,widths,o={}){const tw=widths.reduce((a,c)=>a+c,0);
  return new Table({width:{size:tw,type:WidthType.DXA},columnWidths:widths,rows:rows.map((r,i)=>new TableRow({tableHeader:i==0,cantSplit:true,children:r.map((c,j)=>new TableCell({width:{size:widths[j],type:WidthType.DXA},
    shading:i==0?{type:ShadingType.CLEAR,fill:'1F3B57',color:'auto'}:(i%2==0?{type:ShadingType.CLEAR,fill:'F2F4F6',color:'auto'}:undefined),margins:{top:45,bottom:45,left:80,right:80},
    children:[new Paragraph({spacing:{after:0,line:250},children:i==0?[new TextRun({text:String(c),bold:true,color:'FFFFFF',size:22})]:runs(String(c),{size:22})})]}))}))});}
function fig(path,dims,cap,wcm=15){const w=Math.round(wcm/2.54*96), h=Math.round(w*dims[1]/dims[0]);
  return [new Paragraph({alignment:AlignmentType.CENTER,keepNext:true,spacing:{before:100,after:40},children:[new ImageRun({type:'png',data:fs.readFileSync(path),transformation:{width:w,height:h}})]}),
          new Paragraph({alignment:AlignmentType.CENTER,spacing:{after:140},children:[new TextRun({text:cap,italics:true,size:22,color:'52514E'})]})];}
function make(children,footerText,out,headTitle=true){
  const head=new Paragraph({spacing:{after:160},children:[new TextRun({text:'HOLCIM STRUCTURAL EXCELLENCE AWARDS 2026  |  Application HSEA26-3N2AH3'+(headTitle?'  |  Project title: '+TITLE:''),bold:true,size:22})]});
  const footer=new Footer({children:[new Paragraph({alignment:AlignmentType.RIGHT,children:[new TextRun({text:'HSEA26  |  HSEA26-3N2AH3  |  '+footerText+'   page ',size:22}),new TextRun({children:[PageNumber.CURRENT],size:22})]})]});
  const numCfg=ref=>({reference:ref,levels:[{level:0,format:LevelFormat.DECIMAL,text:'%1.',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:500,hanging:340}}}}]});
  const doc=new Document({creator:'HSEA26-3N2AH3',title:footerText,
   styles:{default:{document:{run:{font:FONT,size:BODY}}},paragraphStyles:[
    {id:'Heading1',name:'Heading 1',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:FONT,size:36,bold:true},paragraph:{spacing:{before:0,after:140},keepNext:true,outlineLevel:0}},
    {id:'Heading2',name:'Heading 2',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:FONT,size:28,bold:true},paragraph:{spacing:{before:240,after:100},keepNext:true,outlineLevel:1}}]},
   numbering:{config:[{reference:'bul',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:500,hanging:280}}}}]},numCfg('num'),numCfg('num2'),numCfg('num3')]},
   sections:[{properties:{page:{size:{width:11906,height:16838},margin:{top:964,bottom:964,left:1134,right:1134}}},children:[head,...children]}]});
  return Packer.toBuffer(doc).then(buf=>{fs.writeFileSync(out,buf);console.log('written',out)});}
module.exports={p,h1,h2,b,n,sp,table,fig,make,W,TITLE,fs};
const pngDims=f=>{const b=fs.readFileSync(f); return [b.readUInt32BE(16),b.readUInt32BE(20)];};
function figp(path,cap,wcm=15){return fig(path,pngDims(path),cap,wcm);}
module.exports.figp=figp; module.exports.D=D; module.exports.runs=runs;
