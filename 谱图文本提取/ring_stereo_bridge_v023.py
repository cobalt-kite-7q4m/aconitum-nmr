from pathlib import Path
import sys,json,math,ast,hashlib,shutil,re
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
OLD=ROOT/'解谱作业_正推稿'/'v022';OUT=OLD.parent/'v023'
assert not OUT.exists();OUT.mkdir()
previous={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:(OUT/folder).mkdir()
source=json.loads((OLD.parent/'NOE立体配图_v011'/'模型基准.json').read_text(encoding='utf-8'))
xyz=np.array([a['xyz'] for a in source['atoms']]);lookup={a['label']:i for i,a in enumerate(source['atoms'])}
graph=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
def index(node):return lookup['N1' if node=='N' else 'C'+str(node)]
def label(node):return 'N' if node=='N' else 'C'+str(node)
def key(edge):return frozenset(edge)
all_edges={key(e) for e in graph['edges']}
units=[
 {'number':25,'stem':'图25_中央短桥的三条闭合路径','ends':[10,7], 'paths':[[10,5,6,7],[10,9,8,7],[10,20,7]],'bridgeNumbers':[2,2,1],'note':'两条桥各含两个内部原子，短桥只含 C20 一个内部原子。'},
 {'number':26,'stem':'图26_含氮闭环使骨架位置联动','ends':[4,10],'paths':[[4,3,2,1,10],[4,19,'N',20,10],[4,5,10]],'bridgeNumbers':[3,3,1],'note':'C4 与 C10 由三条路径共同连接；含氮路径把 C19、氮、C20 纳入闭合。'},
 {'number':27,'stem':'图27_含氧桥笼内部的成组约束','ends':[8,12],'paths':[[8,9,11,12],[8,14,13,12],[8,15,16,12]],'bridgeNumbers':[2,2,2],'note':'三条桥各含两个内部原子，C8、C12 共同承担这组三桥的两端。'},
]
PATH_COLORS=['#287b99','#389479','#936aaf'];INK='#2b4353';GREEN='#328b6b';AMBER='#bd8730';PURPLE='#8866ac';GOLD='#c29228'
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':['Microsoft YaHei','Arial'],'font.size':10,'svg.fonttype':'path','pdf.fonttype':42,'axes.unicode_minus':False})

def camera(direction):
    d=np.array(direction,float);d/=np.linalg.norm(d)
    up=np.array([0.,0.,1.]) if abs(d[2])<.9 else np.array([0.,1.,0.])
    right=np.cross(up,d);right/=np.linalg.norm(right)
    return np.column_stack([right,np.cross(d,right),d])

def choose_camera(unit):
    nodes=list(dict.fromkeys(n for path in unit['paths'] for n in path));pos=np.array([xyz[index(n)] for n in nodes]);edges=[(nodes.index(a),nodes.index(b)) for path in unit['paths'] for a,b in zip(path[:-1],path[1:])]
    pair=np.triu_indices(len(nodes),1);trials=[]
    for k in range(700):
        z=1-2*(k+.5)/700;theta=k*np.pi*(3-np.sqrt(5));r=np.sqrt(1-z*z);rot=camera([r*np.cos(theta),r*np.sin(theta),z]);p=pos@rot
        distances=np.linalg.norm(p[pair[0],:2]-p[pair[1],:2],axis=1)
        score=float(np.sum(np.maximum(0,.65-distances)**2)*25)
        for a,b in edges:score+=max(0,.9-np.linalg.norm(p[a,:2]-p[b,:2]))**2*15
        for a,b in edges:
            v=p[b,:2]-p[a,:2];t=((p[:,:2]-p[a,:2])@v)/(v@v+1e-12);distance=np.linalg.norm(p[:,:2]-p[a,:2]-t[:,None]*v,axis=1);valid=(t>.1)&(t<.9);valid[[a,b]]=False
            score+=float(np.sum(np.maximum(0,.23-distance[valid])**2)*20)
        score+=max(0,2.0-np.linalg.norm(p[nodes.index(unit['ends'][1]),:2]-p[nodes.index(unit['ends'][0]),:2]))**2*10
        trials.append((score,rot))
    score,rot=min(trials,key=lambda item:item[0]);v=(xyz[index(unit['ends'][1])]-xyz[index(unit['ends'][0])])@rot
    angle=math.atan2(v[1],v[0]);roll=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]])
    return rot@roll,score

