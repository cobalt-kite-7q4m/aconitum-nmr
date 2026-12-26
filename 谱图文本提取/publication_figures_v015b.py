from pathlib import Path
import sys,json,itertools
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'期刊式配图_v015b';assert not OUT.exists();FIG=OUT/'配图';FIG.mkdir(parents=True)
sys.path.insert(0,str(ROOT/'分析工具包'));sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle,FancyArrowPatch
from matplotlib.font_manager import FontProperties
from rdkit import Chem
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':font.get_name(),'font.size':12,'axes.unicode_minus':False,'svg.fonttype':'path'})
model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
letters={v:k for k,v in model['letter_to_structural_number'].items()}
pos={1:(-1.60,.95),2:(-2.50,.40),3:(-2.50,-.62),4:(-1.60,-1.15),5:(-.70,-.65),6:(.35,-1.10),7:(1.25,-.55),8:(1.48,.43),9:(.45,.94),10:(-.70,.38),11:(.48,1.98),12:(1.35,2.43),13:(1.82,3.24),14:(2.28,1.51),15:(2.57,.95),16:(2.68,2.01),17:(3.60,2.50),18:(-.83,-1.90),19:(-2.15,-1.82),20:(-.70,1.46),21:(-3.15,-.20),22:(-3.70,.70),23:(-2.50,2.70),24:(-3.37,2.22),'N':(-1.56,.00),'OAc':(-1.65,2.15),'Ocarbonyl':(-2.50,3.55),'O11':(-.26,2.44),'O13':(2.60,3.77),'O15':(3.40,.38)}
back={frozenset(e) for e in [(4,19),(19,'N'),('N',20),(20,10),(20,7)]}
offset={1:(-.18,.07),2:(-.22,.06),3:(-.24,-.02),4:(-.20,-.15),5:(-.06,-.19),6:(.02,-.21),7:(.17,-.04),8:(.03,-.20),9:(-.20,.06),10:(.16,-.07),11:(-.15,-.17),12:(-.14,.11),13:(-.18,.04),14:(.17,.00),15:(-.03,-.21),16:(.18,-.18),17:(.18,.06),18:(-.02,-.21),19:(-.16,-.15),20:(-.19,.07),21:(-.18,-.15),22:(-.10,.17),23:(-.18,-.01),24:(-.20,-.06)}

def crossing(p,q,r,s):
    v=q-p;w=s-r;den=v[0]*w[1]-v[1]*w[0]
    if abs(den)<1e-9:return None
    d=r-p;t=(d[0]*w[1]-d[1]*w[0])/den;u=(d[0]*v[1]-d[1]*v[0])/den
    return t if .05<t<.95 and .05<u<.95 else None

def bond(ax,a,b,colour,width=1.7,chemical=False,c13='wave',all_edges=None):
    p=np.array(pos[a]);q=np.array(pos[b]);v=q-p;n=np.array([-v[1],v[0]])/np.linalg.norm(v);key=frozenset((a,b))
    face={frozenset((1,'OAc')):'dash',frozenset((4,18)):'solid',frozenset((11,'O11')):'solid',frozenset((15,'O15')):'solid',frozenset((13,'O13')):c13}
    if chemical and key in face:
        style=face[key]
        if style=='wave':
            t=np.linspace(.06,.80,120);wave=p[None,:]+t[:,None]*v[None,:]+(.026*np.sin((t-.06)/.74*10*np.pi))[:,None]*n[None,:];ax.plot(wave[:,0],wave[:,1],color=colour,lw=1.5)
        elif style=='solid':
            t=.94 if b==18 else .78;tip=p+t*v;ax.add_patch(Polygon([p,tip+.085*n,tip-.085*n],closed=True,color=colour))
        else:
            for t in np.linspace(.09,.79,8):
                c=p+t*v;w=.078*t/.79;ax.plot([c[0]-w*n[0],c[0]+w*n[0]],[c[1]-w*n[1],c[1]+w*n[1]],color=colour,lw=1.15)
        return
    if key in [frozenset((16,17)),frozenset((23,'Ocarbonyl'))]:
        for d in [-.035,.035]:ax.plot([p[0]+d*n[0],q[0]+d*n[0]],[p[1]+d*n[1],q[1]+d*n[1]],color=colour,lw=width)
        return
    cuts=[]
    if key in back or key==frozenset((13,14)) or key==frozenset(('N',21)):
        for c,d in all_edges or model['edges']:
            if len({a,b,c,d})!=4 or c not in pos or d not in pos:continue
            t=crossing(p,q,np.array(pos[c]),np.array(pos[d]))
            if t is not None:cuts.extend([max(0,t-.035),min(1,t+.035)])
    bounds=[0]+sorted(cuts)+[1]
    for i in range(0,len(bounds)-1,2):
        pp=p+bounds[i]*v;qq=p+bounds[i+1]*v
        ax.plot([pp[0],qq[0]],[pp[1],qq[1]],color=colour,lw=width,ls=(0,(3.2,2.4)) if key in back else '-',solid_capstyle='round')

