from pathlib import Path
from PIL import Image,ImageDraw
from pypdf import PdfReader
import hashlib,json,re,zipfile
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'/'v014';OLD=OUT.parent/'v013'
QA=OUT/'排版核验';pages=sorted(QA.glob('page-*.png'))
oldpages=sorted((OLD/'排版核验').glob('page-*.png'))
same=[];changed=[]
for i,p in enumerate(pages,1):(same if p.read_bytes()==oldpages[i-1].read_bytes() else changed).append(i)
preview=QA/'修改页面双页预览';preview.mkdir()
for pair,i in enumerate(range(0,len(changed),2),1):
    pa=changed[i];pb=changed[i+1] if i+1<len(changed) else None
    a=Image.open(pages[pa-1]).convert('RGB');b=Image.open(pages[pb-1]).convert('RGB') if pb else Image.new('RGB',a.size,'white')
    canvas=Image.new('RGB',(a.width+b.width+15,max(a.height,b.height)+26),'#e9e9e9')
    canvas.paste(a,(0,26));canvas.paste(b,(a.width+15,26));ImageDraw.Draw(canvas).text((12,6),f'{pa} / {pb or "-"}',fill='black')
    canvas.save(preview/f'pair-{pair:02d}.png')
md=OUT/'解谱作业_评议加固定稿_v014.md';text=md.read_text(encoding='utf-8')
pdf=OUT/'解谱作业_评议加固定稿_v014.pdf';reader=PdfReader(pdf)
texts=[p.extract_text() or '' for p in reader.pages]
assert len(pages)==len(texts)==28
compact=[re.sub(r'\s+','',t) for t in texts]
assert '这两类证据共同确定了酯化六元环与含氧链的两个桥头。' in compact[19], 'The bridgehead conclusion should finish on page 20.'
assert '只用约5.3ppm的相关定位双键' in compact[20], 'The last comparison row should fit on page 21.'
assert len(re.findall(r'^!\[',text,re.M))==27
with zipfile.ZipFile(OUT/'解谱作业_评议加固定稿图文包_v014.zip') as z:
    assert z.testzip() is None and len(z.namelist())==29
    assert 'C:/Users/' not in z.read(md.name).decode('utf-8')
    assert not any('内部' in name for name in z.namelist())
for version in ['v013','v012']:
    folder=OUT.parent/version
    record=json.loads((folder/'版本记录.json').read_text(encoding='utf-8'))
    previous=OUT.parent/record['previous_version']
    assert all(hashlib.sha256((previous/p).read_bytes()).hexdigest()==h for p,h in record['previous_version_sha256'].items())
record=json.loads((OUT/'版本记录.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OLD/p).read_bytes()).hexdigest()==h for p,h in record['previous_version_sha256'].items())
assert hashlib.sha256((ROOT/'2D_NMR_Problems_2026_final_ver.docx').read_bytes()).hexdigest()=='413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'
private=ROOT/'谱图文本提取'/'内部复核记录'/'v014';private.mkdir()
private_text=(private.parent/'v013'/'外部评议处理与推理复核_v013.md').read_text(encoding='utf-8')
private_text=private_text.replace('# v013 内部复核：','# v014 内部复核：',1)
private_text=private_text.replace('\n\n本轮在 v012','\n\nv014 沿用 v013 的科学改进，只压紧三处重复表述并整理桥头结论与比较表的分页。下文保留 v013 的评议处理与证据复核。\n\n本轮在 v012',1)
with (private/'外部评议处理与推理复核_v014.md').open('x',encoding='utf-8') as f:f.write(private_text)
result={'pages':28,'figures':27,'tables':6,'pixel_identical_to_reviewed_v013_pages':same,'changed_pages_to_review':changed,'bridgehead_paragraph_complete_on_page_20':True,'comparison_table_complete_on_page_21':True,'archive_members':29,'prior_versions_and_original_word_preserved':True}
with (OUT/'页面对比与内容核验.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