def topo(ax,unit):
    positions={unit['ends'][0]:np.array([0.,0.]),unit['ends'][1]:np.array([5.5,0.])}
    for path,height,color in zip(unit['paths'],[1.23,-1.23,0.],PATH_COLORS):
        for j,node in enumerate(path[1:-1],1):positions[node]=np.array([5.5*j/(len(path)-1),height])
        for a,b in zip(path[:-1],path[1:]):
            p,q=positions[a],positions[b];ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=1.65,zorder=1)
    for node,pos in positions.items():
        endpoint=node in unit['ends'];color=INK if endpoint else PATH_COLORS[next(i for i,path in enumerate(unit['paths']) if node in path[1:-1])]
        ax.add_patch(Circle(pos,.105,facecolor=color,edgecolor='white',lw=.6,zorder=3))
        offset=np.array([-.22 if node==unit['ends'][0] else .22 if node==unit['ends'][1] else 0.,-.34 if pos[1]<-.5 else .34])
        ax.text(*(pos+offset),label(node),fontsize=11,ha='center',va='center',color=color,bbox={'facecolor':'white','edgecolor':'none','pad':.3},zorder=4)
    ax.set_xlim(-.7,6.2);ax.set_ylim(-1.95,1.98);ax.set_aspect('equal');ax.axis('off')

