from pathlib import Path
import sys,re,json,subprocess
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v027'
sys.path.insert(0,str(DATA/'分析工具包'))
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,KeepTogether
from PIL import Image as PILImage
from pypdf import PdfReader
import reportlab.platypus.paragraph as paragraph_module
import reportlab.lib.textsplit as textsplit_module
paragraph_module.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
textsplit_module.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
fontfiles={'Song':'simsun.ttc','Hei':'simhei.ttf','Times':'times.ttf','Times-Bold':'timesbd.ttf','Times-Italic':'timesi.ttf','Times-BoldItalic':'timesbi.ttf'}
for name,file in fontfiles.items():pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file,subfontIndex=0))
pdfmetrics.registerFontFamily('Times',normal='Times',bold='Times-Bold',italic='Times-Italic',boldItalic='Times-BoldItalic')
pdfmetrics.registerFontFamily('Song',normal='Song',bold='Song',italic='Song',boldItalic='Song')
pdfmetrics.registerFontFamily('Hei',normal='Hei',bold='Hei',italic='Hei',boldItalic='Hei')
W,H=A4;MARGIN=43;WIDTH=W-2*MARGIN
styles={
 'body':ParagraphStyle('body',fontName='Song',fontSize=11,leading=19,spaceAfter=10,allowWidows=0,allowOrphans=0,wordWrap='CJK',firstLineIndent=22,alignment=TA_JUSTIFY),
 'title':ParagraphStyle('title',fontName='Hei',fontSize=20,leading=30,spaceAfter=18),
 'section':ParagraphStyle('section',fontName='Hei',fontSize=14,leading=23,spaceBefore=14,spaceAfter=11,keepWithNext=True),
 'caption':ParagraphStyle('caption',fontName='Song',fontSize=9.5,leading=14.5,spaceAfter=12,wordWrap='CJK',textColor=colors.HexColor('#3d4b55')),
 'table':ParagraphStyle('table',fontName='Song',fontSize=9,leading=13.5,wordWrap='CJK'),
 'th':ParagraphStyle('th',fontName='Hei',fontSize=9,leading=13.5,wordWrap='CJK'),
}
latin=re.compile(r'[\x20-\x7e\u0370-\u03ff\u00b0-\u00bf\u00c5\u00e5\u00d7\u00f7\u2070-\u209f\u212b\u2190-\u21ff]+')
def rich(value,bold=False):
    value=escape(value.replace('−','-').replace('——','，').replace('–','-').replace('—','-'))
    value=value.replace('cm⁻¹','cm<super>-1</super>')
    for before,after in [('C24H35NO5','C<sub>24</sub>H<sub>35</sub>NO<sub>5</sub>'),('C22H33N','C<sub>22</sub>H<sub>33</sub>N'),('CHCl3','CHCl<sub>3</sub>'),('CH2','CH<sub>2</sub>'),('CH3','CH<sub>3</sub>')]:value=value.replace(before,after)
    value=re.sub(r'(?<![A-Za-z0-9])13C','<super>13</super>C',value)
    value=re.sub(r'(?<![A-Za-z0-9])1H(?=\s*(?:NMR|谱|、))','<super>1</super>H',value)
    value=value.replace('δC','δ<sub>C</sub>').replace('δH','δ<sub>H</sub>')
    parts=re.split(r'(<[^>]*>)',value);font='Times-Bold' if bold else 'Times'
    return ''.join(p if p.startswith('<') else latin.sub(lambda m:'<font name="'+font+'">'+m.group(0)+'</font>',p) for p in parts)

