from pathlib import Path
import sys,json,re,hashlib
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v023';OLD=OUT.parent/'v022'
sys.path.insert(0,str(DATA/'分析工具包'))
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader
record=json.loads((OUT/'版本记录_v023.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OLD/p).read_bytes()).hexdigest()==digest for p,digest in record['previousHashes'].items())
unchanged=[]
for folder in ['配图','矢量原图','ChemDraw原稿','原有二维图','原有二维矢量图','三维模型']:
    for old in (OLD/folder).iterdir():
        if not old.is_file():continue
        name=old.name
        if folder in ['配图','矢量原图','ChemDraw原稿']:name=re.sub(r'^图(\d+)_',lambda m:f"图{int(m.group(1))+(4 if int(m.group(1))>=25 else 0):02d}_",name)
        new=OUT/folder/name
        assert hashlib.sha256(old.read_bytes()).hexdigest()==hashlib.sha256(new.read_bytes()).hexdigest(),name
        unchanged.append(str(new.relative_to(OUT)))
pdf=PdfReader(OUT/'解谱作业_环系与立体约束稿_v023_正式稿.pdf');qa=OUT/'排版核验_正式稿';pages=sorted(qa.glob('page-*.png'))
assert len(pages)==len(pdf.pages)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for start in range(0,len(pages),12):
    current=pages[start:start+12];rows=(len(current)+2)//3;sheet=Image.new('RGB',(1740,rows*785),'#edf1f4');draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(current):
        im=Image.open(p).convert('RGB');im.thumbnail((560,750));x=(j%3)*580+10;y=(j//3)*785+30;sheet.paste(im,(x,y));draw.text((x,y-24),f'PAGE {start+j+1}',fill='#334455',font=font)
    target=qa/f'contact-{start+1:02d}-{start+len(current):02d}.png';assert not target.exists();sheet.save(target)
captions=[];indexes=[];punctuation=[]
for i,page in enumerate(pdf.pages,1):
    text=page.extract_text() or '';found=[int(n) for n in re.findall(r'^图\s*(\d+)',text,re.M)];captions.extend(found)
    indexes.append({'page':i,'captions':found,'characters':len(text)})
    punctuation.extend((i,l) for l in text.splitlines() if l.strip().startswith(tuple('，；：。？！')))
    assert len(text)>60
assert captions==list(range(1,45));assert not punctuation
newpages={n:next(x['page'] for x in indexes if n in x['captions']) for n in [25,26,27,28]}
record={'pages':len(pdf.pages),'figures':44,'tables':7,'newFigurePages':newpages,'originalAssetsPreserved':len(unchanged),'previousVersionPreserved':True,'consecutiveCaptions':True,'leadingChinesePunctuationCount':0,'pageIndex':indexes}
with (OUT/'交付核验_v023_正式稿.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'pages':len(pdf.pages),'figures':44,'newFigurePages':newpages,'originalAssetsPreserved':len(unchanged)},ensure_ascii=True))
