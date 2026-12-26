from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parent
source=(ROOT/'prepare_homework_figures.py').read_text(encoding='utf-8').split('fig,axes=plt.subplots(4,1',1)[0]
source=source.replace("OUT=ROOT.parent/'解谱作业_正推稿'","OUT=ROOT/'无模板配图_v012'")
assert not (ROOT/'无模板配图_v012').exists()
exec(compile(source,'strict_spectral_helpers','exec'))
from matplotlib.patches import FancyBboxPatch
sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import networkx as nx

def node(ax,x,y,label,size=15):
    ax.text(x,y,label,ha='center',va='center',fontsize=size,bbox={'facecolor':'white','edgecolor':'#9cabb5','boxstyle':'circle,pad=.30'})
def box(ax,x,y,w,h,text,size=12):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.025',facecolor='#eef3f6',edgecolor='#acb9c1'))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=size,linespacing=1.5)
def chain(ax,names,kinds):
    ax.set_axis_off();ax.set_xlim(-.55,len(names)-.45);ax.set_ylim(-.8,.8)
    for i,(name,kind) in enumerate(zip(names,kinds)):
        if i:ax.plot([i-1+.15,i-.15],[0,0],color='#3c5870',lw=2)
        node(ax,i,0,name,17);ax.text(i,-.56,kind,ha='center',fontsize=10)

fig,axes=plt.subplots(2,3,figsize=(12.5,6.4),gridspec_kw={'height_ratios':[1,2.4]},constrained_layout=True)
chain(axes[0,0],['E','T','Q'],['CH(OAc)','CH2','CH2'])
chain(axes[0,1],['K','V','O'],['CH','CH2','CH'])
ax=axes[0,2];ax.set_axis_off();ax.set_xlim(0,1);ax.set_ylim(0,1)
box(ax,.27,.08,.46,.30,'F、G 合并氢区',11)
for x,word in [(.12,'N'),(.5,'P'),(.88,'S')]:
    ax.text(x,.80,word,ha='center',fontsize=14)
    ax.annotate('',xy=(.50,.38),xytext=(x,.68),arrowprops={'arrowstyle':'->','color':'#245278','lw':1})
contour(axes[1,0],'05_COSY',1.25,2.65,5.15,5.40,'酯化氢对脂肪氢区',.08)
contour(axes[1,1],'05_COSY',1.25,2.30,1.28,1.60,'1.45 ppm 所在的自旋系统',.08)
contour(axes[1,2],'05_COSY',1.50,3.05,3.90,4.10,'含氧合并区对 1.65、2.90 ppm',.04)
save(fig,'图14_COSY片段与含氧区域联系.png')

fig,axes=plt.subplots(1,3,figsize=(12.5,4.1),constrained_layout=True)
for ax,attach,title,word in [(axes[0],0,'H 接 K：价态允许','H 到 V 可沿 H–K–V 传递。'),(axes[1],2,'H 接 O：价态允许','H 到 V 可沿 H–O–V 传递。'),(axes[2],1,'H 直接接 V：价态冲突','V 已有两个碳键和两个氢，\n再加一个碳键即超过四价。')]:
    ax.set_axis_off();ax.set_xlim(-.5,2.5);ax.set_ylim(-1,1.35)
    for i,label in enumerate(['K','V','O']):
        if i:ax.plot([i-1+.1,i-.1],[0,0],color='#405869',lw=2)
        node(ax,i,0,label);ax.text(i,-.4,['CH','CH2','CH'][i],ha='center',fontsize=11)
    color='#245278' if attach!=1 else '#b04e36'
    ax.plot([attach,attach],[.1,.8],color=color,lw=2);node(ax,attach,1,'H')
    ax.text(1,-.82,word,ha='center',fontsize=11,linespacing=1.5);ax.set_title(title,fontsize=13)
save(fig,'图30_H桥接两端的比较.png')

fig,ax=plt.subplots(figsize=(10.8,4.8),constrained_layout=True)
ax.set_axis_off();ax.set_xlim(-2.8,2.8);ax.set_ylim(-1.5,2.2)
xy={'E':(0,1.5),'T':(-1.25,.5),'B':(1.25,.5),'Q':(-1.9,-.5),'C':(.7,-.5),'Y':(2,-.5)}
for a,b in [('E','T'),('T','Q'),('E','B'),('B','C'),('B','Y')]:
    p=xy[a];q=xy[b];ax.plot([p[0],q[0]],[p[1],q[1]],color='#405869',lw=2)
