from pathlib import Path
import sys,json,math,ast,shutil,hashlib
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for folder in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Polygon,FancyArrowPatch
from matplotlib.colors import to_rgb
from matplotlib import font_manager
from rdkit import Chem
OLD=ROOT/'解谱作业_正推稿'/'v025';OUT=OLD.parent/'v026';assert not OUT.exists();OUT.mkdir()
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    (OUT/folder).mkdir()
    for path in (OLD/folder).iterdir():
        if not path.is_file():continue
        name=path.name
        if folder in ['配图','矢量原图','ChemDraw原稿']:
            import re
            name=re.sub(r'^图(\d+)_',lambda m:f'图{int(m.group(1))+(4 if int(m.group(1))>=28 else 0):02d}_',name)
        shutil.copy2(path,OUT/folder/name)
for path in ['times.ttf','timesbd.ttf','simhei.ttf','simsun.ttc']:font_manager.fontManager.addfont('C:/Windows/Fonts/'+path)
plt.rcParams.update({'font.family':['Times New Roman','SimHei'],'font.size':10,'svg.fonttype':'path','axes.unicode_minus':False})
INK='#243c4c';GRAY='#7d8a93';BLUE='#287b99';AMBER='#b9812e';GOLD='#b68b21';GREEN='#39856b';RED='#ac4b4f'
CALC=DATA/'骨架排列核验_v026';DETAIL=CALC/'加密采样'
report=json.loads((DETAIL/'加密采样记录.json').read_text(encoding='utf-8'))
stats={r['number']:min(r['conformers'],key=lambda c:c['energy']) for r in report['results']}
minE=min(r['energy'] for r in stats.values())
candidates=[{'id':95,'name':'I','block':'A','H9':'a'},{'id':87,'name':'II','block':'A','H9':'b'},{'id':77,'name':'III','block':'B','H9':'a'},{'id':69,'name':'IV','block':'B','H9':'b'}]
for c in candidates:c['energy']=stats[c['id']]['energy']-minE
graph=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
tree=ast.parse((DATA/'draw_chemical_schemes_v021i.py').read_text(encoding='utf-8'))
for name in ['corepos','hpos','offset','rear']:
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
    exec(compile(ast.Module(body=[node],type_ignores=[]),'retained_line_coordinates','exec'))
hpos[12]=(2.48,2.72)
for name in ['cross']:
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name);exec(compile(ast.Module(body=[node],type_ignores=[]),'crossing_math','exec'))
raw={}
for number in [95,87,77,69,32]:
    mol=Chem.MolFromMolBlock((DETAIL/f'骨架排列_{number:03d}.mol').read_text(encoding='utf-8'),removeHs=False)
    Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
    ids={a.GetAtomMapNum():a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum()}
    raw[number]={'mol':mol,'ids':ids,'xyz':np.array(mol.GetConformer().GetPositions())}
ref=raw[95];align=[4,5,6,7,10,19,20,100]
for number,item in raw.items():
    P=item['xyz'][[item['ids'][n] for n in align]];Q=ref['xyz'][[ref['ids'][n] for n in align]]
    U,S,Vt=np.linalg.svd((P-P.mean(0)).T@(Q-Q.mean(0)));R=U@Vt
    if number!=32 and np.linalg.det(R)<0:U[:,-1]*=-1;R=U@Vt
    # The high-distortion comparator is mirrored only to match the central-cage
    # relative reference. A whole-molecule mirror is equivalent in achiral NMR.
    item['aligned']=(item['xyz']-P.mean(0))@R+Q.mean(0);item['alignment_determinant']=float(np.linalg.det(R))
    item['labels']={('N' if a.GetSymbol()=='N' else 'C'+str(a.GetAtomMapNum())):a.GetIdx() for a in item['mol'].GetAtoms() if a.GetSymbol()!='H'}
    for n in [5,7,9,12,20]:item['labels']['H'+str(n)]=next(a.GetIdx() for a in item['mol'].GetAtomWithIdx(item['ids'][n]).GetNeighbors() if a.GetSymbol()=='H')

def color(node):
    if node.startswith('H'):return GOLD
    if node=='N':return BLUE
    n=int(node[1:])
    if n==18:return GREEN
    if n in [8,9,11,12,13,14,15,16,17]:return AMBER
    return INK

