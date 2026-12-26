from pathlib import Path
import json,re,zipfile,hashlib
from PIL import Image,ImageDraw
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'/'v012'
QA=OUT/'排版核验'
pages=sorted(QA.glob('page-*.png'))
preview=QA/'双页预览'
preview.mkdir()
for i in range(0,len(pages),2):
    a=Image.open(pages[i]).convert('RGB')
    b=Image.open(pages[i+1]).convert('RGB') if i+1<len(pages) else Image.new('RGB',a.size,'white')
    canvas=Image.new('RGB',(a.width+b.width+15,max(a.height,b.height)+26),'#e9e9e9')
    canvas.paste(a,(0,26));canvas.paste(b,(a.width+15,26))
    ImageDraw.Draw(canvas).text((12,6),f'{i+1} / {i+2}',fill='black')
    canvas.save(preview/f'pair-{i//2+1:02d}.png')
pdf=OUT/'解谱作业_综合正推修订稿_v012.pdf'
reader=PdfReader(pdf)
texts=[p.extract_text() or '' for p in reader.pages]
assert len(pages)==len(texts)==28
assert all(t.strip() for t in texts)
md=(OUT/'解谱作业_综合正推修订稿_v012.md').read_text(encoding='utf-8')
archive=OUT/'解谱作业_综合正推图文稿_v012.zip'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==28
    portable=z.read('解谱作业_综合正推修订稿_v012.md').decode('utf-8')
    assert 'C:/Users/' not in portable
    assert len(re.findall(r'!\[',portable))==26
record=json.loads((OUT/'版本记录.json').read_text(encoding='utf-8'))
old=OUT.parent/'v011'
assert all(hashlib.sha256((old/p).read_bytes()).hexdigest()==h for p,h in record['previous_version_sha256'].items())
assert not re.search(r'Pendulumine|denudatine|10\.1039|180–218',md,re.I)
assert md.count('取向未定')>=3
print(json.dumps({'pages':len(texts),'pairs':len(list(preview.glob('*.png'))),'page_text_length':[len(t) for t in texts],'archive_members':28,'previous_version_unchanged':True},ensure_ascii=False))
