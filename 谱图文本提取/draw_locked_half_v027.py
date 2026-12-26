from pathlib import Path
import sys,ast,json,re,shutil
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for folder in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Polygon
from matplotlib.colors import to_rgb
from matplotlib import font_manager
from rdkit import Chem
OLD=ROOT/'解谱作业_正推稿'/'v026';OUT=OLD.parent/'v027';assert not OUT.exists();OUT.mkdir()
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    (OUT/folder).mkdir()
    for p in (OLD/folder).iterdir():
        if p.is_file():
            name=p.name
            if folder in ['配图','矢量原图','ChemDraw原稿']:name=re.sub(r'^图(\d+)_',lambda m:f'图{int(m.group(1))+(1 if int(m.group(1))>=27 else 0):02d}_',name)
            shutil.copy2(p,OUT/folder/name)
for name in ['times.ttf','timesbd.ttf','simhei.ttf']:font_manager.fontManager.addfont('C:/Windows/Fonts/'+name)
plt.rcParams.update({'font.family':['Times New Roman','SimHei'],'font.size':10,'svg.fonttype':'path','axes.unicode_minus':False})
INK='#294052';GRAY='#a0a8b0';BLUE='#287b99';AMBER='#b9812e';GOLD='#b68b21';GREEN='#39856b';PURPLE='#8663a7'
graph=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
original=ast.parse((DATA/'draw_chemical_schemes_v021i.py').read_text(encoding='utf-8'))
for name in ['corepos','hpos','offset','rear']:
    node=next(n for n in original.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets));exec(compile(ast.Module(body=[node],type_ignores=[]),'established_coordinates','exec'))
hpos[12]=(2.48,2.72)
tree=ast.parse((DATA/'draw_skeletal_alternatives_v026.py').read_text(encoding='utf-8'))
mol=Chem.MolFromMolBlock((DATA/'骨架排列核验_v026'/'加密采样'/'骨架排列_095.mol').read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
ids={a.GetAtomMapNum():a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum()}
labels={('N' if a.GetSymbol()=='N' else 'C'+str(a.GetAtomMapNum())):a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol()!='H'}
for n in [5,7,9,12,20]:labels['H'+str(n)]=next(a.GetIdx() for a in mol.GetAtomWithIdx(ids[n]).GetNeighbors() if a.GetSymbol()=='H')
xyz=np.array(mol.GetConformer().GetPositions());xyz-=xyz[[ids[n] for n in [4,5,7,10,20]]].mean(0)
raw={95:{'mol':mol,'ids':ids,'xyz':xyz,'aligned':xyz,'labels':labels}}
shared={frozenset(('C5','C10')),frozenset(('C10','C20'))}
display=['C'+str(n) for n in list(range(1,11))+[18,19,20]]+['N','H5','H7','H20']
def color(n):
    if n.startswith('H'):return GOLD
    if n=='N':return BLUE
    return GRAY if n in ['C8','C9'] else GREEN
def edgecolor(a,b):
    def norm(n):return 'C'+str(n) if isinstance(n,int) else n
    a,b=norm(a),norm(b)
    if a.startswith('H') or b.startswith('H'):return GOLD
    if a in ['C8','C9'] or b in ['C8','C9']:return GRAY
    return PURPLE if frozenset((a,b)) in shared else BLUE if 'N' in [a,b] else GREEN
for name in ['cross','camera','edge_list']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name) if name!='cross' else next(n for n in original.body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),'reused_drawing_math','exec'))
class Refine(ast.NodeTransformer):
    def __init__(self,kind):self.kind=kind
    def visit_Assign(self,node):
        self.generic_visit(node)
        targets=[n.id for n in node.targets if isinstance(n,ast.Name)]
        if 'col' in targets and isinstance(node.value,ast.IfExp):node.value=ast.parse('edgecolor(a,b)',mode='eval').body
        if self.kind=='spatial' and 'labels' in targets:node.value=ast.parse("['H5','H7','H20','N','C4','C5','C7','C8','C9','C10','C18','C20']",mode='eval').body
        if self.kind=='line_drawing' and 'edges' in targets:
            extra=ast.parse("edges=[(a,b) for a,b in edges if a in set(list(range(1,11))+[18,19,20,'N','H5','H7','H20']) and b in set(list(range(1,11))+[18,19,20,'N','H5','H7','H20'])]").body[0]
            return [node,extra]
        return node
    def visit_For(self,node):
        self.generic_visit(node)
        if self.kind=='line_drawing' and isinstance(node.target,ast.Name) and node.target.id=='n':
            if isinstance(node.iter,ast.Name) and node.iter.id=='hs':node.body.insert(0,ast.parse('if n not in [5,7,20]:continue').body[0])
            elif isinstance(node.iter,ast.List) and any(isinstance(x,ast.Constant) and x.value==12 for x in node.iter.elts):node.iter.elts=[x for x in node.iter.elts if not isinstance(x,ast.Constant) or x.value!=12]
        return node
