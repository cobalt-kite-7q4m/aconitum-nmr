from pathlib import Path
import sys, re, json, subprocess, html as html_lib
from concurrent.futures import ThreadPoolExecutor
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'谱图文本提取'/'分析工具包'))
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether, PageBreak, CondPageBreak, Flowable
from reportlab.platypus.tableofcontents import TableOfContents
from PIL import Image as PILImage, ImageOps, ImageDraw, ImageFont
from pypdf import PdfReader
import reportlab.platypus.paragraph as pm
import reportlab.lib.textsplit as tm

OUT=ROOT/'内部复习本'/'v001'
MD=OUT/'解谱内部复习本_从碳氢谱到六环结构_v001.md'
PDF=MD.with_suffix('.pdf')
HTML=OUT/'打开复习本.html'
assert not PDF.exists() and not HTML.exists()
QA=OUT/'_制作核验'/('排版检查_'+(sys.argv[1] if len(sys.argv)>1 else '01'));QA.mkdir(exist_ok=True)
pm.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
tm.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
for name,file in {'Song':'simsun.ttc','Hei':'simhei.ttf','Times':'times.ttf','Times-Bold':'timesbd.ttf','Times-Italic':'timesi.ttf','Times-BoldItalic':'timesbi.ttf'}.items():
    pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file,subfontIndex=0))
for family in ['Song','Hei']:
    pdfmetrics.registerFontFamily(family,normal=family,bold=family,italic=family,boldItalic=family)
pdfmetrics.registerFontFamily('Times',normal='Times',bold='Times-Bold',italic='Times-Italic',boldItalic='Times-BoldItalic')
W,H=A4;MARGIN=49;WIDTH=W-2*MARGIN
NAVY=colors.HexColor('#284b60');GRAY=colors.HexColor('#627784');PALE=colors.HexColor('#edf3f6')
styles={
 'body':ParagraphStyle('body',fontName='Song',fontSize=11.2,leading=19.5,spaceAfter=10.5,firstLineIndent=22.4,wordWrap='CJK',alignment=TA_JUSTIFY,allowWidows=0,allowOrphans=0),
 'chapter':ParagraphStyle('chapter',fontName='Hei',fontSize=17,leading=27,spaceAfter=21,textColor=NAVY,keepWithNext=True,wordWrap='CJK'),
 'subhead':ParagraphStyle('subhead',fontName='Hei',fontSize=12.3,leading=21,spaceBefore=13,spaceAfter=11,textColor=NAVY,keepWithNext=True,wordWrap='CJK'),
 'caption':ParagraphStyle('caption',fontName='Song',fontSize=9.3,leading=14.8,spaceAfter=12,textColor=GRAY,wordWrap='CJK',allowWidows=0,allowOrphans=0),
 'cell':ParagraphStyle('cell',fontName='Song',fontSize=9.2,leading=14,wordWrap='CJK'),
 'th':ParagraphStyle('th',fontName='Hei',fontSize=9.2,leading=14,wordWrap='CJK',textColor=NAVY),
 'toc':ParagraphStyle('toc',fontName='Times',fontSize=11.1,leading=22,spaceBefore=0,leftIndent=0,rightIndent=28,wordWrap='CJK'),
 'coverLabel':ParagraphStyle('coverLabel',fontName='Hei',fontSize=14,leading=23,textColor=GRAY),
 'coverTitle':ParagraphStyle('coverTitle',fontName='Hei',fontSize=29,leading=44,textColor=NAVY),
 'coverSub':ParagraphStyle('coverSub',fontName='Song',fontSize=14,leading=25,textColor=GRAY),
 'coverBody':ParagraphStyle('coverBody',fontName='Song',fontSize=12,leading=23,wordWrap='CJK',textColor=NAVY),
}
latin=re.compile(r'[\x20-\x7e\u0370-\u03ff\u00b0-\u00bf\u00c5\u00e5\u00d7\u00f7\u2070-\u209f\u212b\u2190-\u21ff]+')
def rich(value,bold=False):
    value=escape(value.replace('−','-').replace('–','-').replace('—','-'))
    for a,b in [('C24H35NO5','C<sub>24</sub>H<sub>35</sub>NO<sub>5</sub>'),('C4H8O2','C<sub>4</sub>H<sub>8</sub>O<sub>2</sub>'),('CHCl3','CHCl<sub>3</sub>'),('CH2','CH<sub>2</sub>'),('CH3','CH<sub>3</sub>')]:value=value.replace(a,b)
    value=re.sub(r'(?<![A-Za-z0-9])13C','<super>13</super>C',value)
    value=re.sub(r'(?<![A-Za-z0-9])1H(?=\s*(?:NMR|谱))','<super>1</super>H',value)
    value=value.replace('δC','δ<sub>C</sub>').replace('δH','δ<sub>H</sub>')
    parts=re.split(r'(<[^>]*>)',value)
    font='Times-Bold' if bold else 'Times'
    return ''.join(p if p.startswith('<') else latin.sub(lambda m:f'<font name="{font}">'+m.group(0)+'</font>',p) for p in parts)

