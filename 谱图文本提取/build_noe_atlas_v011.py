from pathlib import Path
import sys,json,math,hashlib,shutil
ROOT=Path(__file__).resolve().parent.parent; DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.colors import to_rgb
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib import font_manager
import matplotlib.patheffects as pe

OLD=ROOT/'解谱作业_正推稿'/'CIF原子微调_v009'
OUT=OLD.parent/'NOE立体配图_v011'
assert not OUT.exists(), 'Keep earlier versions'
OUT.mkdir(); (OUT/'三维配图').mkdir(); (OUT/'双图对照').mkdir(); (OUT/'原有二维图').mkdir()
model=json.loads((OLD/'模型基准.json').read_text(encoding='utf-8'))
front=json.loads((OLD/'用户保存的视角'/'view-8b4bea9d-5d87-47e3-8ca4-e63aee8217e6.json').read_text(encoding='utf-8'))
source_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (OLD/'用户保存的视角').iterdir() if p.is_file()}
atoms=model['atoms']; bonds=model['bonds']; lookup={a['label']:i for i,a in enumerate(atoms)}
xyz=np.array([a['xyz'] for a in atoms]); heavy=[i for i,a in enumerate(atoms) if a['element']!='H']
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':['Microsoft YaHei','Arial'],'svg.fonttype':'path','pdf.fonttype':42,'axes.unicode_minus':False})
BLUE='#226d99'; GOLD='#c29228'; DARKGOLD='#906b13'; RED='#ba3a4f'; INK='#263847'
base_radius={'C':.095,'N':.105,'O':.115,'H':.075}
palette={'C':'#667787','N':'#3182b6','O':'#d5666e','H':GOLD}

cases=[
 {'id':'noe27','number':27,'name':'C18 甲基与 H5','focus':['H18A','H18B','H18C','H5'],'ends':['H18B','H5'],'route':['C18','C4','C5'],'kind':'NOE','caption':'C18 甲基的整组氢与 H5 建立同侧参照。蓝色路径定位 C18–C4–C5，金色小球显示甲基的三个氢和 H5。'},
 {'id':'noe28','number':28,'name':'H5 与 H9','focus':['H5','H9'],'ends':['H5','H9'],'route':['C5','C10','C9'],'kind':'NOE','caption':'沿 C5–C10–C9 找到围绕 C10 的两个 CH。H5 与 H9 的空间联系把 H9 纳入已经建立的同侧邻域。'},
 {'id':'noe29','number':29,'name':'H1 与 H5','focus':['H1','H5'],'ends':['H1','H5'],'route':['C1','C10','C5'],'kind':'NOE','caption':'蓝色路径将 H1 和 H5 定位在 C10 两侧。两者的空间联系把 H1 接入 β 侧参照，因此 C1–OAc 取 α 向。'},
 {'id':'noe30','number':30,'name':'H1 与 H9','focus':['H1','H9'],'ends':['H1','H9'],'route':['C1','C10','C9'],'kind':'NOE','caption':'H1 与 H9 的空间联系补充了 H1–H5 的参照。两组联系共同核对 H1、H5、H9 在刚性骨架中的同侧分布。'},
 {'id':'noe31','number':31,'name':'H15 与 H7','focus':['H15','H7'],'ends':['H15','H7'],'route':['C15','C8','C7'],'kind':'NOE','caption':'C15–C8–C7 将两个氢定位在桥环的一侧。题谱的 4.18/约 2.03 ppm 区域联系结合桥环几何归到这一邻域；约 2.03 ppm 区域同时包含一个 H2。'},
 {'id':'noe32','number':32,'name':'H15 与 H14','focus':['H15','H14A'],'ends':['H15','H14A'],'route':['C15','C8','C14'],'kind':'NOE','caption':'这里显示 C14 上朝向 H15 的一侧氢，图中简记为 H14。约 1.04 ppm 区域与乙基甲基重叠；这一联系和 H15–H7 的区域联系共同支持 C15–OH 的 β 向。'},
 {'id':'j34','number':34,'name':'H9 与 H11 的邻位耦合','focus':['H9','H11'],'ends':['H9','H11'],'route':['C9','C11'],'kind':'J','caption':'沿 H9–C9–C11–H11 显示邻位耦合所涉及的四个原子。红色实线弧表示约 9.8 Hz 的主裂分；它结合 H9 的已定朝向支持 H11 的联合归属。'},
 {'id':'noe36','number':36,'name':'H11 与 H20 的模型配对','focus':['H11','H20'],'ends':['H11','H20'],'route':['C11','C9','C10','C20'],'kind':'NOE','caption':'蓝色路径把含氧环与含氮桥接到同一骨架中。图中展开约 4.00 ppm 合并氢区对 H20 的模型配对，并与 H9–H11 的邻位耦合交叉核对。'},
 {'id':'noe37','number':37,'name':'H13 与 H17 的模型配对','focus':['H13','H17B'],'ends':['H13','H17B'],'route':['C13','C12','C16','C17'],'kind':'NOE','caption':'沿 C13–C12–C16=C17 展开含氧氢区与末端烯氢的空间联系。图中采用完整相对模型的配对，H17 简记模型中的一个末端烯氢；C13 的独立取向继续保留未定。'},
]
for case in cases:
    case['visibleHydrogens']=case['focus']
    case['hydrogenLabels']={h:('H3-18' if h=='H18B' else 'H14' if h=='H14A' else 'H17' if h=='H17B' else h) for h in case['ends']}
    case['routeEdges']=[[lookup[a],lookup[b]] for a,b in zip(case['route'][:-1],case['route'][1:])]
    assert all(any({b['a'],b['b']}==set(e) for b in bonds) for e in case['routeEdges'])
    case['viewIndex']=3+cases.index(case)

