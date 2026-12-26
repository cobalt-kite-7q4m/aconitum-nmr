from pathlib import Path
import re, json, csv, shutil, zipfile
from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether, PageBreak
from PIL import Image as PILImage
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'
FIG=OUT/'配图'
MD=OUT/'解谱作业第一部分和第二部分.md'
PDF=OUT/'解谱作业第一部分和第二部分.pdf'
shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')

pdfmetrics.registerFont(TTFont('Song','C:/Windows/Fonts/simsun.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('YaHei','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
PAGE_W,PAGE_H=A4
MARGIN=43
WIDTH=PAGE_W-2*MARGIN
styles={
    'body':ParagraphStyle('body',fontName='Song',fontSize=11,leading=18,spaceAfter=9,wordWrap='CJK',firstLineIndent=22,alignment=TA_JUSTIFY),
    'title':ParagraphStyle('title',fontName='YaHei',fontSize=20,leading=29,spaceAfter=18,textColor=colors.black),
    'section':ParagraphStyle('section',fontName='YaHei',fontSize=14,leading=23,spaceBefore=13,spaceAfter=10,textColor=colors.black,keepWithNext=True),
    'caption':ParagraphStyle('caption',fontName='Song',fontSize=9.5,leading=14,spaceAfter=12,wordWrap='CJK',textColor=colors.HexColor('#333333')),
    'table':ParagraphStyle('table',fontName='Song',fontSize=9,leading=13,wordWrap='CJK'),
    'th':ParagraphStyle('th',fontName='YaHei',fontSize=9,leading=13,wordWrap='CJK'),
}

text=MD.read_text(encoding='utf-8').replace(FIG.as_posix()+'/', '配图/')
lines=text.splitlines()
story=[];i=0;image_refs=[];table_count=0
def rich(value):
    value=escape(value.replace('−','-'))
    value=value.replace('cm⁻¹','cm<super>-1</super>')
    for original,formatted in [('C24H35NO5','C<sub>24</sub>H<sub>35</sub>NO<sub>5</sub>'),
                                ('CHCl3','CHCl<sub>3</sub>'),('CH2','CH<sub>2</sub>'),
                                ('CH3','CH<sub>3</sub>'),('C24','C<sub>24</sub>')]:
        value=value.replace(original,formatted)
    value=re.sub(r'(?<![A-Za-z0-9])13C','<super>13</super>C',value)
    value=re.sub(r'(?<![A-Za-z0-9])1H(?=\s*(?:NMR|谱|、))','<super>1</super>H',value)
    value=value.replace('δC','δ<sub>C</sub>').replace('δH','δ<sub>H</sub>')
    return value
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('# '):
        story.append(Paragraph(rich(line[2:]),styles['title']));i+=1;continue
    if line.startswith('## '):
        story.append(Paragraph(rich(line[3:]),styles['section']));i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            parts=[p.strip() for p in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?',p) for p in parts):rows.append(parts)
            i+=1
        n=len(rows[0]);widths=[36,58,86,99,WIDTH-279] if n==5 else [105,65,WIDTH-170]
        cells=[[Paragraph(rich(p),styles['th'] if row_id==0 else styles['table']) for p in row] for row_id,row in enumerate(rows)]
        table=Table(cells,colWidths=widths,repeatRows=1,hAlign='CENTER')
        table.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9eef2')),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),
            ('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),
            ('BOTTOMPADDING',(0,0),(-1,-1),5),
            ('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#697c8b')),
            ('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#cad1d6')),
        ]))
        story.extend([Spacer(1,4),table,Spacer(1,12)]);table_count+=1;continue
    m=re.match(r'!\[([^\]]*)\]\(([^)]+)\)',line)
    if m:
        path=Path(m.group(2));path=path if path.is_absolute() else OUT/path
        assert path.exists(),path
        image_refs.append(path)
        with PILImage.open(path) as img:iw,ih=img.size
        display_w=WIDTH;display_h=display_w*ih/iw
        if display_h>395:display_h=395;display_w=display_h*iw/ih
        picture=Image(str(path),width=display_w,height=display_h,hAlign='CENTER')
        i+=1
        while i<len(lines) and not lines[i].strip():i+=1
        caption=lines[i].strip()
        assert caption.startswith('图'),caption
        story.append(KeepTogether([Spacer(1,7),picture,Spacer(1,7),Paragraph(rich(caption),styles['caption'])]))
        i+=1;continue
    para=[]
    while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','![')):
        para.append(lines[i].strip());i+=1
    story.append(Paragraph(rich(''.join(para)),styles['body']))

def footer(canvas,doc):
    canvas.setFont('Song',9);canvas.setFillColor(colors.HexColor('#555555'))
    canvas.drawCentredString(PAGE_W/2,24,str(doc.page))

doc=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=MARGIN,leftMargin=MARGIN,topMargin=40,bottomMargin=42,
                      title='乌头属生物碱的谱图解析 第一部分和第二部分',author='')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
reader=PdfReader(PDF)
texts=[p.extract_text() or '' for p in reader.pages]
alltext=''.join(texts)
assert '第一部分' in alltext and '第二部分' in alltext
assert all(f'图{n}' in alltext for n in range(1,11))
assert len(image_refs)==10
assert table_count==2
assert not any(s in alltext for s in ['Pendulumine','Table 1','H17','H1：'])

# The app-facing copy uses absolute image paths; the archive retains portable relative paths.
portable_text=text
for p in image_refs:
    text=text.replace('配图/'+p.name,p.as_posix())
MD.write_text(text,encoding='utf-8')
archive=OUT/'解谱作业前两部分_图文稿.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr(MD.name,portable_text)
    z.write(PDF,PDF.name)
    for p in image_refs:z.write(p,'配图/'+p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None

check={'PDF_pages':len(reader.pages),'figures':len(image_refs),'tables':table_count,
       'markdown_characters':len(portable_text),'PDF_bytes':PDF.stat().st_size,
       'PDF':str(PDF),'editable_MD':str(MD),'archive':str(archive),
       'content_sources':'Task spectra and classroom workflow only; published answer assignments are not used as premises.'}
(OUT/'排版检查记录.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'PDF逐页文本检查.json').write_text(json.dumps([{'page':i+1,'text':t} for i,t in enumerate(texts)],ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(check,ensure_ascii=False,indent=2))