def spatial(ax,unit,rot):
    nodes=list(dict.fromkeys(n for path in unit['paths'] for n in path));positions={n:xyz[index(n)]@rot for n in nodes};edges=[];colors={}
    for path,col in zip(unit['paths'],PATH_COLORS):
        for n in path[1:-1]:colors[n]=col
        for a,b in zip(path[:-1],path[1:]):edges.append((a,b,col))
    for n in unit['ends']:colors[n]=INK
    low=min(p[2] for p in positions.values());high=max(p[2] for p in positions.values());objects=[];rad=.095*1.4
    for i,(a,b,col) in enumerate(edges):
        p,q=positions[a],positions[b];v=q[:2]-p[:2];length=np.linalg.norm(v);cuts=[(0,rad/length),(1-rad/length,1)]
        for j,(c,d,_) in enumerate(edges):
            if i==j or len({a,b,c,d})<4:continue
            pp,qq=positions[c],positions[d];w=qq[:2]-pp[:2];delta=pp[:2]-p[:2];den=v[0]*w[1]-v[1]*w[0]
            if abs(den)<1e-8:continue
            t=(delta[0]*w[1]-delta[1]*w[0])/den;u=(delta[0]*v[1]-delta[1]*v[0])/den
            if 0<t<1 and 0<u<1 and p[2]+t*(q[2]-p[2])<pp[2]+u*(qq[2]-pp[2]):cuts.append((t-.09/length,t+.09/length))
        merged=[]
        for a0,b0 in sorted((max(0,a0),min(1,b0)) for a0,b0 in cuts):
            if merged and a0<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b0))
            else:merged.append((a0,b0))
        for j in range(len(merged)-1):
            lo,hi=merged[j][1],merged[j+1][0]
            if lo>=hi:continue
            for t0,t1 in zip(np.linspace(lo,hi,22)[:-1],np.linspace(lo,hi,22)[1:]):
                u=p+t0*(q-p);w=p+t1*(q-p);objects.append(((u[2]+w[2])/2,'bond',(u[:2],w[:2],col)))
    for n in nodes:objects.append((positions[n][2],'atom',n))
    for layer,(z,kind,item) in enumerate(sorted(objects,key=lambda x:x[0]),10):
        fade=.12*(1-(z-low)/(high-low+1e-9))
        if kind=='bond':
            a,b,col=item;rgb=np.array(to_rgb(col));ax.plot([a[0],b[0]],[a[1],b[1]],color=rgb+(1-rgb)*fade,lw=1.65*1.4,solid_capstyle='round',zorder=layer)
        else:
            p=positions[item][:2];rgb=np.array(to_rgb(colors[item]));r=rad*(1.13 if item=='N' else 1)
            ax.add_patch(Circle(p,r,facecolor=rgb+(1-rgb)*fade,edgecolor='white',lw=.4,zorder=layer));ax.add_patch(Circle(p+[-r*.25,r*.30],r*.32,facecolor='white',alpha=.30,edgecolor='none',zorder=layer+.1))
    placed=[];points=np.array([p[:2] for p in positions.values()])
    for node in unit['ends']+[n for n in nodes if n not in unit['ends']]:
        origin=positions[node][:2];trials=[]
        for radius in [.33,.46,.62,.8]:
            for angle in np.linspace(0,2*np.pi,24,endpoint=False):
                p=origin+radius*np.array([np.cos(angle),np.sin(angle)]);cost=radius*.08
                cost+=float(np.sum(np.maximum(0,.40-np.linalg.norm(points-p,axis=1))**2)*20)
                cost+=sum(max(0,.63-np.linalg.norm(p-q))**2*25 for q in placed)
                for a,b,_ in edges:
                    start=positions[a][:2];v=positions[b][:2]-start;t=np.clip(((p-start)@v)/(v@v+1e-12),0,1)
                    cost+=max(0,.19-np.linalg.norm(p-start-t*v))**2*10
                trials.append((cost,p))
        p=min(trials,key=lambda x:x[0])[1];placed.append(p)
        ax.plot([origin[0],p[0]],[origin[1],p[1]],color='#94a5af',lw=.55,zorder=10000)
        ax.text(*p,label(node),fontsize=10.5,ha='center',va='center',color=colors[node],weight='bold' if node in unit['ends'] else 'normal',bbox={'facecolor':'white','edgecolor':'none','pad':.3},zorder=10001)
    bound=np.array([*points,*placed]);low=bound.min(axis=0)-.30;high=bound.max(axis=0)+.30
    ax.set_xlim(low[0],high[0]);ax.set_ylim(low[1],high[1]);ax.set_aspect('equal');ax.axis('off')

for unit in units:
    internal=[set(p[1:-1]) for p in unit['paths']]
    assert all(p[0]==unit['ends'][0] and p[-1]==unit['ends'][1] for p in unit['paths'])
    assert all(not a&b for i,a in enumerate(internal) for b in internal[i+1:])
    assert all(key((a,b)) in all_edges for p in unit['paths'] for a,b in zip(p[:-1],p[1:]))
    assert [len(p)-2 for p in unit['paths']]==unit['bridgeNumbers']
    rot,score=choose_camera(unit);assert abs(np.linalg.det(rot)-1)<1e-9
    unit['rotationMatrix']=rot.tolist();unit['projectionScore']=score
    fig=plt.figure(figsize=(7.08,4.25),facecolor='white')
    fig.text(.02,.94,'按连接展开三条桥',fontsize=10,color='#5f7889');fig.text(.52,.94,'同一组连接的空间示意',fontsize=10,color='#5f7889')
    topo(fig.add_axes([.01,.24,.48,.63]),unit);spatial(fig.add_axes([.515,.20,.475,.69]),unit,rot)
    fig.text(.02,.115,unit['note'],fontsize=9.1,color=INK)
    fig.text(.02,.048,'三种颜色分别追踪三条桥；这组图先呈现闭环关系。',fontsize=8.5,color='#697f8e')
    fig.savefig(OUT/'配图'/(unit['stem']+'.png'),dpi=320,facecolor='white');fig.savefig(OUT/'矢量原图'/(unit['stem']+'.svg'),facecolor='white');plt.close(fig)

