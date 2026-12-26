from pathlib import Path
import re,json,hashlib,zipfile
from PIL import Image,ImageDraw
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'解谱作业_正推稿'/'v016';OLD=OUT.parent/'v014';QA=OUT/'排版核验'
pages=sorted(QA.glob('page-*.png'));oldpages=sorted((OLD/'排版核验').glob('page-*.png'))
same=[];changed=[]
for i,p in enumerate(pages,1):(same if i<=len(oldpages) and p.read_bytes()==oldpages[i-1].read_bytes() else changed).append(i)
preview=QA/'修改页面双页预览';preview.mkdir()
for pair,i in enumerate(range(0,len(changed),2),1):
    pa=changed[i];pb=changed[i+1] if i+1<len(changed) else None
    a=Image.open(pages[pa-1]).convert('RGB');b=Image.open(pages[pb-1]).convert('RGB') if pb else Image.new('RGB',a.size,'white')
    canvas=Image.new('RGB',(a.width+b.width+15,max(a.height,b.height)+26),'#e9e9e9');canvas.paste(a,(0,26));canvas.paste(b,(a.width+15,26))
    ImageDraw.Draw(canvas).text((12,6),f'{pa} / {pb or "-"}',fill='black');canvas.save(preview/f'pair-{pair:02d}.png')
md=OUT/'解谱作业_立体核验与作图优化稿_v016.md';pdf=OUT/'解谱作业_立体核验与作图优化稿_v016.pdf';text=md.read_text(encoding='utf-8');r=PdfReader(pdf)
assert len(r.pages)==len(pages)
assert len(re.findall(r'^!\[',text,re.M))==30
assert all(f'图{i}' in ''.join(page.extract_text() or '' for page in r.pages) for i in range(1,31))
with zipfile.ZipFile(OUT/'解谱作业_立体核验与作图优化图文包_v016.zip') as z:
    assert z.testzip() is None
    assert len(z.namelist())==38
    assert sum(name.endswith('.svg') for name in z.namelist())==6
    assert not any('内部' in name for name in z.namelist())
    assert 'C:/Users/' not in z.read(md.name).decode('utf-8')
original=ROOT/'2D_NMR_Problems_2026_final_ver.docx'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'
oldtext=(OLD/'解谱作业_评议加固定稿_v014.md').read_text(encoding='utf-8')
def numbers(t):return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert numbers(oldtext)==numbers(text)
record=json.loads((OUT/'版本记录.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OUT.parent/'v015'/p).read_bytes()).hexdigest()==h for p,h in record['previous_version_sha256'].items())
assert 'C13 的朝向在独立题谱归属中继续保留未定' in text
assert 'C11–OH 安排到 β 侧' in text
assert '计算空间模型' in text and '完整相对构型模型' in text
result={'pages':len(pages),'figures':30,'tables':7,'SVG_vectors':6,'pixel_identical_to_reviewed_v014_pages':same,'changed_pages_to_review':changed,'archive_members':38,'all_original_final_numerical_cells_unchanged':True,'original_word_unchanged':True,'prior_save_preserved':True,'private_review_in_archive':False}
with (OUT/'页面对比与内容核验.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