class CoverLine(Flowable):
    def __init__(self):super().__init__();self.width=WIDTH;self.height=5
    def draw(self):
        self.canv.setStrokeColor(NAVY);self.canv.setLineWidth(2);self.canv.line(0,2,WIDTH*.19,2)

class BookDoc(BaseDocTemplate):
    def beforeDocument(self):self.chapterName='';self.chapterCounter=0
    def afterFlowable(self,f):
        if isinstance(f,Paragraph) and f.style.name=='chapter':
            self.chapterCounter+=1
            key='chapter-'+str(self.chapterCounter)
            self.canv.bookmarkPage(key);self.canv.addOutlineEntry(f.getPlainText(),key,level=0,closed=False)
            self.chapterName=f.getPlainText()
            self.notify('TOCEntry',(0,'<font name="Song">'+f.text+'</font>',self.page,key))

def decor(canvas,doc):
    canvas.saveState()
    if doc.page>1:
        canvas.setFillColor(GRAY);canvas.setFont('Song',8)
        canvas.drawString(MARGIN,H-24,'解谱内部复习本')
        canvas.drawRightString(W-MARGIN,H-24,'从碳氢谱到六环结构')
        canvas.setStrokeColor(colors.HexColor('#d5dfe5'));canvas.setLineWidth(.4);canvas.line(MARGIN,H-31,W-MARGIN,H-31)
        canvas.setFont('Times',9);canvas.drawCentredString(W/2,23,str(doc.page))
    canvas.restoreState()

story=[Spacer(1,62),Paragraph('内部复习本',styles['coverLabel']),Spacer(1,18),CoverLine(),Spacer(1,30),
       Paragraph('从碳氢谱<br/>到六环结构',styles['coverTitle']),Spacer(1,19),
       Paragraph('以本题为例，把每一步判断完整拆开。',styles['coverSub']),Spacer(1,44),
       Paragraph('从几乎不会解谱开始，先学会读位置、面积和裂分，再用碳类型、直接相关、氢链和长程路径，把二十四个碳逐步接到同一个结构中。',styles['coverBody']),Spacer(1,27)]
cover_cells=[[Paragraph(rich('24个碳'),styles['coverSub']),Paragraph(rich('32个碳上氢'),styles['coverSub']),Paragraph(rich('6个独立环'),styles['coverSub'])]]
cover_table=Table(cover_cells,colWidths=[WIDTH/3]*3)
cover_table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('TOPPADDING',(0,0),(-1,-1),16),('BOTTOMPADDING',(0,0),(-1,-1),13),('LEFTPADDING',(0,0),(-1,-1),13)]))
story+=[cover_table,Spacer(1,49),Paragraph(rich('以定稿v030为基础，另存复习版v001。'),styles['coverLabel']),Paragraph(rich('2026-10-18'),styles['coverSub']),PageBreak(),Paragraph('阅读目录',styles['chapter'])]
# The TOC heading does not enter the TOC; it is a separate visual heading.
story[-1].style=ParagraphStyle('tocHeading',parent=styles['chapter'])
toc=TableOfContents();toc.levelStyles=[styles['toc']];toc.dotsMinLevel=0
toc.tableStyle=TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)])
story+=[Paragraph('第一遍先读前九章，学会从碳氢谱建立片段；第二遍逐键跟完骨架组装；第三遍合上正文做练习，再用两个模拟小分子检查方法能否迁移。',styles['body']),Spacer(1,10),toc,PageBreak()]