def line_drawing(ax,number,small=False):
    item=raw[number];m=Chem.Mol(item['mol']);ids=item['ids'];hs={}
    for n in [5,7,9,12,20]:
        i=item['labels']['H'+str(n)];m.GetAtomWithIdx(i).SetAtomMapNum(700+n);hs[n]=i
    for a in m.GetAtoms():
        if a.GetSymbol()=='H' and a.GetAtomMapNum()<700:a.SetAtomMapNum(0)
    params=Chem.RemoveHsParameters();params.removeMapped=False;m=Chem.RemoveHs(m,params)
    atomids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()}
    names={n:atomids[n] for n in range(1,23)};names['N']=atomids[100]
    pos=dict(corepos)
    for n in hs:names['H'+str(n)]=atomids[700+n];pos['H'+str(n)]=hpos[n]
    # Preferred bonds explicitly encode all eight skeletal carbon stereocentres.
    preferred=[(4,18),(5,'H5'),(7,'H7'),(8,15),(9,'H9'),(10,1),(12,'H12'),(20,'H20')]
    for a,b in preferred:
        ia,ib=names[a],names[b];bd=m.GetBondBetweenAtoms(ia,ib)
        if bd.GetBeginAtomIdx()!=ia:
            order={i:[a.GetIdx() for a in m.GetAtomWithIdx(i).GetNeighbors()] for i in [ia,ib]};rw=Chem.RWMol(m);rw.RemoveBond(ia,ib);rw.AddBond(ia,ib,Chem.BondType.SINGLE);m=rw.GetMol()
            for idx,old in order.items():
                now=[a.GetIdx() for a in m.GetAtomWithIdx(idx).GetNeighbors()];perm=[old.index(a) for a in now]
                if sum(perm[i]>perm[j] for i in range(len(perm)) for j in range(i+1,len(perm)))%2:m.GetAtomWithIdx(idx).InvertChirality()
    conf=Chem.Conformer(m.GetNumAtoms());conf.Set3D(False)
    for name,i in names.items():conf.SetAtomPosition(i,(*pos[name],0))
    m.RemoveAllConformers();m.AddConformer(conf)
    for b in m.GetBonds():b.SetBondDir(Chem.BondDir.NONE)
    styles={}
    for a,b in preferred:
        bd=m.GetBondBetweenAtoms(names[a],names[b]);Chem.WedgeBond(bd,names[a],m.GetConformer());styles[frozenset((a,b))]='solid' if bd.GetBondDir()==Chem.BondDir.BEGINWEDGE else 'hash'
    expected=Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=True)
    check=Chem.Mol(m)
    for a in check.GetAtoms():a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    Chem.AssignChiralTypesFromBondDirs(check);Chem.AssignStereochemistry(check,cleanIt=True,force=True)
    # Ignore invertible amine nitrogen on both sides of the independent wedge check.
    for copy in [m,check]:
        for a in copy.GetAtoms():
            if a.GetSymbol()=='N':a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    assert Chem.MolToSmiles(Chem.RemoveHs(m))==Chem.MolToSmiles(Chem.RemoveHs(check)),number
    edges=[(a,b) for a,b in graph['edges'] if a in names and b in names and a not in [21,22] and b not in [21,22]]+[(n,'H'+str(n)) for n in hs]
    for a,b in sorted(edges,key=lambda e:0 if frozenset(e) in rear else 1):
        p,q=np.array(pos[a]),np.array(pos[b]);v=q-p;length=np.linalg.norm(v);normal=np.array([-v[1],v[0]])/length
        col=GOLD if isinstance(b,str) and b.startswith('H') else AMBER if a in [8,9,11,12,13,14,15,16,17] and b in [8,9,11,12,13,14,15,16,17] else INK
        start=.14/length if a=='N' else 0;end=1-.15/length if b=='N' or isinstance(b,str) and b.startswith('H') else 1
        style=styles.get(frozenset((a,b)))
        if style=='solid':ax.add_patch(Polygon([p+start*v,p+end*v+.068*normal,p+end*v-.068*normal],facecolor=col,edgecolor='none',zorder=4));continue
        if style=='hash':
            for t in np.linspace(.13,end,8):
                z=p+t*v;w=.068*t/end;ax.plot([z[0]-w*normal[0],z[0]+w*normal[0]],[z[1]-w*normal[1],z[1]+w*normal[1]],lw=.8,color=col,zorder=4)
            continue
        if {a,b}=={16,17}:
            for d in [-.035,.035]:ax.plot([p[0]+d*normal[0],q[0]+d*normal[0]],[p[1]+d*normal[1],q[1]+d*normal[1]],lw=1.2,color=col)
            continue
        cuts=[]
        if frozenset((a,b)) in rear:
            for c,d in edges:
                if len({a,b,c,d})<4 or frozenset((c,d)) in rear:continue
                t=cross(p,q,np.array(pos[c]),np.array(pos[d]))
                if t is not None:cuts.extend([t-.04,t+.04])
        bounds=[start]+sorted(cuts)+[end]
        for i in range(0,len(bounds)-1,2):
            u,w=p+bounds[i]*v,p+bounds[i+1]*v;ax.plot([u[0],w[0]],[u[1],w[1]],lw=1.05,color=col,ls=(0,(3,2)) if frozenset((a,b)) in rear else '-')
    for n in [4,5,7,8,9,10,12,18,20]:
        p=np.array(pos[n])+np.array(offset[n]);ax.text(*p,str(n),fontsize=9 if not small else 8,color=GREEN if n==18 else AMBER if n in [8,9,12] else INK,ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.4},zorder=8)
    ax.text(*pos['N'],'NEt',color=BLUE,fontsize=12,ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.5},zorder=9)
    for n in hs:ax.text(*pos['H'+str(n)],'H'+str(n),color=GOLD,fontsize=10 if not small else 9,ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.3},zorder=9)
    ax.set_xlim(-2.15,3.90);ax.set_ylim(-2.75,3.18);ax.set_aspect('equal');ax.axis('off')
    return styles

