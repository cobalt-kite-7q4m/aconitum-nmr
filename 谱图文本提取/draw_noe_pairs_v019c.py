from pathlib import Path
import sys, json, itertools
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'分组空间配图_v019c'
assert not OUT.exists()
FIG=OUT/'配图'; FIG.mkdir(parents=True)
sys.path.insert(0,str(ROOT/'分析工具包'))
sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.font_manager import FontProperties
from rdkit import Chem
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':font.get_name(),'font.size':12,'svg.fonttype':'path','axes.unicode_minus':False})
mf=ROOT/'立体构型再核验_v015'/'构象比较_另一桥头取向'/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol'
m=Chem.MolFromMolBlock(mf.read_text(encoding='utf-8'),removeHs=False)
ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()}
xyz=np.asarray(m.GetConformer().GetPositions())
xyz-=np.mean(xyz[[ids[n] for n in range(1,21)]],axis=0)
H={n:[a.GetIdx() for a in m.GetAtomWithIdx(i).GetNeighbors() if a.GetSymbol()=='H'] for n,i in ids.items()}
heavy={a.GetIdx() for a in m.GetAtoms() if a.GetSymbol()!='H'}
bx=(xyz[ids[16]]+xyz[ids[17]]-xyz[ids[2]]-xyz[ids[3]])/2;bx/=np.linalg.norm(bx)
by=(xyz[ids[11]]+xyz[ids[13]]-xyz[ids[4]]-xyz[ids[5]])/2;by-=np.dot(by,bx)*bx;by/=np.linalg.norm(by)
bz=np.cross(bx,by)
original=xyz@np.array([bx,by,bz]).T
graph=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
edges={frozenset(e) for e in graph['edges']}

def project(ay,ax):
    cy,sy=np.cos(np.deg2rad(ay)),np.sin(np.deg2rad(ay))
    cx,sx=np.cos(np.deg2rad(ax)),np.sin(np.deg2rad(ax))
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    assert abs(np.linalg.det(R)-1)<1e-8
    p=original@R.T
    p[:,:2]*=(28/(28-p[:,2]))[:,None]
    return p

def cross(p,q,r,s):
    v=q-p;w=s-r;d=r-p;den=v[0]*w[1]-v[1]*w[0]
    if abs(den)<1e-8:return None
    t=(d[0]*w[1]-d[1]*w[0])/den;u=(d[0]*v[1]-d[1]*v[0])/den
    return (t,u) if .07<t<.93 and .07<u<.93 else None

def choose_view(highlight,hydrogens):
    candidates=[]
    for ay,ax in itertools.product(range(-70,71,10),range(-40,41,10)):
        p=project(ay,ax)
        e=[(b.GetBeginAtomIdx(),b.GetEndAtomIdx()) for b in m.GetBonds() if b.GetBeginAtomIdx() in heavy and b.GetEndAtomIdx() in heavy]
        penalty=0
        for (a,b),(c,d) in itertools.combinations(e,2):
            if len({a,b,c,d})<4:continue
            hit=cross(p[a,:2],p[b,:2],p[c,:2],p[d,:2])
            if hit:
                penalty+=.65
                if a in highlight or b in highlight or c in highlight or d in highlight:penalty+=.8
        for h in hydrogens:
            # Endpoints should stand clear of the complete heavy-atom cage.
            parent=m.GetAtomWithIdx(h).GetNeighbors()[0].GetIdx()
            for a in heavy:
                if a==parent:continue
                dist=np.linalg.norm(p[h,:2]-p[a,:2])
                penalty+=max(0,.62-dist)*7
            penalty+=max(0,.65-np.linalg.norm(p[h,:2]-p[parent,:2]))*4
        for a,b in itertools.combinations(hydrogens,2):
            penalty+=max(0,1.20-np.linalg.norm(p[a,:2]-p[b,:2]))*8
        xy=p[list(heavy),:2];span=np.ptp(xy,axis=0)
        penalty+=abs(np.log(span[0]/span[1]))*.5
        penalty+=abs(ay-10)*.001+abs(ax)*.002
        candidates.append((penalty,ay,ax))
    _,ay,ax=min(candidates)
    return project(ay,ax),(ay,ax)