# Reuse the approved line drawing, with the four C-O bonds left unspecified at this stage.
tree=ast.parse((DATA/'draw_chemical_schemes_v021i.py').read_text(encoding='utf-8'))
for variable in ['corepos','hpos','offset','rear']:
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==variable for t in n.targets))
    exec(compile(ast.Module(body=[node],type_ignores=[]),'approved_layout_constants','exec'))
model=graph;letters={v:k for k,v in graph['letter_to_structural_number'].items()}
full=Chem.MolFromMolBlock((OLD.parent/'v021'/'适配模型'/'本题结构_CIF核心适配模型.mol').read_text(encoding='utf-8'),removeHs=False);Chem.AssignStereochemistryFrom3D(full,replaceExistingTags=True)
blue='#216e96'
for function in ['build','cross','diagram']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==function)
    code=ast.unparse(node)
    if function=='diagram':
        code=code.replace('style = None if planar else styles.get(frozenset((a, b)))',"style = 'wave' if planar and frozenset((a,b)) in {frozenset((1,'OAc')),frozenset((11,'O11')),frozenset((13,'O13')),frozenset((15,'O15'))} else None if planar else styles.get(frozenset((a,b)))")
    exec(compile(code,'approved_planar_map','exec'))

def local_site(ax,swapped=False):
    centre=np.array([0.,0.]);sites={'C9':np.array([-1.0,-.16]),'C12':np.array([.63,-.90]),'OH':np.array([.77,.83]),'H':np.array([-.55,.66])}
    for name,p in sites.items():
        color=GOLD if name=='H' else PURPLE if name=='OH' else INK
        v=p-centre;length=np.linalg.norm(v);end=centre+v*(1-.21/length);normal=np.array([-v[1],v[0]])/length
        style='line' if name.startswith('C') else ('hash' if (name=='OH')==swapped else 'solid')
        if style=='line':ax.plot([0,end[0]],[0,end[1]],lw=1.2,color=color)
        elif style=='solid':ax.add_patch(Polygon([centre,end+.065*normal,end-.065*normal],facecolor=color,edgecolor='none'))
        else:
            for t in np.linspace(.13,.79,7):
                p0=t*v;w=.073*t/.79;ax.plot([p0[0]-w*normal[0],p0[0]+w*normal[0]],[p0[1]-w*normal[1],p0[1]+w*normal[1]],lw=.85,color=color)
        ax.text(*p,name,ha='center',va='center',fontsize=10.2,color=color,weight='bold' if name=='H' else 'normal',bbox={'facecolor':'white','edgecolor':'none','pad':.4})
    ax.text(.19,-.06,'C11',fontsize=9,color=PURPLE,ha='left',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.5})
    ax.set_xlim(-1.3,1.05);ax.set_ylim(-1.2,1.15);ax.set_aspect('equal');ax.axis('off')

green=[4,5,7,10,20];amber=[8,9,12];purple=[1,11,13,15]
assert len(green+amber+purple)==len(set(green+amber+purple))==12
planar=Chem.MolFromSmiles(graph['planar_atom_mapped_SMILES'])
chiral=sorted(planar.GetAtomWithIdx(i).GetAtomMapNum() for i,s in Chem.FindMolChiralCenters(planar,includeUnassigned=True,useLegacyImplementation=False) if planar.GetAtomWithIdx(i).GetSymbol()=='C')
assert chiral==sorted(green+amber+purple)
stem='图28_环约束与后续读谱任务'
fig=plt.figure(figsize=(7.08,6.75),facecolor='white')
fig.text(.02,.965,'把立体分析的任务标回完整连接',fontsize=10.5,color=INK)
ax=fig.add_axes([.00,.22,.54,.69]);diagram(ax,planar=True,numbered=True)
for group,col in [(green,GREEN),(amber,AMBER),(purple,PURPLE)]:
    for n in group:ax.add_patch(Circle(corepos[n],.13,facecolor=(*to_rgb(col),.24),edgecolor=col,lw=1.1,zorder=0))
