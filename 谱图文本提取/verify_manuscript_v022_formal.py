from pathlib import Path
import sys,json,re,hashlib
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v022'
sys.path.insert(0,str(DATA/'分析工具包'))
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader
record=json.loads((OUT/'版本记录_v022.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OUT.parent/'v021'/p).read_bytes()).hexdigest()==digest for p,digest in record['previousVersionHashes'].items())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest for p,digest in record['original2DImageHashes'].items())
pdf=PdfReader(OUT/'解谱作业_二维三维融合稿_v022_正式稿.pdf');qa=OUT/'排版核验_正式稿';pages=sorted(qa.glob('page-*.png'))
assert len(pages)==len(pdf.pages)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for start in range(0,len(pages),12):
    current=pages[start:start+12];rows=(len(current)+2)//3
    sheet=Image.new('RGB',(1740,rows*785),'#edf1f4');draw=ImageDraw.Draw(sheet)
    for j,page in enumerate(current):
        image=Image.open(page).convert('RGB');image.thumbnail((560,750));x=(j%3)*580+10;y=(j//3)*785+30
        sheet.paste(image,(x,y));draw.text((x,y-24),f'PAGE {start+j+1}',fill='#334455',font=font)
    target=qa/f'contact-{start+1:02d}-{start+len(current):02d}.png'
    assert not target.exists();sheet.save(target)

captions=[];indexes=[]
for i,page in enumerate(pdf.pages,1):
    text=page.extract_text() or ''
    found=[int(n) for n in re.findall(r'^图\s*(\d+)',text,re.M)]
    captions.extend(found);indexes.append({'page':i,'captions':found,'characters':len(text),'spaceDiscussion':'第六部分' in text})
    assert len(text)>60,('Unexpected nearly empty page',i)
assert captions==list(range(1,41)),captions
checks={'pages':len(pdf.pages),'figures':40,'captionNumbersConsecutive':True,'tableCount':7,'original2DImagesPreserved':True,'previousVersionPreserved':True,'pageCaptionIndex':indexes,'pairedFigurePages':{n:next(x['page'] for x in indexes if n in x['captions']) for n in [28,29,30,31,32,33,35,37,38]},'pdfBytes':(OUT/'解谱作业_二维三维融合稿_v022_正式稿.pdf').stat().st_size}
with (OUT/'交付核验_v022_正式稿.json').open('x',encoding='utf-8') as f:json.dump(checks,f,ensure_ascii=False,indent=2)
print(json.dumps({'pages':len(pdf.pages),'captions':40,'pairedPages':checks['pairedFigurePages'],'allOldFilesPreserved':True},ensure_ascii=True))