def draw_model(ax,p,route=(),hs=(),colour='#167c85',labels=(),overview=False):
    keep=heavy|set(hs)
    route_atoms={ids[n] for n in route}
    bright={frozenset((ids[a],ids[b])) for a,b in zip(route,route[1:])}
    for a,b in zip(route,route[1:]):assert frozenset((a,b)) in edges,(a,b)
    zmin,zmax=np.min(p[list(heavy),2]),np.max(p[list(heavy),2])
    visible=[b for b in m.GetBonds() if b.GetBeginAtomIdx() in keep and b.GetEndAtomIdx() in keep]
    cuts={b.GetIdx():[] for b in visible}
    for first,second in itertools.combinations(visible,2):
        a,c=first.GetBeginAtomIdx(),first.GetEndAtomIdx()
        d,e=second.GetBeginAtomIdx(),second.GetEndAtomIdx()
        if len({a,c,d,e})<4:continue
        hit=cross(p[a,:2],p[c,:2],p[d,:2],p[e,:2])
        if not hit:continue
        t,u=hit
        z1=p[a,2]*(1-t)+p[c,2]*t;z2=p[d,2]*(1-u)+p[e,2]*u
        behind,where,aa,bb=(first,t,a,c) if z1<z2 else (second,u,d,e)
        gap=.082/max(np.linalg.norm(p[aa,:2]-p[bb,:2]),1e-8)
        cuts[behind.GetIdx()].append((max(0,where-gap),min(1,where+gap)))
    for b in sorted(visible,key=lambda b:(p[b.GetBeginAtomIdx(),2]+p[b.GetEndAtomIdx(),2])/2):
        a,c=b.GetBeginAtomIdx(),b.GetEndAtomIdx()
        hydrogen=a in hs or c in hs
        hot=frozenset((a,c)) in bright or hydrogen
        depth=((p[a,2]+p[c,2])/2-zmin)/max(zmax-zmin,1e-6)
        col=colour if hot else str(.63-.29*depth) if overview else str(.72-.16*depth)
        if not hot and (m.GetAtomWithIdx(a).GetSymbol()=='O' or m.GetAtomWithIdx(c).GetSymbol()=='O'):col='#c98882'
        if not hot and (m.GetAtomWithIdx(a).GetSymbol()=='N' or m.GetAtomWithIdx(c).GetSymbol()=='N'):col='#7d94b2'
        width=3.0 if hot else 2.0
        if hydrogen:width=2.1
        intervals=[];lo=0
        for start,end in sorted(cuts[b.GetIdx()]):
            if start>lo:intervals.append((lo,start))
            lo=max(lo,end)
        if lo<1:intervals.append((lo,1))
        vec=p[c,:2]-p[a,:2];normal=np.array([-vec[1],vec[0]])/max(np.linalg.norm(vec),1e-8)
        double=b.GetBondType()==Chem.BondType.DOUBLE
        for delta in ([-.042,.042] if double else [0]):
            for t0,t1 in intervals:
                a0=(1-t0)*p[a,:2]+t0*p[c,:2]+delta*normal
                a1=(1-t1)*p[a,:2]+t1*p[c,:2]+delta*normal
                ax.plot([a0[0],a1[0]],[a0[1],a1[1]],color=col,lw=width*.74 if double else width,solid_capstyle='round',zorder=2)
    for i in sorted(keep,key=lambda i:p[i,2]):
        symbol=m.GetAtomWithIdx(i).GetSymbol()
        hot=i in route_atoms or i in hs
        col=colour if hot and symbol=='C' else '#87929a' if symbol=='C' else '#ca655e' if symbol=='O' else '#547ab1' if symbol=='N' else '#ffffff'
        radius=.069 if symbol=='H' else .087 if symbol=='C' else .108
        ax.add_patch(Circle(p[i,:2],radius,facecolor=col,edgecolor=colour if i in hs else '#ffffff',lw=1.2 if i in hs else .4,zorder=3))
        if symbol!='H':ax.add_patch(Circle(p[i,:2]+np.array([-.016,.022]),radius*.28,facecolor='white',edgecolor='none',alpha=.50,zorder=4))
    bounds=p[list(keep),:2]
    lo=np.min(bounds,axis=0);hi=np.max(bounds,axis=0)
    ax.set_xlim(lo[0]-.80,hi[0]+.80);ax.set_ylim(lo[1]-.70,hi[1]+.70)
    ax.set_aspect('equal');ax.axis('off')
    # Position small carbon numbers in the clearest nearby gap.
    placed=[]
    for n in labels:
        anchor=p[ids[n],:2]
        options=[anchor+np.array([np.cos(t),np.sin(t)])*d for d in [.23,.31,.40] for t in np.linspace(0,2*np.pi,12,endpoint=False)]
        def cost(q):
            c=sum(max(0,.29-np.linalg.norm(q-p[a,:2]))*8 for a in keep)
            c+=sum(max(0,.32-np.linalg.norm(q-r))*10 for r in placed)
            c+=np.linalg.norm(q-anchor)*.6
            return c
        q=min(options,key=cost);placed.append(q)
        ax.text(*q,str(n),fontsize=10.5,color='#48555e',ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.4})
    return placed

