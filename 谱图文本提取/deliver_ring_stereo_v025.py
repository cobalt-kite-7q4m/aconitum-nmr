from pathlib import Path
import sys,json,re,hashlib,zipfile
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v025';OLD=OUT.parent/'v024';BASE=OUT.parent/'v022'
sys.path.insert(0,str(DATA/'分析工具包'))
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader
record=json.loads((OUT/'版本记录_v025.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((OLD/p).read_bytes()).hexdigest()==digest for p,digest in record['previousHashes'].items())
asset_count=0
for folder in ['配图','矢量原图','ChemDraw原稿','原有二维图','原有二维矢量图','三维模型']:
    for p in (BASE/folder).iterdir():
        if not p.is_file():continue
        name=p.name
        if folder in ['配图','矢量原图','ChemDraw原稿']:name=re.sub(r'^图(\d+)_',lambda m:f"图{int(m.group(1))+(4 if int(m.group(1))>=25 else 0):02d}_",name)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==hashlib.sha256((OUT/folder/name).read_bytes()).hexdigest();asset_count+=1
md=OUT/'解谱作业_环系与立体约束稿_v025_正式稿.md';pdf=OUT/'解谱作业_环系与立体约束稿_v025_正式稿.pdf'
old_md=(BASE/'解谱作业_二维三维融合稿_v022.md').read_text(encoding='utf-8');text=md.read_text(encoding='utf-8')
def assignments(t):return {line.split('|')[1].strip():[p.strip() for p in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert len(assignments(text))==24 and assignments(text)==assignments(old_md)
reader=PdfReader(pdf);qa=OUT/'排版核验_正式稿';pages=sorted(qa.glob('page-*.png'));assert len(pages)==len(reader.pages)==43
captions=[];page_index=[]
for i,page in enumerate(reader.pages,1):
    t=page.extract_text() or '';found=[int(n) for n in re.findall(r'^图\s*(\d+)',t,re.M)];captions.extend(found);page_index.append({'page':i,'captions':found,'characters':len(t)})
    assert len(t)>60 and not any(l.strip().startswith(tuple('，；：。？！')) for l in t.splitlines())
assert captions==list(range(1,45))
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for start in range(0,len(pages),12):
    current=pages[start:start+12];sheet=Image.new('RGB',(1740,((len(current)+2)//3)*785),'#edf1f4');draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(current):
        im=Image.open(p).convert('RGB');im.thumbnail((560,750));x=(j%3)*580+10;y=(j//3)*785+30;sheet.paste(im,(x,y));draw.text((x,y-24),f'PAGE {start+j+1}',font=font,fill='#334455')
    dest=qa/f'contact-{start+1:02d}-{start+len(current):02d}.png';assert not dest.exists();sheet.save(dest)
check={'pages':43,'figures':44,'tables':7,'newDiagrams':[25,26,27,28],'newDiagramPages':{n:next(p['page'] for p in page_index if n in p['captions']) for n in [25,26,27,28]},'originalAssetsUnchanged':asset_count,'numericalAssignmentsUnchanged':True,'oldVersionPreserved':True,'pageCaptionIndex':page_index}
with (OUT/'交付核验_v025.json').open('x',encoding='utf-8') as f:json.dump(check,f,ensure_ascii=False,indent=2)
with (OUT/'阅读说明_v025.txt').open('x',encoding='utf-8') as f:f.write('正文正式稿共 43 页、44 幅图、7 张表。\n\n第24–27页在环系分析结束后展开立体约束：中央 [2.2.1] 短桥、含氮 [3.3.1] 单元、含氧 [2.2.2] 桥笼，随后用全分子标记和 C11 局部取向示意说明后续读谱任务。\n\n三组三桥各贡献两条独立闭合关系，合计六个独立环。绿色位置受短桥及含氮闭环共同约束，橙色位置用于核对桥笼间的相对取向，紫色位点标出含氧取代基的朝向任务。C8、C12 在含氧单元内部按共同三桥处理，其整体朝向继续由谱学核对。\n\n后面的 NOESY、耦合分析及原有二维/三维对照图继续保留。原题数值和全部碳氢归属不变。正文与图号已经衔接，所有旧版本保留。\n')
archive=OUT/'解谱作业_环系与立体约束图文包_v025.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr(md.name,text.replace(OUT.as_posix()+'/',''));z.write(pdf,pdf.name)
    for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
        for p in sorted((OUT/folder).iterdir()):
            if p.is_file():z.write(p,str(p.relative_to(OUT)))
    for name in ['使用说明.txt','阅读说明_v025.txt']:z.write(OUT/name,name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None;files=z.namelist()
    assert sum(n.startswith('配图/') and n.endswith('.png') for n in files)==44
    assert sum(n.endswith('.cif') for n in files)==12
    assert not any('内部' in n or '核验' in n for n in files)
print(json.dumps({'pages':43,'figures':44,'newDiagramPages':check['newDiagramPages'],'archiveFiles':len(files),'numericalAssignmentsUnchanged':True},ensure_ascii=True))
