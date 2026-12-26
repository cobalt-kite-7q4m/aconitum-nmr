from pathlib import Path
import hashlib, json, re, zipfile
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿'
OUT=BASE/'v011'
PREVIOUS=BASE/'v010'
MD=OUT/'解谱作业_读者复核修订稿_v011.md'
PDF=OUT/'解谱作业_读者复核修订稿_v011.pdf'
ZIP=OUT/'解谱作业_读者复核图文稿_v011.zip'
text=MD.read_text(encoding='utf-8')
old=(BASE/'v009'/'解谱作业_完整正推稿_v009.md').read_text(encoding='utf-8')
def tables(t):return re.findall(r'^\|[^\n]+(?:\n\|[^\n]+)+',t,flags=re.M)
for header in ['| 标签 |','| 积分区间 / ppm |','| 编号与碳标签 |']:
    assert next(t for t in tables(text) if t.startswith(header)) == next(t for t in tables(old) if t.startswith(header))
for path,recordname in [(BASE/'v010','读者复核与修改记录.json'),(OUT,'版本记录.json')]:
    record=json.loads((path/recordname).read_text(encoding='utf-8'))
    prior=BASE/record['previous_version']
    for name,digest in record['previous_version_sha256'].items():
        assert hashlib.sha256((prior/name).read_bytes()).hexdigest()==digest

model=json.loads((ROOT/'谱图文本提取'/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
assert model['formula']=='C24H35NO5' and sum(model['carbon_hydrogens'].values())==32
assert sum(model['O_H'].values())==3 and model['N_H']==0
edge_set={tuple(sorted((str(a),str(b)))) for a,b in model['edges']}
nodes={node for edge in edge_set for node in edge}
assert len(nodes)==30 and len(edge_set)==35
cycles=[[1,2,3,4,5,10],[5,6,7,20,10],[7,8,9,10,20],[4,5,10,20,'N',19],[8,9,11,12,13,14],[8,15,16,12,13,14]]
edge_index={edge:i for i,edge in enumerate(sorted(edge_set))}
pivots={}
for cycle in cycles:
    bits=0
    for a,b in zip(cycle,cycle[1:]+cycle[:1]):
        edge=tuple(sorted((str(a),str(b))))
        assert edge in edge_set
        bits^=1<<edge_index[edge]
    while bits:
        lead=bits.bit_length()-1
        if lead in pivots:bits^=pivots[lead]
        else:pivots[lead]=bits;break
assert len(pivots)==6

images=re.findall(r'^!\[[^\]]*\]\(([^)]+)\)',text,flags=re.M)
assert len(images)==27 and len(set(images))==27
for i,p in enumerate(images,1):
    assert Path(p).is_file() and Path(p).name.startswith(f'图{i:02d}_')
captions=re.findall(r'^图(\d+)',text,flags=re.M)
assert [int(n) for n in captions]==list(range(1,28))
assert '@OLD@' not in text and '@NEW@' not in text
assert '单个交叉峰还没有把 H11 和 H13 独立拆开' in text
assert '六个独立' in text and '35−30+1=6' in text
reader=PdfReader(PDF)
assert len(reader.pages)==28
pngs=sorted((OUT/'排版核验').glob('page-*.png'))
assert len(pngs)==28
changed=[];same=[]
for i,p in enumerate(pngs,1):
    q=PREVIOUS/'排版核验'/p.name
    (same if p.read_bytes()==q.read_bytes() else changed).append(i)
with zipfile.ZipFile(ZIP) as archive:
    assert archive.testzip() is None and len(archive.namelist())==29
    portable=archive.read(MD.name).decode('utf-8')
    assert portable.count('](配图/')==27 and 'C:/Users/' not in portable
    assert archive.read(PDF.name)==PDF.read_bytes()
source=ROOT/'2D_NMR_Problems_2026_final_ver.docx'
source_sha=hashlib.sha256(source.read_bytes()).hexdigest()
assert source_sha=='413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'
report={'version':'v011','PDF_pages':28,'figures':27,'tables':6,'original_three_numeric_tables_unchanged':True,'formula':model['formula'],'carbon_bound_H':32,'OH_H':3,'N_H':0,'heavy_atoms':30,'adjacencies':35,'independent_cycle_rank':len(pivots),'cycles':cycles,'unchanged_rendered_pages':same,'changed_rendered_pages_requiring_visual_review':changed,'v009_and_v010_preserved':True,'source_Word_sha256':source_sha,'zip_integrity':'Passed','deliverable_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [MD,PDF,ZIP]}}
with (OUT/'内容与文件核验记录.json').open('x',encoding='utf-8') as file:json.dump(report,file,ensure_ascii=False,indent=2)
print(json.dumps({'pages':28,'figures':27,'cycle_rank':6,'numerical_tables_preserved':True,'same_page_images':same,'changed_page_images':changed,'previous_versions_preserved':True},ensure_ascii=False))