for name in ['line_drawing','spatial']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name);node=Refine(name).visit(node);mod=ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[]));exec(compile(mod,'locked_core_figure','exec'))
def score(R):
    item=raw[95];pos=np.array([xyz[labels[n]]@R for n in display]);lut={n:i for i,n in enumerate(display)};ii,jj=np.triu_indices(len(pos),1)
    value=float(np.sum(np.maximum(0,.58-np.linalg.norm(pos[ii,:2]-pos[jj,:2],axis=1))**2)*30)
    for a,b,_ in edge_list(item):
        p,q=pos[lut[a],:2],pos[lut[b],:2];v=q-p;value+=max(0,.8-np.linalg.norm(v))**2*20
        t=(pos[:,:2]-p)@v/(v@v+1e-12);d=np.linalg.norm(pos[:,:2]-p-t[:,None]*v,axis=1);valid=(t>.1)&(t<.9);valid[[lut[a],lut[b]]]=False;value+=float(np.sum(np.maximum(0,.2-d[valid])**2)*22)
    return value
trials=[]
for k in range(1100):
    z=1-2*(k+.5)/1100;t=k*np.pi*(3-np.sqrt(5));r=np.sqrt(1-z*z);R=camera([r*np.cos(t),r*np.sin(t),z]);trials.append((score(R),R))
selected=[]
for value,R in sorted(trials,key=lambda x:x[0]):
    if all(abs(R[:,2]@s[:,2])<.55 for s in selected):selected.append(R)
    if len(selected)==3:break
fig=plt.figure(figsize=(7.08,6.75),facecolor='white')
fig.text(.02,.96,'共同闭环固定的含氮侧骨架',fontsize=11.5,color=INK)
line_drawing(fig.add_axes([.01,.51,.46,.37]),95)
for j,(axes,title) in enumerate([([.50,.51,.49,.37],'空间视角 A'),([.01,.105,.48,.35],'空间视角 B'),([.51,.105,.48,.35],'空间视角 C')]):
    R=selected[j];spatial(fig.add_axes(axes),95);fig.text(axes[0]+.02,axes[1]+axes[3]+.005,title,fontsize=10,color=INK)
fig.text(.025,.885,'固定的相对组合：C4、C5、C7、C10、C20',fontsize=9.3,color=GREEN)
fig.text(.02,.059,'紫色追踪共用的 C5–C10–C20；蓝色定位氮；金色突出骨架氢。',fontsize=9,color=INK)
fig.text(.02,.019,'灰色 C8–C9 标明与 [2.2.2] 单元的交接处，其取向在后图中比较。',fontsize=9,color=INK)
stem='图27_共同闭环固定的含氮侧骨架'
for folder,ext in [('配图','.png'),('矢量原图','.svg')]:fig.savefig(OUT/folder/(stem+ext),dpi=340,facecolor='white')
plt.close(fig)
with (OUT/'已锁定骨架配图核验_v027.json').open('x',encoding='utf-8') as f:json.dump({'source_assignment':95,'locked_carbon_sites':[4,5,7,10,20],'boundary_carbon_sites':[8,9],'shared_path':[5,10,20],'rotations':[R.tolist() for R in selected],'relative_scope':'Within the fixed spectrum-derived connectivity and low-distortion short-bridge family. Does not assign absolute configuration or oxygen substituent faces.','original_drawings_preserved':True},f,ensure_ascii=False,indent=2)
print('Saved v027 with the isolated locked-core figure and 49 total figures.')
