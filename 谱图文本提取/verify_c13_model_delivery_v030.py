from pathlib import Path
import sys,json,re,hashlib,collections
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v030';OLD=OUT.parent/'v028'
for folder in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import gemmi,numpy as np
from PIL import Image,ImageChops,ImageOps,ImageDraw,ImageFont
payload=json.loads((OUT/'模型与视角'/'全部图号与模型.json').read_text(encoding='utf-8'));results=[]
for s in payload['scenes']:
    m=payload['models'][s['model']];p=OUT/'模型与视角'/s['cifFile'];block=gemmi.cif.read_string(p.read_text(encoding='ascii')).sole_block();rows=block.find(['_atom_site_label','_atom_site_type_symbol','_atom_site_Cartn_x','_atom_site_Cartn_y','_atom_site_Cartn_z']);labels=[r[0] for r in rows];xyz=np.array([[float(r[j]) for j in [2,3,4]] for r in rows]);expected=np.array([a['xyz'] for a in m['atoms']])@np.array(s['rotationMatrix']);expected=expected-expected.mean(0)+10
    assert labels==[a['label'] for a in m['atoms']];error=float(np.max(np.abs(xyz-expected)));assert error<1e-6
    marked=list(block.find_values('_discussion_atom_label'));assert set(marked)==set(s['focus']+s['route'])
    names={a['label']:i for i,a in enumerate(m['atoms'])};edges={frozenset((m['atoms'][b['a']]['label'],m['atoms'][b['b']]['label'])) for b in m['bonds']};assert all(frozenset((a,b)) in edges for a,b in zip(s['route'][:-1],s['route'][1:]))
    assert abs(np.linalg.det(np.array(s['rotationMatrix']))-1)<1e-7
    formula=dict(collections.Counter(a['element'] for a in m['atoms']));assert formula==({'C':22,'H':33,'N':1} if s['model'].startswith('parent') else {'C':24,'H':35,'N':1,'O':5})
    results.append({'id':s['id'],'atoms':len(labels),'marked_atoms':marked,'coordinate_roundtrip_error_A':error})
md=OUT/'解谱作业_C13与立体图修订稿_v030.md';oldmd=OLD/'解谱作业_论文叙述与环系比较稿_v028_正式稿.md';text=md.read_text(encoding='utf-8');old=oldmd.read_text(encoding='utf-8')
assert text.split('## 第六部分')[0]==old.split('## 第六部分')[0].replace(OLD.as_posix()+'/',OUT.as_posix()+'/')
def numbers(s):return {l.split('|')[1].strip():[c.strip() for c in l.split('|')[2:5]] for l in s.splitlines() if re.match(r'^\| C\d+（',l)}
assert len(numbers(text))==24 and numbers(text)==numbers(old)
report=json.loads((OUT/'排版检查记录_v030.json').read_text(encoding='utf-8'));assert report['figures']==49 and report['tables']==8 and not report['Latin_digits_outside_Times']
pages=sorted((OUT/'排版核验').glob('page-*.png'));assert len(pages)==report['pages'];changed=[]
for i,p in enumerate(pages,1):
    oldp=OLD/'排版核验_正式稿'/p.name
    if not oldp.exists():changed.append(i);continue
    with Image.open(p) as a,Image.open(oldp) as b:
        if a.size!=b.size or ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():changed.append(i)
font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',18)
for start in range(0,len(changed),6):
    group=changed[start:start+6];sheet=Image.new('RGB',(960,710*3),'#e4e8eb');draw=ImageDraw.Draw(sheet)
    for j,n in enumerate(group):
        with Image.open(pages[n-1]) as im:
            im=ImageOps.contain(im,(460,665));x=(j%2)*480+(480-im.width)//2;y=(j//2)*710+30;sheet.paste(im,(x,y));draw.text(((j%2)*480+16,(j//2)*710+5),str(n),font=font,fill='#253d4d')
    target=OUT/'排版核验'/f'changed_{start//6+1}.png';assert not target.exists();sheet.save(target)
with (OUT/'模型与文稿核验_v030.json').open('x',encoding='utf-8') as f:json.dump({'models':len(payload['models']),'scenes':len(payload['scenes']),'scene_roundtrip':results,'first_five_sections_unchanged':True,'all_24_numerical_rows_unchanged':True,'changed_render_pages':changed,'pages':len(pages),'fonts_verified':True,'web_features':'See 预览核验/工作台功能核验.json'},f,ensure_ascii=False,indent=2)
print(json.dumps({'pages':len(pages),'model_count':len(payload['models']),'scene_count':len(results),'changed_pages':changed,'unchanged_original_pages':len(pages)-len(changed),'cif_roundtrip_and_focus_markers_verified':True},ensure_ascii=True))