def diagram(ax,mode='numbers',chemical=False,edges=None,new=(),title='',c13='wave',focus=False):
    edges=model['edges'] if edges is None else edges
    active=set(pos) if chemical else set(range(1,23))|{'N'}
    visible_edges=[(a,b) for a,b in edges if a in active and b in active]
    touched={n for e in visible_edges for n in e};bright={frozenset(e) for e in new}
    for a,b in visible_edges:bond(ax,a,b,'#b85d2a' if frozenset((a,b)) in bright else '#25323c',2.4 if frozenset((a,b)) in bright else 1.45,chemical,c13,visible_edges)
    for name in touched:
        x,y=pos[name]
        if chemical:
            if isinstance(name,int):
                if focus and name not in [1,4,9,11,12,13,15,16,17,18,20,23,24]:continue
                dx,dy=offset[name];ax.text(x+dx,y+dy,str(name),fontsize=10.5,color='#4b5257',ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.2})
            else:
                word='N' if name=='N' else 'O' if name in ['OAc','Ocarbonyl'] else 'HO' if name=='O11' else 'OH'
                ax.text(x,y,word,ha='center',va='center',fontsize=20,color='#17242e',bbox={'facecolor':'white','edgecolor':'none','pad':1.4})
        else:
            word='氮' if name=='N' else letters[name] if mode=='letters' else str(name)
            ax.text(x,y,word,ha='center',va='center',fontsize=12,color='#223541',bbox={'facecolor':'white','edgecolor':'none','boxstyle':'round,pad=.18'})
    ax.set_xlim(-4.10,4.10);ax.set_ylim(-2.60 if chemical else -2.35,4.18 if chemical else 3.68);ax.set_aspect('equal');ax.axis('off');ax.set_title(title,fontsize=14,pad=14,color='#17242e')