text=MD.read_text(encoding='utf-8');lines=text.splitlines();i=0;figures=[];tables=0;chapters=[];web=[]
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('# '):i+=1;continue
    if line=='一份围绕本题展开的内部解谱复习本':i+=1;continue
    if line.startswith('## '):
        title=line[3:];chapters.append(title)
        if len(chapters)>1:story.extend([CondPageBreak(260),Spacer(1,16)])
        story.append(Paragraph(rich(title,True),styles['chapter']))
        web.append(f'<h2 id="chapter-{len(chapters)}">{html_lib.escape(title)}</h2>');i+=1;continue
    if line.startswith('### '):
        story.append(Paragraph(rich(line[4:],True),styles['subhead']));web.append('<h3>'+html_lib.escape(line[4:])+'</h3>');i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            row=[s.strip() for s in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?',s) for s in row):rows.append(row)
            i+=1
        n=len(rows[0]);header=rows[0][0]
        if n==5 and header=='标签':widths=[26,54,95,132,WIDTH-307]
        elif n==5 and header=='编号与碳标签':widths=[67,52,54,160,WIDTH-333]
        elif n==5:widths=[91,69,108,103,WIDTH-371]
        elif n==3 and header.startswith('积分'):widths=[112,80,WIDTH-192]
        elif n==3 and header=='记号':widths=[66,97,WIDTH-163]
        elif n==3 and header.startswith('完成'):widths=[80,177,WIDTH-257]
        else:widths=[88,159,WIDTH-247]
        assert len(widths)==n and all(w>40 for w in widths[1:])
        cells=[[Paragraph(rich(s,j==0),styles['th'] if j==0 else styles['cell']) for s in row] for j,row in enumerate(rows)]
        table=Table(cells,colWidths=widths,repeatRows=1,hAlign='CENTER',splitByRow=1,rowSplitRange=(3,-3) if len(rows)>12 else None)
        table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),PALE),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.75,NAVY),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#d3dde3'))]))
        block=[Spacer(1,4),table,Spacer(1,13)]
        if len(rows)<=12:story.append(KeepTogether(block))
        else:story.extend(block)
        tables+=1
        web.append('<div class="table-wrap"><table>'+''.join('<tr>'+''.join(('<th>' if j==0 else '<td>')+html_lib.escape(s)+('</th>' if j==0 else '</td>') for s in row)+'</tr>' for j,row in enumerate(rows))+'</table></div>');continue
    match=re.fullmatch(r'!\[([^]]*)\]\(([^)]+)\)',line)
    if match:
        path=OUT/match[2];assert path.exists();i+=1
        while i<len(lines) and not lines[i].strip():i+=1
        caption=lines[i].strip();assert re.match(r'^图\d+\s',caption),caption
        with PILImage.open(path) as im:iw,ih=im.size
        dw=WIDTH;dh=dw*ih/iw
        maxheight=375 if path.name.startswith('教学') else 405
        if dh>maxheight:dh=maxheight;dw=dh*iw/ih
        image=Image(str(path),width=dw,height=dh,hAlign='CENTER')
        story.append(KeepTogether([Spacer(1,5),image,Spacer(1,7),Paragraph(rich(caption),styles['caption'])]))
        figures.append({'number':len(figures)+1,'file':match[2],'width':iw,'height':ih,'displayPoints':[dw,dh]})
        web.append(f'<figure><img src="{html_lib.escape(match[2])}" alt="{html_lib.escape(match[1])}" loading="lazy"><figcaption>{html_lib.escape(caption)}</figcaption></figure>');i+=1;continue
    parts=[]
    while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','![')):
        parts.append(lines[i].strip());i+=1
    paragraph=''.join(parts);story.append(Paragraph(rich(paragraph),styles['body']));web.append('<p>'+html_lib.escape(paragraph)+'</p>')

doc=BookDoc(str(PDF),pagesize=A4,topMargin=49,bottomMargin=43,leftMargin=MARGIN,rightMargin=MARGIN,title='从碳氢谱到六环结构：内部复习本',author='')
doc.addPageTemplates(PageTemplate(id='book',frames=[Frame(MARGIN,43,WIDTH,H-92,id='main',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=decor))
doc.multiBuild(story)
reader=PdfReader(PDF);texts=[p.extract_text() or '' for p in reader.pages];alltext='\n'.join(texts)
assert len(chapters)==18,(len(chapters),chapters)
assert len(figures)==len(re.findall(r'^!\[',text,re.M))
assert len(reader.pages)>40
for n in range(1,len(figures)+1):assert re.search(r'图\s*'+str(n)+r'\s',alltext),n
for n in range(1,19):assert f'练习{n}' in alltext
assert '{{' not in alltext
assert all('�' not in t and '\x00' not in t for t in texts)
font_counts={};latin_wrong=[]
for num,page in enumerate(reader.pages):
    def visitor(value,cm,tm,fontdict,size):
        if not fontdict:return
        name=str(fontdict.get('/BaseFont',''));font_counts[name]=font_counts.get(name,0)+len(value)
        if re.search('[A-Za-z0-9]',value) and 'Times' not in name:latin_wrong.append({'page':num+1,'font':name,'text':value})
    page.extract_text(visitor_text=visitor)
# Cover/body text is also routed through the same mixed-script font rule.
assert not latin_wrong,latin_wrong[:3]
index='<nav><h2>阅读目录</h2>'+''.join(f'<a href="#chapter-{j}">{html_lib.escape(title)}</a>' for j,title in enumerate(chapters,1))+'</nav>'
style='''body{margin:0;background:#f2f5f7;color:#253f50;font-family:"Times New Roman","SimSun",serif;font-size:18px;line-height:1.95}main{max-width:960px;padding:38px 54px 70px;margin:24px auto;background:white;border-radius:9px}h1,h2,h3{font-family:"Times New Roman","SimHei",sans-serif;color:#284b60;line-height:1.6}h1{font-size:34px;margin-bottom:8px}h2{font-size:26px;margin-top:65px;scroll-margin-top:30px}h3{font-size:20px;margin-top:32px}p{text-indent:2em;margin:15px 0}nav{border-top:2px solid #8eacbc;border-bottom:1px solid #d1dfe7;padding:20px 0 25px;margin-top:34px}nav h2{margin:0 0 12px}nav a{display:block;text-decoration:none;color:#416a80;padding:3px 0}.meta{color:#708491;text-indent:0}figure{margin:30px 0}figure img{width:100%;max-height:780px;object-fit:contain}figcaption{font-size:15px;line-height:1.8;color:#5c7483;margin-top:12px}.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.7;margin:24px 0}th,td{vertical-align:top;text-align:left;padding:10px;border-bottom:1px solid #d5e0e6}th{background:#edf3f6;font-family:"Times New Roman","SimHei",sans-serif}.top-link{position:fixed;bottom:20px;right:25px;color:#416a80;background:#edf3f6;border-radius:6px;padding:6px 13px;text-decoration:none}@media(max-width:700px){main{padding:22px;margin:0}h1{font-size:28px}h2{font-size:23px}body{font-size:17px}}@media print{main{max-width:none;margin:0;padding:0}.top-link,nav{display:none}h2{page-break-before:always}figure{break-inside:avoid}}'''
HTML.write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>从碳氢谱到六环结构：内部复习本</title><style>'+style+'</style></head><body id="top"><main><h1>从碳氢谱到六环结构</h1><p class="meta">内部复习本 v001 · 2026-10-18 · 基于定稿 v030</p>'+index+''.join(web)+'</main><a class="top-link" href="#top">回到目录</a></body></html>',encoding='utf-8')

render=QA/'逐页预览';render.mkdir()
exe=r'./.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe'
def render_range(bounds):
    first,last=bounds
    subprocess.run([exe,'-png','-r','105','-f',str(first),'-l',str(last),str(PDF),str(render/'page')],capture_output=True,check=True)
ranges=[(n,min(n+19,len(reader.pages))) for n in range(1,len(reader.pages)+1,20)]
with ThreadPoolExecutor(max_workers=3) as executor:list(executor.map(render_range,ranges))
pngs=sorted(render.glob('page-*.png'));assert len(pngs)==len(reader.pages)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
contacts=[]
for batch in range(0,len(pngs),9):
    thumbW,thumbH=330,467
    sheet=PILImage.new('RGB',(3*(thumbW+18)+18,3*(thumbH+43)+18),'#e8edf1');draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(pngs[batch:batch+9]):
        with PILImage.open(p) as im:thumb=ImageOps.contain(im,(thumbW,thumbH))
        xx=18+(j%3)*(thumbW+18);yy=18+(j//3)*(thumbH+43)
        sheet.paste(thumb,(xx+(thumbW-thumb.width)//2,yy));draw.text((xx+8,yy+thumbH+6),'第 '+str(batch+j+1)+' 页',font=font,fill='#284b60')
    target=QA/('总览_'+str(batch//9+1).zfill(2)+'.png');sheet.save(target);contacts.append(str(target))
record={'PDF':str(PDF),'HTML':str(HTML),'pages':len(reader.pages),'chapters':chapters,'figures':figures,'tables':tables,'fonts':font_counts,'LatinOutsideTimes':latin_wrong,'pageText':[{'page':i+1,'characters':len(t),'text':t} for i,t in enumerate(texts)],'contactSheets':contacts}
(QA/'排版与文字核验.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in record.items() if k not in ['chapters','figures','pageText','contactSheets']},ensure_ascii=True))
