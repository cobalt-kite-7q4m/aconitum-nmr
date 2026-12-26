from pathlib import Path
from PIL import Image,ImageDraw
from pypdf import PdfReader
import hashlib,json,re,zipfile
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'/'v013'
OLD=OUT.parent/'v012'
QA=OUT/'排版核验'
pages=sorted(QA.glob('page-*.png'))
oldpages=sorted((OLD/'排版核验').glob('page-*.png'))
same=[];changed=[]
for i,p in enumerate(pages,1):
    (same if i<=len(oldpages) and p.read_bytes()==oldpages[i-1].read_bytes() else changed).append(i)
assert all(i in same for i in range(1,16)),same
preview=QA/'修改页面双页预览';preview.mkdir()
for pair,i in enumerate(range(0,len(changed),2),1):
    pa=changed[i];pb=changed[i+1] if i+1<len(changed) else None
    a=Image.open(pages[pa-1]).convert('RGB')
    b=Image.open(pages[pb-1]).convert('RGB') if pb else Image.new('RGB',a.size,'white')
    canvas=Image.new('RGB',(a.width+b.width+15,max(a.height,b.height)+26),'#e9e9e9')
    canvas.paste(a,(0,26));canvas.paste(b,(a.width+15,26))
    ImageDraw.Draw(canvas).text((12,6),f'{pa} / {pb or "-"}',fill='black')
    canvas.save(preview/f'pair-{pair:02d}.png')
md=OUT/'解谱作业_评议加固修订稿_v013.md'
text=md.read_text(encoding='utf-8')
pdf=OUT/'解谱作业_评议加固修订稿_v013.pdf'
reader=PdfReader(pdf);assert len(reader.pages)==len(pages)==28
assert len(re.findall(r'^!\[',text,re.M))==27
assert all(f'图{i}' in ''.join(p.extract_text() or '' for p in reader.pages) for i in range(1,28))
with zipfile.ZipFile(OUT/'解谱作业_评议加固图文稿_v013.zip') as z:
    assert z.testzip() is None
    assert len(z.namelist())==29
    assert not any('内部' in name for name in z.namelist())
    assert 'C:/Users/' not in z.read(md.name).decode('utf-8')
record=json.loads((OUT/'版本记录.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OLD/p).read_bytes()).hexdigest()==digest for p,digest in record['previous_version_sha256'].items())
assert hashlib.sha256((ROOT/'2D_NMR_Problems_2026_final_ver.docx').read_bytes()).hexdigest()=='413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'
assert not re.search(r'Pendulumine|denudatine|11β–OH|13α–OH|180–218',text,re.I)
result={'pages':28,'figures':27,'tables':6,'pixel_identical_to_reviewed_v012_pages':same,'changed_pages_to_review':changed,'pairs':len(list(preview.glob('*.png'))),'archive_members':29,'previous_version_preserved':True,'original_word_preserved':True}
with (OUT/'页面对比与内容核验.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