def label_h(ax,p,h,label,colour,placed,sign=1):
    q=p[h,:2];center=np.mean(p[list(heavy),:2],axis=0)
    theta=np.arctan2(*(q-center)[::-1])
    opts=[q+np.array([np.cos(t),np.sin(t)])*d for d in [.65,.85,1.05] for t in np.linspace(theta-.9,theta+.9,9)]
    def cost(pt):
        c=sum(max(0,.50-np.linalg.norm(pt-p[a,:2]))*8 for a in heavy)
        c+=sum(max(0,.75-np.linalg.norm(pt-r))*12 for r in placed)
        c+=np.linalg.norm(pt-q)*.5
        return c
    dest=min(opts,key=cost);placed.append(dest)
    ax.annotate(label,xy=q,xytext=dest,color=colour,fontsize=14,ha='center',va='center',zorder=65,bbox={'boxstyle':'round,pad=.25','facecolor':'white','edgecolor':colour,'linewidth':.8},arrowprops={'arrowstyle':'-','lw':.85,'color':colour,'shrinkA':5,'shrinkB':5})

def contact_arc(ax,p,a,b,hs,kind='NOE',placed=()):
    x,y=p[a,:2],p[b,:2]
    def curve(rad):
        mid=(x+y)/2;v=y-x;c=mid+rad*np.array([v[1],-v[0]])
        t=np.linspace(.08,.92,70)[:,None]
        return (1-t)**2*x+2*(1-t)*t*c+t*t*y
    def cost(rad):
        points=curve(rad)
        return sum(np.sum(np.maximum(0,.28-np.linalg.norm(points-p[i,:2],axis=1))) for i in heavy)+sum(np.sum(np.maximum(0,.45-np.linalg.norm(points-q,axis=1)))*2 for q in placed)+abs(rad)*.15
    rad=min([-.28,.28,-.50,.50,-.75,.75],key=cost)
    arrow=FancyArrowPatch(x,y,connectionstyle=f'arc3,rad={rad}',arrowstyle='<->',mutation_scale=15,lw=1.8,linestyle=(0,(4,3)) if kind=='NOE' else '-',color='#b54468',shrinkA=7,shrinkB=7,zorder=50)
    ax.add_patch(arrow)
    q=curve(rad)[35]
    ax.text(*q,'NOE' if kind=='NOE' else 'J ≈ 9.8 Hz',ha='center',va='center',fontsize=11.5,color='#a12d52',bbox={'facecolor':'white','edgecolor':'none','pad':1.4},zorder=55)