fig.text(.565,.87,'以 C11 为例比较 OH/H 的相对取向',fontsize=9,color=PURPLE)
local_site(fig.add_axes([.56,.57,.205,.27]),False);local_site(fig.add_axes([.78,.57,.205,.27]),True)
fig.text(.565,.535,'两图保留同一 C9–C11–C12 连接。',fontsize=9,color=INK)
fig.text(.565,.491,'OH/H 的朝向留到耦合与 NOE 分析。',fontsize=9,color=INK)
legend=[(GREEN,'绿色节点受短桥与含氮闭环成组约束。'),(AMBER,'橙色节点的单元配合继续由谱学定位。'),(PURPLE,'紫色位点的含氧取代基朝向待判别。')]
for j,(col,sentence) in enumerate(legend):
    y=.162-j*.050;fig.patches.append(Circle((.037,y+.006),.0055,transform=fig.transFigure,facecolor=col,edgecolor='none'));fig.text(.056,y,sentence,fontsize=9.2,color=INK)
fig.savefig(OUT/'配图'/(stem+'.png'),dpi=320,facecolor='white');fig.savefig(OUT/'矢量原图'/(stem+'.svg'),facecolor='white');plt.close(fig)

with (OUT/'桥笼路径与手性位置核验_v023.json').open('x',encoding='utf-8') as f:json.dump({'units':units,'carbonStereogenicSites':chiral,'rigidlyCoupledGroup':green,'interUnitPlacementGroup':amber,'oxygenSubstituentSites':purple,'interpretation':'Categories describe coupling and the next spectroscopic tasks, not independent absolute configurations. The spatial drawings are geometric illustrations of the already adopted model.','coordinateChanges':0},f,ensure_ascii=False,indent=2)

def renumber(name):
    return re.sub(r'^图(\d+)_',lambda m:f"图{int(m.group(1))+(4 if int(m.group(1))>=25 else 0):02d}_",name)
for folder in ['配图','矢量原图','ChemDraw原稿']:
    for p in (OLD/folder).iterdir():
        if p.is_file():shutil.copy2(p,OUT/folder/renumber(p.name))
for folder in ['原有二维图','原有二维矢量图','三维模型']:
    for p in (OLD/folder).iterdir():
        if p.is_file():shutil.copy2(p,OUT/folder/p.name)
old=(OLD/'解谱作业_二维三维融合稿_v022.md').read_text(encoding='utf-8')
lines=[]
for line in old.splitlines():
    match=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if match:
        destination=OUT/'配图'/renumber(Path(match.group(2)).name);assert destination.exists()
        lines.append(f'![{match.group(1)}]({destination.as_posix()})')
    else:lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(int(m.group(1))+(4 if int(m.group(1))>=25 else 0)),line))