def camera(direction):
    d=np.array(direction,float); d/=np.linalg.norm(d)
    up=np.array([0.,0.,1.]) if abs(d[2])<.90 else np.array([0.,1.,0.])
    right=np.cross(up,d);right/=np.linalg.norm(right)
    return np.column_stack([right,np.cross(d,right),d])

# Score entire rigid rotations while giving the displayed H atoms priority.
rotations=[np.array(r) for r in model['views']]+[np.array(front['rotationMatrix'])]
for k in range(1400):
    z=1-2*(k+.5)/1400; theta=k*np.pi*(3-np.sqrt(5));radius=np.sqrt(1-z*z)
    rotations.append(camera([radius*np.cos(theta),radius*np.sin(theta),z]))
R=np.array(rotations); q=np.einsum('ij,kjl->kil',xyz,R)
heavyq=q[:,heavy,:2]; pair=np.triu_indices(len(heavy),1)
dist=np.linalg.norm(heavyq[:,pair[0]]-heavyq[:,pair[1]],axis=2)
common=np.maximum(0,.43-dist)**2
general=common.sum(axis=1)*40
heavyedges=[b for b in bonds if b['a'] in heavy and b['b'] in heavy]
for b in heavyedges:
    length=np.linalg.norm(q[:,b['a'],:2]-q[:,b['b'],:2],axis=1)
    general+=np.maximum(0,.63-length)**2*15

def focus_score(case):
    score=general.copy(); inds=[lookup[h] for h in case['focus']]
    ends=[lookup[h] for h in case['ends']]
    distance=np.linalg.norm(q[:,ends[0],:2]-q[:,ends[1],:2],axis=1)
    score+=np.maximum(0,1.18-distance)**2*18
    score+=np.maximum(0,distance-3.0)**2*.30
    for i in inds:
        others=[j for j in heavy+inds if j!=i]
        d=np.linalg.norm(q[:,i,None,:2]-q[:,others,:2],axis=2)
        score+=np.sum(np.maximum(0,.56-d)**2,axis=1)*75
        # A displayed H should be on an exposed face of the cage.
        score+=np.sum(np.maximum(0,.70-d)**2*(q[:,others,2]>q[:,i,None,2]),axis=1)*45
        for b in heavyedges:
            start=q[:,b['a'],:2];v=q[:,b['b'],:2]-start
            vv=(v*v).sum(axis=1); t=((q[:,i,:2]-start)*v).sum(axis=1)/(vv+1e-12)
            d=np.linalg.norm(q[:,i,:2]-start-t[:,None]*v,axis=1)
            score+=np.maximum(0,.35-d)**2*((t>.08)&(t<.92))*38
    for a,b in case['routeEdges']:
        length=np.linalg.norm(q[:,a,:2]-q[:,b,:2],axis=1)
        score+=np.maximum(0,.92-length)**2*22
    return score

