from pathlib import Path
import json,re,shutil,hashlib
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OLD=ROOT/'解谱作业_正推稿'/'v024';OUT=OLD.parent/'v025'
assert not OUT.exists();OUT.mkdir()
before={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:shutil.copytree(OLD/folder,OUT/folder)
text=(OLD/'解谱作业_环系与立体约束稿_v024_正式稿.md').read_text(encoding='utf-8').replace(OLD.as_posix()+'/',OUT.as_posix()+'/')
extra='这三组桥连单元也把六个独立环重新组织了起来。每组三条桥两两能够围成三个闭合路线，选出其中两个后，第三个就由前两个组合得到，因此这一组三桥提供两条独立环路。中央短桥与含氮单元共用 C5–C10–C20 这段路径，含氧单元与中央短桥共用 C8–C9；这些共用段各自都只是一段链。三组单元各提供两条独立闭合关系，合计 2+2+2=6，与图24列出的六条独立环路一致。我们由此在同一张连接图中对应了环数、桥连组织方式和接下来要处理的立体位置。'
needle='四个含氧 CH 则承担另一类立体任务。';assert text.count(needle)==1;text=text.replace(needle,extra+'\n\n'+needle,1)
with (OUT/'解谱作业_环系与立体约束稿_v025_正式稿.md').open('x',encoding='utf-8') as f:f.write(text)
record=json.loads((OLD/'桥笼路径与手性位置核验_v024.json').read_text(encoding='utf-8'))
sets=[]
for unit in record['units']:
    edges={frozenset((a,b)) for path in unit['paths'] for a,b in zip(path[:-1],path[1:])};nodes={n for path in unit['paths'] for n in path}
    assert len(edges)-len(nodes)+1==2;sets.append((nodes,edges))
sharedAN=sets[0][1]&sets[1][1];sharedAB=sets[0][1]&sets[2][1]
assert sharedAN=={frozenset((5,10)),frozenset((10,20))}
assert sharedAB=={frozenset((8,9))}
nodes=set().union(*(s[0] for s in sets));edges=set().union(*(s[1] for s in sets));assert len(edges)-len(nodes)+1==6
record['cycleComposition']={'cyclesPerUnit':[2,2,2],'combinedCycleRank':6,'sharedCentralNitrogenPath':[5,10,20],'sharedCentralOxygenPath':[8,9]}
with (OUT/'桥笼路径与手性位置核验_v025.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
with (OUT/'版本记录_v025.json').open('x',encoding='utf-8') as f:json.dump({'version':'v025','previous':'v024','previousHashes':before,'figures':44,'ringConstraintFigures':[25,26,27,28],'oldVersionPreserved':True,'cycleCompositionVerified':True},f,ensure_ascii=False,indent=2)
with (OUT/'使用说明.txt').open('x',encoding='utf-8') as f:f.write((OLD/'使用说明.txt').read_text(encoding='utf-8').replace('v024','v025')+'\n三组三桥分别贡献两个独立环，共用段都是链，因此总环数为 2+2+2=6。正文在含氧桥笼示意后补充了这一对应。\n')
source=(DATA/'typeset_manuscript_v024_formal.py').read_text(encoding='utf-8').replace('v024','v025')
with (DATA/'typeset_manuscript_v025_formal.py').open('x',encoding='utf-8') as f:f.write(source)
private=DATA/'内部复核记录'/'v025';private.mkdir()
with (private/'环系约束与环数复核_v025.md').open('x',encoding='utf-8') as f:f.write((DATA/'内部复核记录'/'v024'/'环系约束及文字复核_v024.md').read_text(encoding='utf-8').replace('# v024','# v025',1)+'\n\n新增三组三桥的环数关系：各子图 E−V+1=2；中央与含氮单元共有两条边组成的树路径，中央与含氧单元共有 C8–C9 单边，含氮与含氧单元无公共边。合并三组路径后的子图独立环数为6，与整分子重原子环数相符。所有立体证据限定沿用上一版。\n')
assert before=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
print('Saved v025 with the checked 2+2+2 cycle composition; older versions remain intact.')