def camera(direction):
    d=np.array(direction,float);d/=np.linalg.norm(d);up=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([0,1.,0]);r=np.cross(up,d);r/=np.linalg.norm(r);return np.column_stack([r,np.cross(d,r),d])
display=['C'+str(n) for n in range(1,21)]+['N','H5','H9','H12']
def edge_list(item):
    inv={i:n for n,i in item['labels'].items()};return [(inv[b.GetBeginAtomIdx()],inv[b.GetEndAtomIdx()],b.GetBondTypeAsDouble()) for b in item['mol'].GetBonds() if b.GetBeginAtomIdx() in inv and b.GetEndAtomIdx() in inv and inv[b.GetBeginAtomIdx()] in display and inv[b.GetEndAtomIdx()] in display]
def choose_camera():
    trials=[]
    for k in range(900):
        z=1-2*(k+.5)/900;theta=k*np.pi*(3-np.sqrt(5));r=np.sqrt(1-z*z);R=camera([r*np.cos(theta),r*np.sin(theta),z]);score=0
        for number in [95,87,77,69]:
            item=raw[number];p=np.array([item['aligned'][item['labels'][n]]@R for n in display]);lookup={n:i for i,n in enumerate(display)};ii,jj=np.triu_indices(len(p),1)
            score+=float(np.sum(np.maximum(0,.48-np.linalg.norm(p[ii,:2]-p[jj,:2],axis=1))**2)*22)
            for a,b,_ in edge_list(item):
                start,end=p[lookup[a],:2],p[lookup[b],:2];v=end-start;length=np.linalg.norm(v);score+=max(0,.65-length)**2*12
                t=(p[:,:2]-start)@v/(v@v+1e-12);dist=np.linalg.norm(p[:,:2]-start-t[:,None]*v,axis=1);valid=(t>.12)&(t<.88);valid[[lookup[a],lookup[b]]]=False;score+=float(np.sum(np.maximum(0,.16-dist[valid])**2)*15)
            for h in ['H5','H9','H12']:
                i=lookup[h];others=np.delete(p[:,:2],i,axis=0);score+=float(np.sum(np.maximum(0,.73-np.linalg.norm(others-p[i,:2],axis=1))**2)*30)
        trials.append((score,R))
    score,R=min(trials,key=lambda x:x[0]);return R,score
R,score=choose_camera()