for case in cases:
    scores=focus_score(case); ix=int(scores.argmin()); rot=R[ix].copy()
    # Use only a proper roll: the interacting hydrogen pair reads left to right.
    a,b=[lookup[h] for h in case['ends']]; v=(xyz[b]-xyz[a])@rot
    angle=math.atan2(v[1],v[0])
    roll=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1.]])
    rot=rot@roll
    assert abs(np.linalg.det(rot)-1)<1e-9
    case['rotationMatrix']=rot.tolist(); case['score']=float(scores[ix])
    case['settings']={'view':case['viewIndex'],'rx':0,'ry':0,'atom':1.4,'bond':1.4,'zoom':1,'labels':'focus','hydrogens':'focus'}
    print(json.dumps({'case':case['id'],'selected_candidate':ix,'score':case['score']}),flush=True)

def draw_model(ax,positions,rotation,case=None,overview=False):
    p=np.asarray(positions)@np.asarray(rotation); visible=heavy+([lookup[h] for h in case['focus']] if case else [])
    keep=set(visible);edges=[b for b in bonds if b['a'] in keep and b['b'] in keep]
    focus=set(lookup[h] for h in case['focus']) if case else set()
    route=set(lookup[c] for c in case['route']) if case else set()
    route_edges={frozenset(e) for e in case['routeEdges']} if case else set()
    rr={i:base_radius[atoms[i]['element']]*1.4 for i in visible}
    objects=[];depthmin,depthmax=p[visible,2].min(),p[visible,2].max()
    def color(index):
        if index in focus:return GOLD
        if index in route:return BLUE
        return palette[atoms[index]['element']] if not case else {'C':'#99a6b2','N':'#82adca','O':'#d69298','H':GOLD}[atoms[index]['element']]
    def intervals(b,index):
        a,c=b['a'],b['b'];start,end=p[a],p[c];v=end[:2]-start[:2];length=np.linalg.norm(v)
        if length<1e-8:return []
        cuts=[(0,rr[a]/length),(1-rr[c]/length,1)]
        for j,other in enumerate(edges):
            u,w=other['a'],other['b']
            if index==j or len({a,c,u,w})<4:continue
            delta=p[u,:2]-start[:2]; other_v=p[w,:2]-p[u,:2]
            den=v[0]*other_v[1]-v[1]*other_v[0]
            if abs(den)<1e-9:continue
            t=(delta[0]*other_v[1]-delta[1]*other_v[0])/den;h=(delta[0]*v[1]-delta[1]*v[0])/den
            if 0<t<1 and 0<h<1 and start[2]+t*(end[2]-start[2])<p[u,2]+h*(p[w,2]-p[u,2]):
                gap=.105/length;cuts.append((t-gap,t+gap))
        for i in visible:
            if i in (a,c):continue
            t=((p[i,:2]-start[:2])@v)/(length*length)
            if not 0<t<1:continue
            d=np.linalg.norm(p[i,:2]-start[:2]-t*v); r=rr[i]*1.02
            if d<r and p[i,2]>start[2]+t*(end[2]-start[2]):
                half=np.sqrt(r*r-d*d)/length;cuts.append((t-half,t+half))
        merged=[]
        for lo,hi in sorted((max(0,lo),min(1,hi)) for lo,hi in cuts):
            if merged and lo<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],hi))
            else:merged.append((lo,hi))
        return [(merged[j][1],merged[j+1][0]) for j in range(len(merged)-1) if merged[j][1]<merged[j+1][0]]
    for ei,b in enumerate(edges):
        a,c=b['a'],b['b']; start,end=p[a],p[c];vv=end[:2]-start[:2];length=np.linalg.norm(vv)
        if length<1e-8:continue
        normal=np.array([-vv[1],vv[0]])/length
        offsets=[0] if b['order']==1 else [-.043,.043]
        strong=frozenset((a,c)) in route_edges or a in focus or c in focus
        for off in offsets:
            for lo,hi in intervals(b,ei):
                count=max(2,int(32*(hi-lo)))
                for k in range(count):
                    t0=lo+(hi-lo)*k/count;t1=lo+(hi-lo)*(k+1)/count
                    u=start+t0*(end-start);w=start+t1*(end-start)
                    col=BLUE if strong else ({'C':'#99a6b2','N':'#82adca','O':'#d69298','H':GOLD}[atoms[a if (t0+t1)/2<.5 else c]['element']] if case else palette[atoms[a if (t0+t1)/2<.5 else c]['element']])
                    objects.append(((u[2]+w[2])/2,'bond',(u[:2]+normal*off,w[:2]+normal*off,col,strong)))
    for i in visible:objects.append((p[i,2],'atom',i))
    for layer,(z,kind,item) in enumerate(sorted(objects,key=lambda o:o[0]),10):
        fade=.10*(1-(z-depthmin)/(depthmax-depthmin+1e-12))
        if kind=='bond':
            u,w,col,strong=item;rgb=np.array(to_rgb(col));rgb=rgb+(1-rgb)*fade
            ax.plot([u[0],w[0]],[u[1],w[1]],color=rgb,lw=(1.5 if strong else 1.15)*1.4,solid_capstyle='round',zorder=layer)
        else:
            i=item;xy=p[i,:2];r=rr[i];rgb=np.array(to_rgb(color(i)));rgb=rgb+(1-rgb)*fade
            ax.add_patch(Circle(xy,r,facecolor=rgb,ec='#926b1d' if i in focus else 'white',lw=.6 if i in focus else .4,zorder=layer))
            ax.add_patch(Circle(xy+[-r*.25,r*.30],r*.31,facecolor='white',alpha=.34,lw=0,zorder=layer+.1))
    extra=[];curve_points=np.empty((0,2))
    if case:
        a,b=[lookup[h] for h in case['ends']]; start,end=p[a,:2],p[b,:2];v=end-start;length=np.linalg.norm(v)
        normal=np.array([-v[1],v[0]])/(length+1e-12)
        trials=[]
        for sign in [-1,1]:
            for offset in [.7,1.0,1.35,1.7]:
                control=(start+end)/2+normal*offset*sign
                tt=np.linspace(.10,.90,35)[:,None]
                cp=(1-tt)**2*start+2*(1-tt)*tt*control+tt**2*end
                distances=np.linalg.norm(cp[:,None,:]-p[visible,None,:2].transpose(1,0,2),axis=2)
                cost=float(np.maximum(0,.32-distances).sum()*10+offset*.15)
                trials.append((cost,control,cp,sign,offset))
        _,control,curve_points,sign,offset=min(trials,key=lambda x:x[0])
        arc=FancyArrowPatch(start,end,connectionstyle=f'arc3,rad={-sign*offset/(length+1e-12):.5f}',arrowstyle='<->',mutation_scale=9,lw=1.2,color=RED,linestyle='-' if case['kind']=='J' else (0,(4.5,3.5)),shrinkA=8,shrinkB=8,zorder=9000)
        arc.set_path_effects([pe.Stroke(linewidth=2.6,foreground="white"),pe.Normal()]);ax.add_patch(arc)
        midpoint=(start+end)/2+normal*sign*(offset*.5+.16)
        tag='J ≈ 9.8 Hz' if case['kind']=='J' else 'NOE'
        ax.text(*midpoint,tag,ha='center',va='center',fontsize=9,color=RED,bbox={'facecolor':'white','edgecolor':'none','pad':1},zorder=9002)
        extra.extend([midpoint,*curve_points])
    labels=[]
    if case:
        labels=[(case['hydrogenLabels'][h],lookup[h],True) for h in case['ends']]
        labels.extend((c,lookup[c],False) for c in case['route'])
    placed=[];labelboxes=[]
    for label,i,is_h in labels:
        origin=p[i,:2];candidates=[];ww=.14*len(label)+.16;hh=.31 if is_h else .27
        for radius in [.40,.56,.74,.96,1.2]:
            for angle in np.linspace(0,2*np.pi,32,endpoint=False):
                target=origin+radius*np.array([np.cos(angle),np.sin(angle)])
                # Distance to the text rectangle, rather than its centre.
                delta=np.maximum(0,np.abs(p[visible,:2]-target)-[ww/2,hh/2])
                distance=np.linalg.norm(delta,axis=1)
                cost=float(np.maximum(0,.15-distance).sum()*16+radius*.06)
                for tx,tw,th in labelboxes:
                    gap=np.maximum(0,np.abs(tx-target)-[(tw+ww)/2,(th+hh)/2])
                    cost+=max(0,.20-np.linalg.norm(gap))*35
                for b in edges:
                    start=p[b['a'],:2];v=p[b['b'],:2]-start
                    t=np.clip(((target-start)@v)/(v@v+1e-12),0,1)
                    cost+=max(0,.20-np.linalg.norm(target-start-t*v))**2*20
                if len(curve_points):cost+=float(np.maximum(0,.25-np.linalg.norm(curve_points-target,axis=1)).sum())*4
                candidates.append((cost,target))
        target=min(candidates,key=lambda x:x[0])[1];placed.append(target);labelboxes.append((target,ww,hh))
        ax.plot([origin[0],target[0]],[origin[1],target[1]],color=DARKGOLD if is_h else '#7d919f',lw=.55,zorder=10000)
        ax.text(*target,label,fontsize=11.5 if is_h else 9,weight='bold' if is_h else 'normal',ha='center',va='center',color=DARKGOLD if is_h else '#557381',bbox={'facecolor':'white','edgecolor':'none','pad':.6},zorder=10001)
    bounds=np.array([*p[visible,:2],*placed,*extra]);lo=bounds.min(axis=0)-.42;hi=bounds.max(axis=0)+.42
    ax.set_xlim(lo[0],hi[0]);ax.set_ylim(lo[1],hi[1]);ax.set_aspect('equal');ax.axis('off')
    return {'visibleAtomLabels':[atoms[i]['label'] for i in visible],'visibleHydrogens':[atoms[i]['label'] for i in focus],'labelCount':len(labels)}

