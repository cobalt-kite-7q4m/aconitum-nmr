from pathlib import Path
import sys,re,json,subprocess
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v023'
sys.path.insert(0,str(DATA/'分析工具包'))
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,KeepTogether,Flowable
from reportlab.graphics import renderPDF
try:
    from svglib.svglib import svg2rlg
except ImportError:
    svg2rlg=None
from PIL import Image as PILImage
import reportlab.platypus.paragraph as paragraph_module
import reportlab.lib.textsplit as textsplit_module
# Include Chinese fullwidth punctuation in the installed renderer's line-start rules.
paragraph_module.ALL_CANNOT_START+='，；：？！）》】〕〉”’'
textsplit_module.ALL_CANNOT_START+='，；：？！）》】〕〉”’'

from pypdf import PdfReader
pdfmetrics.registerFont(TTFont('SongV22','C:/Windows/Fonts/simsun.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('HeiV22','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
PAGE_W,PAGE_H=A4;MARGIN=43;WIDTH=PAGE_W-2*MARGIN
styles={
 'body':ParagraphStyle('body',fontName='SongV22',fontSize=11,leading=18,spaceAfter=9,allowWidows=0,allowOrphans=0,wordWrap='CJK',firstLineIndent=22,alignment=TA_JUSTIFY),
 'title':ParagraphStyle('title',fontName='HeiV22',fontSize=20,leading=29,spaceAfter=18),
 'section':ParagraphStyle('section',fontName='HeiV22',fontSize=14,leading=23,spaceBefore=13,spaceAfter=10,keepWithNext=True),
 'caption':ParagraphStyle('caption',fontName='SongV22',fontSize=9.5,leading=14,spaceAfter=12,wordWrap='CJK',textColor=colors.HexColor('#3d4b55')),
 'table':ParagraphStyle('table',fontName='SongV22',fontSize=9,leading=13,wordWrap='CJK'),
 'th':ParagraphStyle('th',fontName='HeiV22',fontSize=9,leading=13,wordWrap='CJK'),
}
def rich(value):
    value=escape(value.replace('−','-'))
    value=value.replace('cm⁻¹','cm<super>-1</super>')
    value=value.replace('C24H35NO5','C<sub>24</sub>H<sub>35</sub>NO<sub>5</sub>').replace('CHCl3','CHCl<sub>3</sub>').replace('CH2','CH<sub>2</sub>').replace('CH3','CH<sub>3</sub>')
    value=re.sub(r'(?<![A-Za-z0-9])13C','<super>13</super>C',value)
    value=re.sub(r'(?<![A-Za-z0-9])1H(?=\s*(?:NMR|谱|、))','<super>1</super>H',value)
    return value.replace('δC','δ<sub>C</sub>').replace('δH','δ<sub>H</sub>')
class VectorFigure(Flowable):
    def __init__(self,drawing,width,height):
        super().__init__();self.drawing=drawing;self.width=width;self.height=height;self.hAlign='CENTER'
    def draw(self):
        self.canv.saveState();self.canv.scale(self.width/self.drawing.width,self.height/self.drawing.height);renderPDF.draw(self.drawing,self.canv,0,0);self.canv.restoreState()

md=OUT/'解谱作业_环系与立体约束稿_v023_正式稿.md';PDF=OUT/'解谱作业_环系与立体约束稿_v023_正式稿.pdf'
assert not PDF.exists()
lines=md.read_text(encoding='utf-8').splitlines();story=[];i=0;images=[];tables=0;vectors=[]
paired={32,33,34,35,36,37,39,41,42}
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('# '):story.append(Paragraph(rich(line[2:]),styles['title']));i+=1;continue
    if line.startswith('## '):story.append(Paragraph(rich(line[3:]),styles['section']));i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            parts=[p.strip() for p in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?',p) for p in parts):rows.append(parts)
            i+=1
        n=len(rows[0]);header=rows[0][0]
        if n==5:widths=[64,54,55,175,WIDTH-348] if header.startswith('编号') else [35,60,99,126,WIDTH-320]
        elif n==4:widths=[90,WIDTH-210,60,60]
        elif header.startswith('取代'):widths=[76,WIDTH-220,144]
        elif header.startswith('核对'):widths=[100,180,WIDTH-280]
        else:widths=[115,(WIDTH-115)/2,(WIDTH-115)/2]
        cells=[[Paragraph(rich(p),styles['th'] if row_id==0 else styles['table']) for p in row] for row_id,row in enumerate(rows)]
        table=Table(cells,colWidths=widths,repeatRows=1,hAlign='CENTER')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9eef2')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#697c8b')),('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#cad1d6'))]))
        story.extend([Spacer(1,4),table,Spacer(1,12)]);tables+=1;continue
    match=re.match(r'!\[([^\]]*)\]\(([^)]+)\)',line)
    if match:
        path=Path(match.group(2));assert path.exists();images.append(str(path));n=int(re.match(r'图(\d+)_',path.name).group(1))
        with PILImage.open(path) as im:iw,ih=im.size
        dw=WIDTH;dh=dw*ih/iw
        if dh>395:dh=395;dw=dh*iw/ih
        svg=OUT/'矢量原图'/path.with_suffix('.svg').name
        if (n in paired or n in {25,26,27,28,30}) and svg2rlg:
            drawing=svg2rlg(str(svg));assert drawing is not None
            picture=VectorFigure(drawing,dw,dh);vectors.append(n)
        else:picture=Image(str(path),width=dw,height=dh,hAlign='CENTER')
        i+=1
        while i<len(lines) and not lines[i].strip():i+=1
        caption=lines[i].strip();assert caption.startswith('图'+str(n)),(n,caption)
        block=[Spacer(1,7),picture,Spacer(1,7),Paragraph(rich(caption),styles['caption'])]
        if n in paired|{25,26,27,28,40}:
            paragraphs=[]
            for _ in range(2 if n in {26,27} else 1):
                if story and isinstance(story[-1],Paragraph) and story[-1].style.name=='body':paragraphs.insert(0,story.pop())
            block=paragraphs+block
        story.append(KeepTogether(block));i+=1;continue
    para=[]
    while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','![')):
        para.append(lines[i].strip());i+=1
    story.append(Paragraph(rich(''.join(para)),styles['body']))

def footer(canvas,doc):
    canvas.setFont('SongV22',9);canvas.setFillColor(colors.HexColor('#65747f'));canvas.drawCentredString(PAGE_W/2,24,str(doc.page))
doc=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=MARGIN,leftMargin=MARGIN,topMargin=40,bottomMargin=42,title='乌头属生物碱的谱图解析 环系与立体约束稿',author='')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
reader=PdfReader(PDF);texts=[p.extract_text() or '' for p in reader.pages];full=''.join(texts)
assert len(images)==44 and tables==7
assert all(re.search('图\\s*'+str(n)+r'\D',full) for n in range(1,45))
assert all('第'+s+'部分' in full for s in '一二三四五六七')
assert '文献' not in full and 'Pendulumine' not in full
qa=OUT/'排版核验_正式稿';qa.mkdir()
exe=r'./.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe'
subprocess.run([exe,'-png','-r','110',str(PDF),str(qa/'page')],capture_output=True,check=True)
assert len(list(qa.glob('page-*.png')))==len(reader.pages)
record={'PDFPages':len(reader.pages),'figures':44,'tables':tables,'vector3DFigures':vectors,'imageFiles':images,'PDFBytes':PDF.stat().st_size,'pageText':[{'page':i+1,'text':t} for i,t in enumerate(texts)]}
with (OUT/'排版检查记录_v023_正式稿.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'pages':len(reader.pages),'figures':44,'vector3DFigures':vectors,'tables':tables,'PDFBytes':PDF.stat().st_size},ensure_ascii=True))