md=OUT/'解谱作业_论文叙述与环系比较稿_v027.md';PDF=OUT/'解谱作业_论文叙述与环系比较稿_v027.pdf';assert not PDF.exists()
lines=md.read_text(encoding='utf-8').splitlines();story=[];i=0;images=[];table_count=0
paired={37,38,39,40,41,42,44,46,47};bridge_figs={25,26,27,28,29,30,31,32,33}
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('# '):story.append(Paragraph(rich(line[2:],True),styles['title']));i+=1;continue
    if line.startswith('## '):story.append(Paragraph(rich(line[3:],True),styles['section']));i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            parts=[p.strip() for p in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?',p) for p in parts):rows.append(parts)
            i+=1
        n=len(rows[0]);header=rows[0][0]
        if header.startswith('桥连'):widths=[94,86,126,WIDTH-306]
        elif n==5:widths=[64,54,55,175,WIDTH-348] if header.startswith('编号') else [35,60,99,126,WIDTH-320]
        elif n==4:widths=[90,WIDTH-210,60,60]
        elif header.startswith('取代'):widths=[76,WIDTH-220,144]
        elif header.startswith('核对'):widths=[100,180,WIDTH-280]
        else:widths=[115,(WIDTH-115)/2,(WIDTH-115)/2]
        cells=[[Paragraph(rich(p,row_id==0),styles['th'] if row_id==0 else styles['table']) for p in row] for row_id,row in enumerate(rows)]
        tab=Table(cells,colWidths=widths,repeatRows=1,hAlign='CENTER')
        tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf1f3')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#697c8b')),('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#cad1d6'))]))
        story.extend([Spacer(1,4),tab,Spacer(1,12)]);table_count+=1;continue
    m=re.match(r'!\[([^\]]*)\]\(([^)]+)\)',line)
    if m:
        path=Path(m.group(2));assert path.exists();images.append(str(path));n=int(re.match(r'图(\d+)_',path.name).group(1))
        with PILImage.open(path) as im:iw,ih=im.size
        dw=WIDTH;dh=dw*ih/iw;maxheight=500 if n in {27,29,30,31,32} else 395
        if dh>maxheight:dh=maxheight;dw=dh*iw/ih
        picture=Image(str(path),width=dw,height=dh,hAlign='CENTER');i+=1
        while i<len(lines) and not lines[i].strip():i+=1
        caption=lines[i].strip();assert caption.startswith('图'+str(n)),(n,caption)
        block=[Spacer(1,6),picture,Spacer(1,7),Paragraph(rich(caption),styles['caption'])]
        if n in paired|bridge_figs|{45,48,49}:
            paragraphs=[]
            for _ in range(2 if n==26 else 1):
                if story and isinstance(story[-1],Paragraph) and story[-1].style.name=='body':paragraphs.insert(0,story.pop())
            block=paragraphs+block
        story.append(KeepTogether(block));i+=1;continue
    para=[]
    while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','![')):
        para.append(lines[i].strip());i+=1
    story.append(Paragraph(rich(''.join(para)),styles['body']))

def page_decor(canvas,doc):
    canvas.saveState();canvas.setFont('Song',8);canvas.setFillColor(colors.HexColor('#7c858d'))
    if doc.page>1:
        canvas.drawString(MARGIN,H-24,'乌头属生物碱的谱图解析');canvas.setStrokeColor(colors.HexColor('#d7dde0'));canvas.setLineWidth(.35);canvas.line(MARGIN,H-29,W-MARGIN,H-29)
    canvas.setFont('Times',9);canvas.drawCentredString(W/2,24,str(doc.page));canvas.restoreState()
doc=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=MARGIN,leftMargin=MARGIN,topMargin=43,bottomMargin=43,title='乌头属生物碱的谱图解析：官能团、桥连环系与相对构型',author='')
doc.build(story,onFirstPage=page_decor,onLaterPages=page_decor)
reader=PdfReader(PDF);texts=[p.extract_text() or '' for p in reader.pages];full=''.join(texts)
assert len(images)==49 and table_count==8
assert all(re.search(r'图\s*'+str(n)+r'\D',full) for n in range(1,50))
assert all('第'+s+'部分' in full for s in '一二三四五六七')
assert 'Pendulumine' not in full
fonts={};wrong=[]
for i,page in enumerate(reader.pages):
    def visitor(value,cm,tm,fontdict,size):
        if fontdict is None:return
        name=str(fontdict.get('/BaseFont',''));fonts[name]=fonts.get(name,0)+len(value)
        if re.search(r'[A-Za-z0-9]',value) and not ('TimesNewRoman' in name or 'Times' in name):wrong.append({'page':i+1,'font':name,'text':value})
    page.extract_text(visitor_text=visitor)
assert not wrong,wrong[:3]
qa=OUT/'排版核验';qa.mkdir()
exe=r'./.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe'
subprocess.run([exe,'-png','-r','110',str(PDF),str(qa/'page')],capture_output=True,check=True)
assert len(list(qa.glob('page-*.png')))==len(reader.pages)
record={'pages':len(reader.pages),'figures':49,'tables':table_count,'PDF_bytes':PDF.stat().st_size,'fonts':fonts,'Latin_digits_outside_Times':wrong,'pageText':[{'page':i+1,'text':t} for i,t in enumerate(texts)]}
with (OUT/'排版检查记录_v027.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in record.items() if k!='pageText'},ensure_ascii=True))