def savefig(fig,directory,stem):
    fig.savefig(directory/(stem+'.png'),dpi=230,facecolor='white')
    fig.savefig(directory/(stem+'.svg'),facecolor='white')

fig=plt.figure(figsize=(15.6,6.4),facecolor='white');fig.text(.04,.94,'骨架正面与双侧观察',fontsize=19,color=INK)
for i,(name,positions,rotation) in enumerate([
    ('骨架正面',front['atomPositions'],front['rotationMatrix']),
    ('视角 A',xyz,model['views'][0]),('视角 B',xyz,model['views'][1])]):
    ax=fig.add_axes([.025+i*.325,.16,.30,.67]);draw_model(ax,positions,rotation,overview=True)
    fig.text(.175+i*.325,.84,name,ha='center',fontsize=13,color=INK)
fig.text(.04,.075,'三个视角均采用原子大小 1.4、键杆粗细 1.4。正面图沿用保存的展示坐标，部分键为便于观察而拉长。',fontsize=10.5,color='#657b8c')
savefig(fig,OUT/'三维配图','骨架三视角总览_v011');plt.close(fig)

old2d=DATA/'化学线式图_v021i'/'配图'
for case in cases:
    original=next(old2d.glob(f"图{case['number']}_*.png"))
    target=OUT/'原有二维图'/original.name;shutil.copy2(original,target)
    case['twoDimensionalFile']='原有二维图/'+target.name
    case['twoDimensionalSHA256']=hashlib.sha256(original.read_bytes()).hexdigest()
    assert hashlib.sha256(target.read_bytes()).hexdigest()==case['twoDimensionalSHA256']
    svg=original.with_suffix('.svg')
    if svg.exists():shutil.copy2(svg,OUT/'原有二维图'/svg.name)
    fig,ax=plt.subplots(figsize=(7.6,6.4),facecolor='white');fig.subplots_adjust(left=.02,right=.98,bottom=.035,top=.975)
    case['displayCheck']=draw_model(ax,xyz,case['rotationMatrix'],case)
    stem=f"图{case['number']}_三维_{case['id']}_v011"
    savefig(fig,OUT/'三维配图',stem);plt.close(fig)
    case['threeDimensionalFile']='三维配图/'+stem+'.png'