def spatial(ax,number,close=False):
    item=raw[number];pos={n:item['aligned'][item['labels'][n]]@R for n in display};edges=edge_list(item);rad=.10*1.4;objects=[]
    for i,(a,b,order) in enumerate(edges):
        p,q=pos[a],pos[b];v=q[:2]-p[:2];length=np.linalg.norm(v);cuts=[(0,rad/length),(1-rad/length,1)];col=GOLD if a.startswith('H') or b.startswith('H') else AMBER if a.startswith('C') and b.startswith('C') and int(a[1:]) in [8,9,11,12,13,14,15,16,17] and int(b[1:]) in [8,9,11,12,13,14,15,16,17] else BLUE if 'N' in [a,b] else INK
        for j,(c,d,_) in enumerate(edges):
            if i==j or len({a,b,c,d})<4:continue
            pp,qq=pos[c],pos[d];w=qq[:2]-pp[:2];delta=pp[:2]-p[:2];den=v[0]*w[1]-v[1]*w[0]
            if abs(den)<1e-10:continue
            t=(delta[0]*w[1]-delta[1]*w[0])/den;u=(delta[0]*v[1]-delta[1]*v[0])/den
            if 0<t<1 and 0<u<1 and p[2]+t*(q[2]-p[2])<pp[2]+u*(qq[2]-pp[2]):cuts.append((t-.105/length,t+.105/length))
        merged=[]
        for lo,hi in sorted((max(0,lo),min(1,hi)) for lo,hi in cuts):
            if merged and lo<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],hi))
            else:merged.append((lo,hi))
        for i in range(len(merged)-1):
            lo,hi=merged[i][1],merged[i+1][0]
            if lo>=hi:continue
            ts=np.linspace(lo,hi,16)
            for t0,t1 in zip(ts[:-1],ts[1:]):
                u=p+t0*(q-p);w=p+t1*(q-p);objects.append(((u[2]+w[2])/2,'bond',(u[:2],w[:2],col,order)))
    for n in display:objects.append((pos[n][2],'atom',n))
    minz=min(p[2] for p in pos.values());maxz=max(p[2] for p in pos.values())
    for layer,(z,kind,value) in enumerate(sorted(objects,key=lambda x:x[0]),1):
        fade=.13*(maxz-z)/(maxz-minz+1e-9)
        if kind=='bond':
            p,q,col,order=value;rgb=np.array(to_rgb(col));rgb=rgb+(1-rgb)*fade
            if order==2:
                v=q-p;normal=np.array([-v[1],v[0]])/np.linalg.norm(v)
                for d in [-.043,.043]:ax.plot([p[0]+d*normal[0],q[0]+d*normal[0]],[p[1]+d*normal[1],q[1]+d*normal[1]],lw=1.05*1.4,color=rgb,zorder=layer)
            else:ax.plot([p[0],q[0]],[p[1],q[1]],lw=1.65*1.4,color=rgb,zorder=layer,solid_capstyle='round')
        else:
            p=pos[value][:2];col=np.array(to_rgb(color(value)));col=col+(1-col)*fade;r=rad*(.80 if value.startswith('H') else 1.06 if value=='N' else 1)
            ax.add_patch(Circle(p,r,facecolor=col,edgecolor='white',lw=.45,zorder=layer));ax.add_patch(Circle(p+[-r*.24,r*.30],r*.32,facecolor='white',alpha=.28,edgecolor='none',zorder=layer+.2))
    labels=['H5','H9','H12','N','C4','C5','C7','C8','C9','C10','C12','C18','C20'];placed=[];pts=np.array([p[:2] for p in pos.values()])
    for n in labels:
        origin=pos[n][:2];trials=[]
        for radius in [.36,.51,.69,.89]:
            for angle in np.linspace(0,2*np.pi,32,endpoint=False):
                p=origin+radius*np.array([np.cos(angle),np.sin(angle)]);cost=.10*radius+float(np.sum(np.maximum(0,.34-np.linalg.norm(pts-p,axis=1))**2)*40)+sum(max(0,.62-np.linalg.norm(p-q))**2*45 for q in placed)
                for a,b,_ in edges:
                    start=pos[a][:2];v=pos[b][:2]-start;t=np.clip((p-start)@v/(v@v+1e-12),0,1);cost+=max(0,.17-np.linalg.norm(p-start-t*v))**2*20
                trials.append((cost,p))
        p=min(trials,key=lambda a:a[0])[1];placed.append(p);ax.plot([origin[0],p[0]],[origin[1],p[1]],lw=.5,color='#9fadb5',zorder=10000)
        ax.text(*p,n,fontsize=10,ha='center',va='center',color=color(n),bbox={'facecolor':'white','edgecolor':'none','pad':.25},zorder=10001)
    bound=np.array([*pts,*placed]);lo=bound.min(0)-.25;hi=bound.max(0)+.25;centre=(lo+hi)/2;span=np.maximum(hi-lo,[7.6,6.1]);ax.set_xlim(centre[0]-span[0]/2,centre[0]+span[0]/2);ax.set_ylim(centre[1]-span[1]/2,centre[1]+span[1]/2);ax.set_aspect('equal');ax.axis('off')

def save(fig,stem):
    for folder,ext in [('配图','.png'),('矢量原图','.svg')]:
        target=OUT/folder/(stem+ext);assert not target.exists();fig.savefig(target,dpi=340,facecolor='white')
    plt.close(fig)

