from pathlib import Path
from collections import Counter
import sys,json,re,hashlib

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'谱图文本提取'/'分析工具包'))
from PIL import Image,ImageOps,ImageDraw,ImageFont
OUT=ROOT/'内部复习本'/'v001';QA=OUT/'_制作核验'
MD=OUT/'解谱内部复习本_从碳氢谱到六环结构_v001.md'
text=MD.read_text(encoding='utf-8')
source=(ROOT/'解谱作业_正推稿'/'v030'/'解谱作业_C13与立体图修订稿_v030.md').read_text(encoding='utf-8')
source_tables=re.findall(r'(?:^\|[^\n]*\n)+',source,re.M)
for header in ['标签','编号与碳标签']:
    table=next(g.strip() for g in source_tables if g.startswith('| '+header+' |'))
    assert table in text,header
data=json.loads((ROOT/'立体图视角工作台_v030'/'全部图号与模型.json').read_text(encoding='utf-8'))['models']['full']
atoms=data['atoms'];bonds=data['bonds'];labels={a['label']:i for i,a in enumerate(atoms)}
graph={i:[] for i in range(len(atoms))};orders={i:0 for i in range(len(atoms))}
for b in bonds:
    graph[b['a']].append(b['b']);graph[b['b']].append(b['a'])
    orders[b['a']]+=b['order'];orders[b['b']]+=b['order']
elements=Counter(a['element'] for a in atoms)
assert elements=={'C':24,'H':35,'N':1,'O':5},elements
bound_h={a['label']:sum(atoms[j]['element']=='H' for j in graph[i]) for i,a in enumerate(atoms) if a['element']=='C'}
types=Counter(bound_h.values());assert types=={0:5,1:9,2:7,3:3},types
assert sum(bound_h.values())==32
for i,a in enumerate(atoms):
    assert orders[i]=={'C':4,'N':3,'O':2,'H':1}[a['element']],a['label']
heavy=[i for i,a in enumerate(atoms) if a['element']!='H'];heavy_edges=[b for b in bonds if b['a'] in heavy and b['b'] in heavy]
assert len(heavy)==30 and len(heavy_edges)==35
assert len(heavy_edges)-len(heavy)+1==6
paths=[['H18A','C18','C4'],['H18A','C18','C4','C3'],['H18A','C18','C4','C19'],['H18A','C18','C4','C5'],['H20','C20','C7','C6'],['H20','C20','N1','C19'],['H20','C20','N1','C21'],['H13','C13','C12','C11'],['H13','C13','C12','C16'],['H17A','C17','C16','C15'],['H17A','C17','C16','C12']]
for path in paths:
    assert all(labels[b] in graph[labels[a]] for a,b in zip(path,path[1:])),path
rings=[['C1','C2','C3','C4','C5','C10'],['C5','C6','C7','C20','C10'],['C7','C8','C9','C10','C20'],['C4','C5','C10','C20','N1','C19'],['C8','C9','C11','C12','C13','C14'],['C8','C15','C16','C12','C13','C14']]
for ring in rings:
    closed=ring+[ring[0]]
    assert all(labels[b] in graph[labels[a]] for a,b in zip(closed,closed[1:])),ring
assert abs((1.6617-1.6373)*400.13-9.763172)<1e-6
assert (2*24+2+1-35)/2==8
assert (2*4+2-8)/2==1
assert '{{' not in text
assert len(set(re.findall(r'练习(\d+)。',text)))==18
assert len(re.findall(r'^图\d+\s',text,re.M))==40
assert '教学模拟图' in text and '已知正确归属的核对' in text

font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
figures=sorted((OUT/'配图').glob('教学*.png'))
for batch in range(0,len(figures),4):
    sheet=Image.new('RGB',(1440,1800),'#edf1f4');draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(figures[batch:batch+4]):
        with Image.open(p) as im:thumb=ImageOps.contain(im,(1370,385))
        y=20+j*445;draw.text((30,y),p.stem,font=font,fill='#29475b')
        sheet.paste(thumb,((1440-thumb.width)//2,y+42+(385-thumb.height)//2))
    path=QA/('教学图总览_'+str(batch//4+1).zfill(2)+'.png')
    assert not path.exists();sheet.save(path)
record={'formula':dict(elements),'carbonTypesByAttachedH':dict(types),'carbonBoundH':sum(bound_h.values()),'heteroBoundH':elements['H']-sum(bound_h.values()),'heavyVertices':len(heavy),'heavyEdges':len(heavy_edges),'independentRings':6,'DBE':8,'verifiedBondPaths':paths,'verifiedRingRoutes':rings,'assignmentTablesExact':True,'exercises':18,'figures':40,'LatinCouplingCalculation_Hz':(1.6617-1.6373)*400.13}
(QA/'化学与教学内容核验.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in record.items() if k not in ['verifiedBondPaths','verifiedRingRoutes']},ensure_ascii=True))