def save(fig,name):
    fig.savefig(FIG/name,dpi=230,bbox_inches='tight',facecolor='white')
    fig.savefig(FIG/Path(name).with_suffix('.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)

base_edges=[(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(9,11),(11,12),(12,13),(13,14),(4,18),(4,19),(19,'N'),('N',20),('N',21),(21,22),(16,17)]
stages=[[],[(1,10),(5,10),(9,10),(20,10)],[(7,20),(7,8),(8,9),(8,14),(8,15)],[(12,16),(15,16)]]
fig,axes=plt.subplots(2,2,figsize=(12.2,8.9),constrained_layout=True);active=list(base_edges)
titles=['氢链、甲基邻域与含氮片段','酯化六元环在 M 一侧闭合','含氮桥与 J 一侧含氧环接入','由剩余价态接入 D–B–P']
for ax,new,title in zip(axes.flat,stages,titles):
    active+=new;diagram(ax,edges=active,new=new,mode='letters',title=title)
save(fig,'图22_骨架连接逐步合并.png')
fig,axes=plt.subplots(1,2,figsize=(12.2,5.8),constrained_layout=True)
diagram(axes[0],mode='letters',title='同一连接按 A–X 碳标签记录');diagram(axes[1],mode='numbers',title='组装完成后加入结构编号')
save(fig,'图23_字母标签与结构编号.png')

for name,c13,title in [('图27_最终结构与当前相对归属.png','wave','完整连接与当前相对构型归属'),('图41_文献支持的完整构型模型.png','dash','完整相对构型模型：C13–OH 采用 α 向')]:
    fig,ax=plt.subplots(figsize=(8.9,7.4),constrained_layout=True);diagram(ax,chemical=True,title=title,c13=c13)
    foot='1α–OAc；11β–OH；15β–OH。C13 的 OH 取向仍以波浪键表示。' if c13=='wave' else '1α–OAc；11β–OH；13α–OH；15β–OH。C13 的取向采用综合模型。'
    ax.text(0,-2.48,foot,ha='center',fontsize=11.5,color='#496275');save(fig,name)

data=ROOT/'MestReNova文本导出';xx=np.loadtxt(data/'01_1H_axis_F1.txt');yy=np.loadtxt(data/'01_1H_real.txt')
fig,axes=plt.subplots(1,2,figsize=(12,4.3),constrained_layout=True)
for ax,lo,hi,title in [(axes[0],1.615,1.690,'H9 的两组主峰'),(axes[1],2.865,2.940,'H12 的四组主峰')]:
    mask=(xx>=lo)&(xx<=hi);ax.plot(xx[mask],yy[mask]/max(yy[mask]),color='#263e50',lw=1.35)
    ax.set_xlim(hi,lo);ax.set_ylim(-.04,1.38);ax.set_xlabel('δH / ppm');ax.set_ylabel('归一化强度');ax.set_title(title,fontsize=14)
    ax.spines[['top','right']].set_visible(False)
j9=(1.6616722890415772-1.637291165417423)*400.132470802
axes[0].annotate('',xy=(1.6616722890415772,1.12),xytext=(1.637291165417423,1.12),arrowprops={'arrowstyle':'|-|','color':'#ad5a32','lw':1.3})
axes[0].text(1.6495,1.20,f'主峰间距 ≈ {j9:.1f} Hz',ha='center',fontsize=13,color='#ad5a32')
axes[1].text(2.9025,1.19,'表观 dd：主裂分约 8.6、3.2 Hz',ha='center',fontsize=12,color='#ad5a32')
save(fig,'图40_相邻CH的主裂分.png')

# A computed 3D stick model, visibly marked as a model rather than a crystal result.
mf=ROOT/'立体构型再核验_v015'/'构象比较_另一桥头取向'/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol'
m=Chem.MolFromMolBlock(mf.read_text(encoding='utf-8'),removeHs=False);ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()}
xyz=np.asarray(m.GetConformer().GetPositions());centre=np.mean(xyz[[ids[n] for n in range(1,21)]],axis=0);xyz-=centre
bx=(xyz[ids[16]]+xyz[ids[17]]-xyz[ids[2]]-xyz[ids[3]])/2;bx/=np.linalg.norm(bx)
by=(xyz[ids[11]]+xyz[ids[13]]-xyz[ids[4]]-xyz[ids[5]])/2;by-=np.dot(by,bx)*bx;by/=np.linalg.norm(by);bz=np.cross(bx,by)
projected=xyz@np.array([bx,by,bz]).T
theta=np.deg2rad(12);rotation=np.array([[np.cos(theta),0,np.sin(theta)],[0,1,0],[-np.sin(theta),0,np.cos(theta)]])
projected=projected@rotation.T
H={n:[a.GetIdx() for a in m.GetAtomWithIdx(ids[n]).GetNeighbors() if a.GetSymbol()=='H'] for n in ids}
keep={a.GetIdx() for a in m.GetAtoms() if a.GetSymbol()!='H'}
for n in [1,5,9,11,12,13,15,17,20]:keep.update(H[n])
for a in m.GetAtoms():
    if a.GetSymbol()=='O':keep.update(n.GetIdx() for n in a.GetNeighbors() if n.GetSymbol()=='H')
fig,ax=plt.subplots(figsize=(10.2,7.3),constrained_layout=True)
for bond0 in sorted(m.GetBonds(),key=lambda b:(projected[b.GetBeginAtomIdx(),2]+projected[b.GetEndAtomIdx(),2])/2):
    a=bond0.GetBeginAtomIdx();b=bond0.GetEndAtomIdx()
    if a not in keep or b not in keep:continue
    p=projected[a,:2];q=projected[b,:2];mid=(p+q)/2
    colours={'O':'#d6423d','N':'#315da4','H':'#b6bcc2','C':'#6e7780'}
    double=bond0.GetBondType()==Chem.BondType.DOUBLE
    vec=q-p;normal=np.array([-vec[1],vec[0]])/max(np.linalg.norm(vec),1e-6)
    for delta in ([-.035,.035] if double else [0]):
        for start,end,at in [(p+normal*delta,mid+normal*delta,a),(mid+normal*delta,q+normal*delta,b)]:
            ax.plot([start[0],end[0]],[start[1],end[1]],lw=3.0 if double else 5.0 if m.GetAtomWithIdx(at).GetSymbol()!='H' else 2.8,color=colours[m.GetAtomWithIdx(at).GetSymbol()],solid_capstyle='round',zorder=projected[at,2]+10)
for a in sorted(keep,key=lambda a:projected[a,2]):
    p=projected[a,:2];symbol=m.GetAtomWithIdx(a).GetSymbol();radius={'C':.105,'O':.145,'N':.135,'H':.055}[symbol];colour={'C':'#78828b','O':'#d74840','N':'#3c64a6','H':'#f2f4f6'}[symbol]
    ax.add_patch(Circle(p,radius,facecolor=colour,edgecolor='#56616a' if symbol!='H' else '#a5adb4',lw=.7,zorder=projected[a,2]+20))
    ax.add_patch(Circle(p+np.array([-.025,.030]),radius*.37,facecolor='white',edgecolor='none',alpha=.36,zorder=projected[a,2]+21))
for n,shift in [(1,(-.12,-.24)),(5,(-.15,-.25)),(9,(.1,.3)),(11,(-.2,.32)),(12,(.13,.24)),(13,(.12,.27)),(15,(.16,-.25)),(16,(.15,.20)),(17,(.22,.13)),(20,(-.25,.12))]:
    p=projected[ids[n],:2];ax.text(*(p+shift),str(n),fontsize=10,color='#37424b',ha='center',zorder=40,bbox={'facecolor':'white','edgecolor':'none','pad':.25})
for n,shift in [(11,(-.35,.05)),(13,(.18,.15)),(20,(-.68,-.03))]:
    p=projected[H[n][0],:2];ax.text(*(p+shift),f'H{n}',fontsize=12,color='#a95b2e',ha='center',zorder=45,bbox={'facecolor':'white','edgecolor':'none','pad':.4})
h17=min(H[17],key=lambda idx:np.linalg.norm(xyz[idx]-xyz[H[13][0]]));p=projected[h17,:2];ax.text(*(p+np.array([.22,.18])),'H17',fontsize=12,color='#a95b2e',zorder=45,bbox={'facecolor':'white','edgecolor':'none','pad':.4})
for a,b,rad in [(H[11][0],H[20][0],-.30),(H[13][0],h17,.30)]:
    ax.add_patch(FancyArrowPatch(projected[a,:2],projected[b,:2],connectionstyle=f'arc3,rad={rad}',arrowstyle='<->',mutation_scale=15,lw=1.3,linestyle=(0,(4,3)),color='#b35a33',zorder=50))
ax.set_title('空间构型模型与合并含氧区 NOE 的解释',fontsize=15,pad=16)
ax.set_aspect('equal');ax.axis('off');ax.margins(.12)
fig.supxlabel('灰色为碳，蓝色为氮，红色为氧；橙色虚线为模型对区域 NOE 的解释。\n仅显示讨论所需的氢；此图为计算构型模型。',fontsize=11.5)
save(fig,'图42_含氧片段的空间构型模型.png')

with (OUT/'配图记录.json').open('x',encoding='utf-8') as f:json.dump({'graph_edges':model['edges'],'figures_png':sorted(p.name for p in FIG.glob('*.png')),'SVG_vectors':sorted(p.name for p in FIG.glob('*.svg')),'source_of_3D_geometry':str(mf),'qualification':'Redrawn connectivity remains the spectrum-derived graph. The full C13-alpha model and 3D NOE interpretation are labelled as models; no computed coordinate is claimed to be a crystal structure or a newly resolved crosspeak.','measured_H9_main_peak_spacing_Hz':j9},f,ensure_ascii=False,indent=2)
print('Saved publication-style diagrams, coupling panels, a computed spatial model and editable SVG vectors.')