def text_wrap(text,width):
    # Chinese wraps on characters, with compact Latin tokens kept where feasible.
    rows=[];line='';count=0
    for c in text:
        units=1 if ord(c)>255 else .52
        if count+units>width:rows.append(line);line='';count=0
        line+=c;count+=units
    if line:rows.append(line)
    return '\n'.join(rows)

pdf=OUT/'NOE逐组二维与三维对照_v011.pdf'
with PdfPages(pdf) as book:
    fig=plt.figure(figsize=(11.69,8.27),facecolor='white')
    fig.text(.06,.91,'骨架视角与 NOE 空间关系',fontsize=22,color=INK)
    fig.text(.06,.865,'沿用已有二维结构图，为每组相关补充独立观察方向的三维图。',fontsize=11,color='#61798b')
    ax=fig.add_axes([.045,.23,.91,.59]);ax.imshow(plt.imread(OUT/'三维配图'/'骨架三视角总览_v011.png'));ax.axis('off')
    fig.text(.06,.155,text_wrap('正面图采用你保存的展示坐标；A、B 采用原近似模型。后续 NOE 图通过刚性旋转选择观察方向，显示每组涉及的氢与骨架定位路径。',80),fontsize=11,color=INK,linespacing=1.8)
    fig.text(.06,.06,'金色：本组氢    蓝色：骨架定位路径    红色虚线：NOE    红色实线：邻位耦合',fontsize=10,color='#657b8c')
    book.savefig(fig);plt.close(fig)
    for page,case in enumerate(cases,2):
        fig=plt.figure(figsize=(11.69,8.27),facecolor='white')
        fig.text(.055,.92,case['name'],fontsize=20,color=INK)
        fig.text(.055,.877,'原有二维结构图',fontsize=11,color='#61798b');fig.text(.535,.877,'新增三维观察图',fontsize=11,color='#61798b')
        left=fig.add_axes([.035,.275,.465,.575]);left.imshow(plt.imread(OUT/case['twoDimensionalFile']));left.axis('off')
        right=fig.add_axes([.51,.275,.47,.575]);draw_model(right,xyz,case['rotationMatrix'],case)
        fig.text(.06,.185,text_wrap(case['caption'],81),fontsize=11,color=INK,linespacing=1.8)
        fig.text(.06,.08,'金色氢 · 蓝色定位路径 · '+('红色实线耦合弧' if case['kind']=='J' else '红色虚线空间相关'),fontsize=10,color='#657b8c')
        fig.text(.93,.05,str(page),ha='right',fontsize=10,color='#8293a1')
        book.savefig(fig)
        fig.savefig(OUT/'双图对照'/f"图{case['number']}_二维三维对照_v011.png",dpi=180,facecolor='white')
        plt.close(fig)