fig=plt.figure(figsize=(7.08,6.3),facecolor='white')
fig.text(.02,.95,'短桥与含氮闭环固定共同参照后，比较四类骨架排列',fontsize=11,color=INK)
for i,c in enumerate(candidates):
    col=i%2;row=i//2;x=.02+col*.50;y=.53-row*.42
    line_drawing(fig.add_axes([x,y,.46,.34]),c['id'],small=True)
    fig.text(x+.02,y+.36,c['name']+'   桥笼取向 '+c['block']+'；H9 取向 '+c['H9'],fontsize=10,color=INK)
    fig.text(x+.02,y-.012,'相对模型能量 '+f'{c["energy"]:.1f}'+' kcal mol⁻¹',fontsize=9,color='#5e707d')
fig.text(.02,.032,'两列比较 H9 朝向，两行比较 C8/C12 成组改变；O 取代基暂以 H 替代。',fontsize=9,color=INK)
save(fig,'图28_四类骨架相对排列总览')
for group,number,stem in [(candidates[:2],29,'图29_桥笼取向A的两类骨架'),(candidates[2:],30,'图30_桥笼取向B的两类骨架')]:
    fig=plt.figure(figsize=(7.08,7.05),facecolor='white')
    fig.text(.02,.957,'相同连接下的二维楔线图与三维骨架',fontsize=11,color=INK)
    for row,c in enumerate(group):
        y=.53-row*.42;line_drawing(fig.add_axes([.01,y,.45,.37]),c['id']);spatial(fig.add_axes([.49,y,.50,.37]),c['id'])
        fig.text(.025,y+.36,c['name']+'   桥笼取向 '+c['block']+'；H9 取向 '+c['H9'],fontsize=10,color=INK)
        fig.text(.025,y-.014,'ΔE = '+f'{c["energy"]:.1f}'+' kcal mol⁻¹；H5···H9 = '+f'{stats[c["id"]]["H_distances_A"]["H5_H9"]:.2f}'+' Å',fontsize=9,color='#5e707d')
    fig.text(.02,.035,'金色突出比较所用的骨架氢；橙色追踪 [2.2.2] 桥笼；均省略 O 取代基。',fontsize=9,color=INK)
    save(fig,stem)
fig=plt.figure(figsize=(7.08,5.55),facecolor='white')
fig.text(.02,.95,'含氮桥闭合对 C4 相对排列的限制',fontsize=11,color=INK)
spatial(fig.add_axes([.0,.28,.49,.58]),95);spatial(fig.add_axes([.51,.28,.49,.58]),32)
fig.text(.03,.865,'正常闭合家族：以 I 为例',fontsize=10,color=INK);fig.text(.53,.865,'C4 相对关系反转的代表',fontsize=10,color=RED)
fig.text(.03,.22,'最长重原子键：'+f'{stats[95]["heavy_bond_max_A"]:.3f}'+' Å',fontsize=9.5,color=INK)
fig.text(.53,.22,'最长重原子键：'+f'{stats[32]["heavy_bond_max_A"]:.3f}'+' Å',fontsize=9.5,color=RED)
fig.text(.03,.16,'sp³ 碳骨架键角：'+f'{stats[95]["sp3_heavy_angle_min_deg"]:.1f}–{stats[95]["sp3_heavy_angle_max_deg"]:.1f}'+'°',fontsize=9.5,color=INK)
fig.text(.53,.16,'sp³ 碳骨架键角：'+f'{stats[32]["sp3_heavy_angle_min_deg"]:.1f}–{stats[32]["sp3_heavy_angle_max_deg"]:.1f}'+'°',fontsize=9.5,color=RED)
fig.text(.02,.065,'模型仅比较同一骨架的闭环几何；两侧采用一致的中央桥笼参照。',fontsize=9,color=INK)
save(fig,'图31_含氮桥闭合与不利骨架排列')
record={'candidateDefinitions':candidates,'relativeEnergyReference_assignment':min(stats,key=lambda n:stats[n]['energy']),'stats':stats,'camera':R.tolist(),'camera_score':score,'alignment_determinants':{n:r['alignment_determinant'] for n,r in raw.items()},'note':'Low-distortion family is four carbon-skeleton relative configurations, global mirror omitted; OAc/OH replaced by H in the comparison model. MMFF94 total energies are auxiliary, never spectrum data. The C4-inverted comparator is globally mirrored to align the central cage. Four-way coverage is operational for this enumerated and sampled model, not a proof that finite embedding failure implies absolute impossibility.'}
with (OUT/'骨架排列配图核验_v026.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'new_figures':[28,29,30,31],'all_figures':len(list((OUT/'配图').glob('*.png'))),'candidates':candidates},ensure_ascii=True))
