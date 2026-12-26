from pathlib import Path
import sys,json,ast,re,hashlib,shutil
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Polygon
from matplotlib.colors import to_rgb
from matplotlib import font_manager
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
OLD=ROOT/'解谱作业_正推稿'/'v023';OUT=OLD.parent/'v024';assert not OUT.exists();OUT.mkdir()
hashes={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    (OUT/folder).mkdir()
    for p in (OLD/folder).iterdir():
        if p.is_file() and not p.name.startswith('图28_环约束与后续读谱任务'):shutil.copy2(p,OUT/folder/p.name)
graph=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
INK='#2b4353';GREEN='#328b6b';AMBER='#bd8730';PURPLE='#8866ac';GOLD='#c29228'
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':['Microsoft YaHei','Arial'],'font.size':10,'svg.fonttype':'path','pdf.fonttype':42,'axes.unicode_minus':False})
source=(DATA/'ring_stereo_bridge_v023.py').read_text(encoding='utf-8')
start=source.index('# Reuse the approved line drawing');end=source.index("with (OUT/'桥笼路径与手性位置核验_v023.json')",start)
code=source[start:end]
code=code.replace("OLD.parent/'v021'","OLD.parent/'v021'")
code=code.replace('绿色节点受短桥与含氮闭环成组约束。','绿色节点随短桥与含氮闭环共同受到约束。')
code=code.replace('橙色节点的单元配合继续由谱学定位。','橙色节点用于判断两组桥笼的相对取向。')
exec(compile(code,'polished_ring_stereo_map','exec'))
text=(OLD/'解谱作业_环系与立体约束稿_v023_正式稿.md').read_text(encoding='utf-8').replace(OLD.as_posix()+'/',OUT.as_posix()+'/')
text=text.replace('相对配合','相对取向').replace('整组含氧桥笼相对于中央桥笼的配合','整组含氧桥笼相对于中央桥笼的取向').replace('两组框架的配合','两组框架的相对取向')
text=text.replace('这些位置在多环体系中相互牵动，适合按桥笼单元展开。','这些位置在多环体系中相互牵动，我们据此按桥笼单元分别展开。')
text=text.replace('绿色节点属于受中央短桥和含氮闭环成组约束的骨架组合','绿色节点表示受到中央短桥和含氮闭环共同限制的骨架位置')
text=text.replace('其中 C8、C12 在含氧单元内部已按成组约束处理','其中 C8、C12 在含氧单元内部由三条桥共同约束')
text=text.replace('讨论氢仍用金色表示','两幅局部示意中的氢均用金色表示')
assert len(re.findall(r'^!\[',text,re.M))==44
with (OUT/'解谱作业_环系与立体约束稿_v024_正式稿.md').open('x',encoding='utf-8') as f:f.write(text)
report=json.loads((OLD/'桥笼路径与手性位置核验_v023.json').read_text(encoding='utf-8'))
with (OUT/'桥笼路径与手性位置核验_v024.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
with (OUT/'版本记录_v024.json').open('x',encoding='utf-8') as f:json.dump({'version':'v024','previous':'v023','previousHashes':hashes,'figures':44,'newRingConstraintFigures':[25,26,27,28],'previousVersionPreserved':True,'changes':'Polished descriptions of relative orientation and the stage-specific legend; structure, paths and data unchanged.'},f,ensure_ascii=False,indent=2)
for p in (OLD/'三维模型').glob('*.cif'):assert hashlib.sha256(p.read_bytes()).hexdigest()==hashlib.sha256((OUT/'三维模型'/p.name).read_bytes()).hexdigest()
with (OUT/'使用说明.txt').open('x',encoding='utf-8') as f:f.write((OLD/'使用说明.txt').read_text(encoding='utf-8').replace('v023','v024'))
assert hashes=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
source=(DATA/'typeset_manuscript_v023_formal.py').read_text(encoding='utf-8').replace('v023','v024')
with (DATA/'typeset_manuscript_v024_formal.py').open('x',encoding='utf-8') as f:f.write(source)
private=DATA/'内部复核记录'/'v024';private.mkdir()
with (private/'环系约束及文字复核_v024.md').open('x',encoding='utf-8') as f:
    f.write((DATA/'内部复核记录'/'v023'/'环系约束与论证边界_v023.md').read_text(encoding='utf-8').replace('# v023','# v024',1)+'\n\nv024 进一步将“相对配合”等概括性表述改为两个桥笼的相对取向，图例相应说明。本轮没有加强任何实验结论，模型与桥路保持 v023。\n')
print('Saved the language and legend refinement separately as v024.')
