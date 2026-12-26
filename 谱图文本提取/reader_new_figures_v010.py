from pathlib import Path
import json
ROOT = Path(__file__).resolve().parent
OUT = ROOT / '读者复核_v010'
FIG = OUT / '新增配图'
assert not FIG.exists()
FIG.mkdir(parents=True)
source = (ROOT / 'prepare_homework_figures.py').read_text(encoding='utf-8').split('fig,axes=plt.subplots(4,1',1)[0]
source = source.replace("OUT=ROOT.parent/'解谱作业_正推稿'", "OUT=ROOT/'读者复核_v010'").replace("FIG=OUT/'配图'", "FIG=OUT/'新增配图'")
exec(compile(source, 'reader_figure_helpers', 'exec'))
from matplotlib.patches import FancyBboxPatch

def box(ax,x,y,w,h,text,size=12,color='#edf2f6'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.018',facecolor=color,edgecolor='#9eafb9',lw=1))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=size,linespacing=1.6)

fig,ax=plt.subplots(figsize=(11.8,3.2),constrained_layout=True)
ax.set_axis_off();ax.set_xlim(0,1);ax.set_ylim(0,1)
ax.text(.5,.83,'5.27（app dd，1H）',ha='center',fontsize=27,color='#245278')
for x,word,detail in [(.02,'5.27','化学位移，单位 ppm\n说明信号出现在谱图的哪里'),(.36,'app dd','表观双二重峰\n描述这一组信号的裂分外观'),(.70,'1H','这一组信号代表一个氢\n来自积分与碳氢类型的共同判断')]:
    box(ax,x,.12,.28,.43,word+'\n'+detail,size=12)
ax.text(.5,.015,'位置、裂分和氢数分别回答三个问题；四条谱线仍可共同属于一个氢。',ha='center',fontsize=12)
save(fig,'图23_氢信号记法的三个含义.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,4.1),constrained_layout=True)
for ax,labels,title in [(axes[0],['氢','U','R'],'甲基氢到 R：两根键'),(axes[1],['氢','U','R','Q'],'甲基氢到 Q：三根键')]:
    ax.set_axis_off();ax.set_xlim(-.35,3.35);ax.set_ylim(-.6,.9)
    for i,label in enumerate(labels):
        if i:ax.plot([i-1+.16,i-.16],[0,0],color='#245278',lw=2)
        ax.text(i,0,label,ha='center',va='center',fontsize=20,bbox={'facecolor':'white','edgecolor':'#a5b7c2','boxstyle':'circle,pad=.25'})
    ax.set_title(title,fontsize=15)
    ax.text((len(labels)-1)/2,-.42,'U、R、Q 是碳谱标签；左端“氢”是元素。',ha='center',fontsize=11)
fig.suptitle('同一甲基的 HMBC 同时联系直接相邻的碳和再远一层的碳',fontsize=16)
save(fig,'图24_HMBC路径与键数.png')

fig,axes=plt.subplots(1,3,figsize=(12.8,4.5),constrained_layout=True)
for ax,labels,kinds,endpoint,title,explanation in [
    (axes[0],['C5','C6','C7'],['CH','CH2','CH'],2,'denudatine：C7–C20','桥键落在 CH 上；\nC6 保持两个碳键和两个氢。'),
    (axes[1],['C5','C6','C7'],['CH','CH2','CH'],1,'napelline：C6–C20','若 C6 再接 C20，\n它将由 CH2 改为 CH。'),
    (axes[2],['C13','C14','C8'],['CH(OH)','CH2','无氢碳'],1,'hetidine：C14–C20','若 C14 再接 C20，\n它将由 CH2 改为 CH。')]:
    ax.set_axis_off();ax.set_xlim(-.5,2.5);ax.set_ylim(-1.05,1.35)
    for i,(label,kind) in enumerate(zip(labels,kinds)):
        if i:ax.plot([i-1+.15,i-.15],[0,0],color='#586c7a',lw=2)
        ax.text(i,0,label,ha='center',va='center',fontsize=15,bbox={'facecolor':'#edf2f5','edgecolor':'none','boxstyle':'circle,pad=.35'})
        ax.text(i,-.42,kind,ha='center',fontsize=12)
    color='#245278' if endpoint==2 else '#b15d36'
    ax.plot([endpoint,endpoint],[.16,.95],lw=2.5,color=color)
    ax.text(endpoint,1.10,'C20',ha='center',fontsize=15,color=color)
    ax.text(1,-.92,explanation,ha='center',fontsize=11,linespacing=1.5)
    ax.set_title(title,fontsize=13)
save(fig,'图25_候选桥键与碳氢类型.png')

model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
letters={v:k for k,v in model['letter_to_structural_number'].items()}
pos={1:(-1.2,.7),2:(-2,.2),3:(-2,-.9),4:(-1.2,-1.4),5:(-.4,-.9),6:(.4,-1.4),7:(1.2,-.9),8:(1.2,.2),9:(.4,.7),10:(-.4,.2),11:(.4,1.8),12:(1.2,2.3),13:(.75,3.4),14:(.75,1),15:(2,.7),16:(2,1.8),17:(2.9,2.3),18:(-.45,-2.1),19:(-1.9,-2.05),20:(-.4,1.3),'N':(-1.25,-.15)}
base=[(1,2),(2,3),(5,6),(6,7),(9,11),(11,12),(12,13),(13,14),(16,17),(4,18),(4,3),(4,5),(4,19),(19,'N'),('N',20)]
groups=[[(1,10),(5,10),(10,20)],[(20,7),(10,9),(9,8),(8,7),(8,14)],[(8,15),(15,16),(16,12)]]
fig,axes=plt.subplots(2,2,figsize=(11.8,10.5),constrained_layout=True)
drawn=list(base)
for index,ax in enumerate(axes.ravel()):
    current=[] if index==0 else groups[index-1]
    drawn.extend(current)
    hot={frozenset(e) for e in current}
    nodes={v for e in drawn for v in e}
    for a,b in drawn:
        p=np.array(pos[a]);q=np.array(pos[b]);v=q-p
        color='#b44531' if frozenset((a,b)) in hot else '#405565'
        if {a,b}=={11,12}:
            t=(.75-p[0])/(q[0]-p[0])
            for start,end in [(0,t-.075),(t+.075,1)]:
                u=p+v*start;w=p+v*end;ax.plot([u[0],w[0]],[u[1],w[1]],color=color,lw=1.6)
        elif {a,b}=={16,17}:
            normal=np.array([-v[1],v[0]])/np.linalg.norm(v)
            for delta in [-.04,.04]:
                u=p+normal*delta;w=q+normal*delta;ax.plot([u[0],w[0]],[u[1],w[1]],color=color,lw=1.6)
        else:
            back=frozenset((a,b)) in {frozenset(x) for x in [(4,19),(19,'N'),('N',20),(20,10),(20,7),(13,12)]}
            ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=1.6,ls='--' if back else '-')
    for name in nodes:
        ax.text(*pos[name], '氮' if name=='N' else letters[name],ha='center',va='center',fontsize=13,bbox={'facecolor':'white','edgecolor':'none','boxstyle':'circle,pad=.20'})
    ax.set_xlim(-2.35,3.3);ax.set_ylim(-2.4,3.7);ax.set_aspect('equal');ax.set_axis_off()
    ax.set_title(['氢链、甲基邻域和含氮片段','纳入六元环一侧的桥头连接','纳入氮桥与另一侧桥头连接','接入 D–B–P 及末端双键'][index],fontsize=13)
save(fig,'图26_骨架连接逐步合并.png')

cycles=[([1,2,3,4,5,10],'六元碳环：C1 所在的环'),([5,6,7,20,10],'五元碳环：含 C7–C20'),([7,8,9,10,20],'五元碳环：两个桥头之间'),([4,5,10,20,'N',19],'六元含氮环'),([8,9,11,12,13,14],'六元碳环：C11、C13 所在的环'),([8,15,16,12,13,14],'六元碳环：C15、C16 所在的环')]
fig,axes=plt.subplots(2,3,figsize=(12.7,6.6),constrained_layout=True)
for ax,(cycle,title) in zip(axes.ravel(),cycles):
    xy=np.array([(np.cos(np.pi/2+2*np.pi*i/len(cycle)),np.sin(np.pi/2+2*np.pi*i/len(cycle))) for i in range(len(cycle))])
    for i in range(len(cycle)):
        a=xy[i];b=xy[(i+1)%len(cycle)];ax.plot([a[0],b[0]],[a[1],b[1]],color='#245278',lw=2)
    for p,label in zip(xy,cycle):
        ax.text(*p,'氮' if label=='N' else 'C'+str(label),ha='center',va='center',fontsize=15,bbox={'facecolor':'white','edgecolor':'none','pad':3})
    ax.set_xlim(-1.4,1.4);ax.set_ylim(-1.3,1.3);ax.set_aspect('equal');ax.set_axis_off();ax.set_title(title,fontsize=12)
save(fig,'图27_六条独立闭合路线.png')

fig=plt.figure(figsize=(12.5,6.2),constrained_layout=True);grid=fig.add_gridspec(2,2,width_ratios=[1,1.05])
ax1=fig.add_subplot(grid[0,0]);ax2=fig.add_subplot(grid[1,0]);ax3=fig.add_subplot(grid[:,1])
contour(ax1,'06_NOESY',3.91,4.09,3.29,3.46,'H20 对约 4.00 ppm 含氧氢区',.08,both=True)
contour(ax2,'06_NOESY',3.91,4.09,5.06,5.19,'烯氢对约 4.00 ppm 含氧氢区',.08,both=True)
ax3.set_axis_off();ax3.set_xlim(0,1);ax3.set_ylim(0,1)
box(ax3,.05,.39,.90,.20,'约 4.00 ppm 合并区\n同时包含 H11 和 H13',size=16)
box(ax3,.24,.77,.52,.13,'H20 所在区域',size=15)
box(ax3,.24,.08,.52,.13,'H17 所在区域',size=15)
ax3.annotate('',xy=(.5,.59),xytext=(.5,.77),arrowprops={'arrowstyle':'<->','color':'#245278','lw':2})
ax3.annotate('',xy=(.5,.39),xytext=(.5,.21),arrowprops={'arrowstyle':'<->','color':'#245278','lw':2})
ax3.text(.5,.68,'实测空间相关',ha='center',fontsize=12,color='#245278')
ax3.text(.5,.28,'实测空间相关',ha='center',fontsize=12,color='#245278')
ax3.set_title('原图直接给出的两组区域联系',fontsize=14)
save(fig,'图21_含氧氢空间相关与构型.png')

def chain(ax,names,kinds):
    ax.set_axis_off();ax.set_xlim(-.55,len(names)-.45);ax.set_ylim(-.8,.8)
    for i,(name,kind) in enumerate(zip(names,kinds)):
        if i:ax.plot([i-1+.15,i-.15],[0,0],color='#3c5870',lw=2)
        ax.text(i,0,name,ha='center',va='center',fontsize=17,bbox={'facecolor':'#edf2f5','edgecolor':'none','boxstyle':'circle,pad=.35'})
        ax.text(i,-.56,kind,ha='center',fontsize=10)

fig,axes=plt.subplots(2,3,figsize=(12.5,6.4),gridspec_kw={'height_ratios':[1,2.4]},constrained_layout=True)
chain(axes[0,0],['E','T','Q'],['CH(OAc)','CH2','CH2'])
chain(axes[0,1],['K','V','O'],['CH','CH2','CH'])
chain(axes[0,2],['N','甲','P','乙','S'],['CH','CH(OH)','CH','CH(OH)','CH2'])
contour(axes[1,0],'05_COSY',1.25,2.65,5.15,5.40,'酯化氢对脂肪氢区的相关',.08)
contour(axes[1,1],'05_COSY',1.25,2.30,1.28,1.60,'1.45 氢所在的局部自旋系统',.08)
contour(axes[1,2],'05_COSY',1.50,3.05,3.90,4.10,'含氧合并区对 1.65、2.90 区域的相关',.04)
save(fig,'图13_三段COSY氢链.png')
print('Created five new explanatory figures and corrected two overlap diagrams.')