payload={'version':'v011','modelFingerprint':model['fingerprint'],'atomSize':1.4,'bondSize':1.4,'frontUserView':front,
         'cases':cases,'geometryForNOE':'original_approximate_model','goldFocusHydrogens':True,'original2DUnchanged':True,
         'views':[model['views'][0],model['views'][1],front['rotationMatrix']]+[c['rotationMatrix'] for c in cases]}
with (OUT/'NOE视角与配图设置_v011.json').open('x',encoding='utf-8') as f:json.dump(payload,f,ensure_ascii=False,indent=2)
with (OUT/'使用说明_v011.txt').open('x',encoding='utf-8') as f:f.write('本次保留原有二维图，只新增三维配图。\n\n总览依次展示你保存的骨架正面、视角 A、视角 B，球与杆的显示倍率均为 1.4。正面图保留你为美观调整的坐标；NOE 分组采用原近似模型，只作整体旋转。\n\n每组显示有关的氢，氢为金色，骨架路径为蓝色，NOE 用红色虚线弧，邻位耦合用红色实线弧。C18 甲基按整组氢表示，H14 与 H17 标签用于模型定位，图36、37保留合并氢区的模型配对含义。\n\nC13 采用完整相对模型，题谱中的独立取向仍保留未定。三维图用于理解谱学归属与相对位置。所有历史版本和已保存坐标保留。\n')
assert all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest for path,digest in source_hashes.items())
with (OUT/'输入保留与几何核验_v011.json').open('x',encoding='utf-8') as f:json.dump({'sourceHashes':source_hashes,'userSavesPreserved':True,'original2DUnchanged':True,'rotationDeterminants':[float(np.linalg.det(c['rotationMatrix'])) for c in cases],'NOECoordinateChanges':0,'caseCount':len(cases),'NOECount':sum(c['kind']=='NOE' for c in cases),'atoms':len(atoms),'bonds':len(bonds)},f,ensure_ascii=False,indent=2)
print(json.dumps({'out':str(OUT),'NOE':8,'J':1,'pdf':str(pdf)},ensure_ascii=True),flush=True)