text='\n'.join(lines)+'\n'
section=(DATA/'ring_stereo_transition_v023.md').read_text(encoding='utf-8').replace('@FIG@',(OUT/'配图').as_posix())
needle='## 第六部分 将空间相关放回完整骨架，说明取代基朝向'
assert needle in text;text=text.replace(needle,section.strip()+'\n\n'+needle,1)
first='平面结构完成后，各个碳的连接、乙酸酯的位置、含氮桥及三个羟基的位置已经落实。接下来，我们将 NOESY 中的氢区换成相应结构编号，比较它们在刚性骨架上的空间邻域。'
replacement='平面连接与环系约束梳理完成后，中央短桥、含氮闭环和含氧桥笼分别形成了成组的几何关系，几个单元的相对配合及含氧取代基朝向则成为继续读谱的任务。我们将 NOESY 中的氢区换成相应结构编号，先建立共同的骨架侧面参照，再比较这些氢在刚性骨架上的空间邻域。'
assert first in text;text=text.replace(first,replacement,1)
assert [int(n) for n in re.findall(r'^图(\d+)',text,re.M)]==list(range(1,45))
assert len(re.findall(r'^!\[',text,re.M))==44
def nums(t):return {line.split('|')[1].strip():[p.strip() for p in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert len(nums(text))==24 and nums(old)==nums(text)
with (OUT/'解谱作业_环系与立体约束稿_v023.md').open('x',encoding='utf-8') as f:f.write(text)
with (OUT/'使用说明.txt').open('x',encoding='utf-8') as f:f.write('v023 在环系连接完成后新增环约束分析与四幅示意图，再接入已有 NOESY 和耦合分析。\n\n图25、26、27从三条共同桥路展开中央短桥、含氮闭环、含氧桥笼；图28把成组约束、单元间待定位的朝向和四个含氧取代基任务标回完整连接。示意图的空间几何服务于路径观察，不先给各位置的 α/β 或 R/S 结论。\n\n既有二维/三维对照图、原有二维原图、可编辑草稿和十二个 CIF 保留。正文图号与交叉引用重新排序，总计四十四幅图。此前全部版本保留。\n')
assert previous=={str(p.relative_to(OLD)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.rglob('*') if p.is_file()}
with (OUT/'版本记录_v023.json').open('x',encoding='utf-8') as f:json.dump({'version':'v023','previous':'v022','previousFilesPreserved':True,'newFigures':[25,26,27,28],'figures':44,'numericalAssignmentsUnchanged':True,'previousHashes':previous,'figureMap':{n:n+4 if n>=25 else n for n in range(1,41)}},f,ensure_ascii=False,indent=2)
private=DATA/'内部复核记录'/'v023';private.mkdir()
with (private/'环系约束与论证边界_v023.md').open('x',encoding='utf-8') as f:
    f.write('# v023 内部复核\n\n新增桥笼路径直接从正文已建立的完整邻接图逐键核对：[2.2.1]式 C10/C7 单元、[3.3.1]式 C4/C10 含氮单元、[2.2.2]式 C8/C12 含氧单元。括号数字按内部原子数而不是边数计数，含氮路径把 N 算作一个内部原子。路径两两只共享端点；全分子十二个四面体手性碳由未标立体的分子图识别。\n\n本轮对“环约束”的表述是组内几何联动，不是由 HMBC/COSY 独立赋予全部手性中心。C4/C5/C7/C10/C20 是中央短桥与含氮闭环所牵动的骨架组合；C8/C12 在含氧三桥内联动，它们相对于中央框架的安排及 C9 朝向仍需整体谱学/模型核对。四个含氧 CH 的取代基取向继续在后文分析。没有给出一个纯拓扑唯一确定全部桥头构型的证明，也没有添加自动枚举所有异构体的公开论述。\n\nv015 的探索性样本在已固定 C1/C15 取向和 C18 参照的条件下得到 138 个构象，四类核心组合中的 C8/C12 可成组改变，C9 可分别改变，而 C4/C5/C7/C10/C20 相对标签保持一致。这些计算受初始固定条件和采样范围影响，不是完整枚举，不能将模型数目或计算失败用作严格排他性证据。公开稿因此只谈桥头组合与待继续读谱的位置。\n\n本轮没有补强 C8/C12 单元间相对配合的独立唯一证明；既有三维图仍使用已采用的完整模型。C13 的独立题谱未定状态保留。当前图25–27只绘子图几何并省略外围氢与官能团，图28的 C–O 采用波浪键，局部 C11 用两类相对取向示意，没有提前指定 α/β。\n\n术语复核采用 IUPAC 基本定义，不检索目标物或额外答案：\nhttps://goldbook.iupac.org/terms/view/I03055\nhttps://goldbook.iupac.org/terms/view/E02094/plain\nhttps://old.goldbook.iupac.org/html/R/R05260.html\n\n短桥几何的推断以正常价态与通常键角的闭环为条件。整体镜像保持环连接和相对关系，绝对构型仍需原文所述独立依据。新示意图沿用原近似模型，不是实验晶体结果。\n')
print(json.dumps({'version':'v023','figures':44,'newDiagrams':4,'carbonStereogenicSites':chiral,'oldFilesPreserved':True},ensure_ascii=True))