for label,p in xy.items():node(ax,*p,label)
ax.text(-2.6,1.55,'检验 B–E 方案',fontsize=15,color='#245278')
ax.text(0,-1.05,'从 E 出发走两根碳间键，可到 T、B、Q、C 和一个 Y。\n只有 Y 尚可承担 50–52 或 44 ppm 的目标；两个不同碳区不能同时由一个 Y 占据。',ha='center',fontsize=12,linespacing=1.6)
ax.text(0,2,'这一冲突以相应 HMBC 均按二键、三键路径解释为条件。',ha='center',fontsize=12)
save(fig,'图31_B与E连接的条件性排除.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,5),constrained_layout=True)
contour(axes[0],'07_HMBC',.66,.78,28,61,'0.72 ppm 甲基的独立碳区相关',.05)
ax=axes[1];ax.set_axis_off();ax.set_xlim(0,1);ax.set_ylim(0,1)
box(ax,.18,.72,.64,.18,'U（甲基）→ R、Q、I 与 50–52 ppm 区域',11)
box(ax,.05,.30,.90,.28,'若甲基接季碳，并按二、三键解释这些相关：\nU 接 R：R 的另一邻接碳可以是 K、J 或 M。\nU 接 J 或 M：相应季碳可再接 R、Q、I。',12)
ax.set_title('同时保留五种甲基邻域安排',fontsize=13)
save(fig,'图32_甲基邻域的五种安排.png')

audit=json.loads((ROOT/'无模板候选核验_v012b'/'候选连接排除与敏感性.json').read_text(encoding='utf-8'))
witnesses=list(audit['two_constitutionally_distinct_witnesses'].values())
union=nx.Graph()
for item in witnesses:union.add_edges_from(item['edges'])
position=nx.spring_layout(union,seed=21,iterations=500)
edge_sets=[{frozenset(e) for e in w['edges']} for w in witnesses]
fig,axes=plt.subplots(1,2,figsize=(12.5,6.4),constrained_layout=True)
for order,(ax,witness) in enumerate(zip(axes,witnesses)):
    edges=edge_sets[order];other=edge_sets[1-order]
    for a,b in witness['edges']:
        p=position[a];q=position[b];color='#b04e36' if frozenset((a,b)) not in other else '#5d6b76'
        if {a,b}=={'B','C'}:
            v=q-p;normal=np.array([-v[1],v[0]])/np.linalg.norm(v)
            for delta in [-.009,.009]:
                u=p+normal*delta;t=q+normal*delta;ax.plot([u[0],t[0]],[u[1],t[1]],color=color,lw=1.5)
        else:ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=1.5)
    for label,p in position.items():
        shown='氮' if label=='氮' else label
        ax.text(*p,shown,ha='center',va='center',fontsize=13,bbox={'facecolor':'white','edgecolor':'#adb6bc','boxstyle':'circle,pad=.17'})
    ax.set_xlim(-1.12,1.12);ax.set_ylim(-1.12,1.12);ax.set_aspect('equal');ax.set_axis_off()
    ax.set_title(['平面反例甲：H–K','平面反例乙：H–O'][order],fontsize=15)
fig.supxlabel('两图均外接 氮–L–X、E–OAc 及 D/F/G–OH；红线突出不同的连接。\n图示只表达邻接关系，平面位置不表示空间距离或立体朝向。',fontsize=12)
save(fig,'图33_两个不同的平面完成图.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,4.6),constrained_layout=True)
contour(axes[0],'06_NOESY',5.21,5.35,1.25,1.80,'5.27 ppm 峰组对 1.45、1.65 ppm',.08,both=True)
contour(axes[1],'06_NOESY',4.12,4.25,.93,2.13,'4.18 ppm 对 2.03、1.04 ppm 区域',.065,both=True)
save(fig,'图35_已观察到的NOESY氢区.png')

fig=plt.figure(figsize=(12.5,6.2),constrained_layout=True);grid=fig.add_gridspec(2,2,width_ratios=[1,1.05])
ax1=fig.add_subplot(grid[0,0]);ax2=fig.add_subplot(grid[1,0]);ax3=fig.add_subplot(grid[:,1])
contour(ax1,'06_NOESY',3.91,4.09,3.29,3.46,'3.37 ppm 氢对含氧合并区',.08,both=True)
contour(ax2,'06_NOESY',3.91,4.09,5.06,5.19,'5.13 ppm 烯氢对含氧合并区',.08,both=True)
ax3.set_axis_off();ax3.set_xlim(0,1);ax3.set_ylim(0,1)
box(ax3,.08,.39,.84,.20,'F、G 所连氢\n约 4.00 ppm 合并区域',15)
box(ax3,.24,.78,.52,.13,'H 所连氢：3.37 ppm',13)
box(ax3,.24,.08,.52,.13,'C 所连烯氢：5.13 ppm',13)
for bottom,top in [(.59,.78),(.21,.39)]:
    ax3.annotate('',xy=(.5,bottom),xytext=(.5,top),arrowprops={'arrowstyle':'<->','color':'#245278','lw':2})
ax3.text(.75,.68,'区域相关',fontsize=12,ha='center',color='#245278');ax3.text(.75,.28,'区域相关',fontsize=12,ha='center',color='#245278')
ax3.set_title('同一个合并区关联两个氢区',fontsize=14)
save(fig,'图36_含氧合并区的空间联系.png')

fig,axes=plt.subplots(1,2,figsize=(10.7,3.4),constrained_layout=True)
for ax,label in zip(axes,['F','G']):
    ax.set_axis_off();ax.set_xlim(-.5,1.8);ax.set_ylim(-.6,.8)
    node(ax,0,0,label,22)
    t=np.linspace(0,1,140);ax.plot(.18+.88*t,.05*np.sin(12*np.pi*t),color='#405869',lw=1.8)
    ax.text(1.14,0,'OH',va='center',fontsize=23)
    ax.text(.60,-.38,'羟基存在；取向未独立分辨。',ha='center',fontsize=12)
fig.suptitle('两个含氧位点保留未定的相对取向',fontsize=16)
save(fig,'图34_F与G羟基取向未定.png')
print('Created template-free constraint, counterexample and unresolved-stereochemistry figures.')