def save(fig,name):
    fig.savefig(FIG/name,dpi=220,bbox_inches='tight',facecolor='white')
    fig.savefig(FIG/Path(name).with_suffix('.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)

specs=[
 ('图51_C18甲基与H5的空间参照.png',[18,4,5],18,5,'C18 甲基与 H5：建立 β 侧参照','0.72 与 1.45 ppm；甲基氢与 H5 的空间联系。','#157e85','NOE','题谱联系与结构归属'),
 ('图52_H5与H9的同侧联系.png',[5,10,9],5,9,'H5 与 H9：延伸同侧的空间邻域','1.45 与 1.65 ppm；两组脂肪氢的空间联系。','#157e85','NOE','题谱联系与结构归属'),
 ('图53_H1与H5的空间联系.png',[1,10,5],1,5,'H1 与 H5：将酯化 CH 放回 β 侧','5.27 与 1.45 ppm；H1 峰组与 H5 氢区的联系。','#157e85','NOE','题谱联系与结构归属'),
 ('图54_H1与H9的空间联系.png',[1,10,9],1,9,'H1 与 H9：另一条同侧参照','5.27 与 1.65 ppm；与 H1–H5 的联系共同支持归属。','#157e85','NOE','题谱联系与结构归属'),
 ('图55_H15与H7的空间联系.png',[15,8,7],15,7,'H15 与 H7：解释 2.03 ppm 区域的联系','4.18 与 约 2.03 ppm；该脂肪氢区还包含一个 H2。','#356fa3','NOE','区域联系与桥环几何的联合归属'),
 ('图56_H15与H14的空间联系.png',[15,8,14],15,14,'H15 与 H14：解释高场 CH2 区域的联系','4.18 与 约 1.04 ppm；该区域还叠加乙基甲基信号。','#356fa3','NOE','区域联系与桥环几何的联合归属'),
 ('图57_H9与H11的邻位耦合.png',[9,11],9,11,'H9 与 H11：把较大邻位耦合放回含氧环','H9 主峰间距约 9.8 Hz，与已定 H9 朝向共同支持 11β–OH。','#775b9c','J','主裂分与相对取向的联合判断'),
 ('图58_H11与H20的模型配对.png',[11,9,10,20],11,20,'H11 与 H20：含氧合并区的一条模型配对','约 4.00 与 3.37 ppm；将区域 NOE 与 C11 的联合归属对照。','#c4772c','NOE','合并区 NOE 在完整模型中的配对'),
 ('图59_H13与烯氢的模型配对.png',[13,12,16,17],13,17,'H13 与末端烯氢：完整模型中的另一条配对','约 4.00 与 5.13 ppm；对应完整模型采用的 13α–OH。','#c4772c','NOE','合并区 NOE 在完整模型中的配对'),
]
records=[]
for name,route,a,b,title,observation,colour,kind,badge in specs:
    if a==18:
        h_a=min(H[a],key=lambda i:np.linalg.norm(xyz[i]-xyz[H[b][0]]))
    else:h_a=H[a][0]
    h_b=min(H[b],key=lambda i:np.linalg.norm(xyz[i]-xyz[h_a]))
    hs=[h_a,h_b]+(H[18] if a==18 else [])
    p,angles=choose_view({ids[n] for n in route},hs)
    fig=plt.figure(figsize=(9.2,7.0))
    ax=fig.add_axes([.055,.15,.89,.72])
    placed=draw_model(ax,p,route,hs,colour,labels=route)
    label_h(ax,p,h_a,'H18（甲基）' if a==18 else f'H{a}',colour,placed)
    label_h(ax,p,h_b,'H14' if b==14 else 'H17（烯氢）' if b==17 else f'H{b}',colour,placed)
    contact_arc(ax,p,h_a,h_b,hs,kind,placed)
    fig.suptitle(title,fontsize=15,color='#203744',y=.975)
    fig.text(.50,.923,badge,ha='center',fontsize=11.5,color=colour)
    fig.text(.50,.095,observation,ha='center',fontsize=11.3,color='#334b5d')
    fig.text(.50,.058,'彩色 C–C 路径用于骨架定位；' + ('弯曲虚线表示 NOE 空间联系。' if kind=='NOE' else '此处标注邻位耦合 J。'),ha='center',fontsize=10.7,color='#536470')
    fig.text(.50,.026,'空间形状来自同一计算构型；仅显示本图讨论的氢。',ha='center',fontsize=10.3,color='#6b747c')
    save(fig,name)
    records.append({'file':name,'carbon_route':route,'highlight_H_atom_indices':[h_a,h_b],'view_rotation_degrees':angles,'contact_kind':kind,'qualification':badge,'computed_H_distance_A':float(np.linalg.norm(xyz[h_a]-xyz[h_b]))})

fig,axes=plt.subplots(1,2,figsize=(12.2,6.7))
for ax,angles,title in zip(axes,[(10,-20),(-45,20)],['从含氮桥一侧定位骨架','转动后观察含氧环与末端双键']):
    p=project(*angles)
    draw_model(ax,p,labels=[1,4,5,7,8,9,10,11,12,13,14,15,16,17,18,19,20],overview=True)
    ax.set_title(title,fontsize=13,pad=12,color='#253c49')
fig.suptitle('同一构型的两个视角：先认清桥环的前后遮挡',fontsize=15,y=.98)
fig.text(.5,.045,'前方键较深，后方键较浅；交叉处的白色间隔显示遮挡关系。两个视角采用同一组空间坐标。',ha='center',fontsize=11,color='#536470')
fig.text(.5,.016,'下列分图逐一突出相关氢和它们在骨架中的定位路径。',ha='center',fontsize=10.5,color='#536470')
fig.subplots_adjust(left=.035,right=.98,top=.85,bottom=.12,wspace=.04)
save(fig,'图50_空间骨架的两个观察方向.png')
with (OUT/'分组空间图记录.json').open('x',encoding='utf-8') as f:
    json.dump({'model_file':str(mf),'no_new_conformer_or_NOE_assignment':True,'carbon_routes_validated_against_derived_graph':True,'depth_renderer':'Projected intersections are compared in depth; the rear bond is trimmed at each crossing. Continuous bonds preserve readable geometry.','figures':records,'spatial_qualification':'H11/H20 and H13/H17 are explicitly model interpretations of merged regional NOE; H15/H7 and H15/H14 retain the regional overlap qualification.'},f,ensure_ascii=False,indent=2)
print('Saved ten separate spatial figures with vector originals and explicit contact provenance.')
