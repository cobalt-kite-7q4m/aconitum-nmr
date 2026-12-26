from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
source=(ROOT/'prepare_homework_figures.py').read_text(encoding='utf-8').split('fig,axes=plt.subplots(4,1',1)[0]
source=source.replace("OUT=ROOT.parent/'解谱作业_正推稿'", "OUT=ROOT.parent/'解谱作业_正推稿'/'v008'")
exec(compile(source,'v008_figure_helpers','exec'))
from matplotlib.patches import Polygon
model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
letters={v:k for k,v in model['letter_to_structural_number'].items()}
positions={1:(-1.2,.7),2:(-2,.2),3:(-2,-.9),4:(-1.2,-1.4),5:(-.4,-.9),6:(.4,-1.4),7:(1.2,-.9),8:(1.2,.2),9:(.4,.7),10:(-.4,.2),11:(.4,1.8),12:(1.2,2.3),13:(.75,3.4),14:(.75,1),15:(2,.7),16:(2,1.8),17:(2.9,2.3),18:(-.45,-2.1),19:(-1.9,-2.05),20:(-.4,1.3),21:(-2.55,-.4),22:(-3.2,.5),'N':(-1.25,-.15),'OAc':(-1.2,1.9),23:(-2,2.3),24:(-2.8,1.85),'Ocarbonyl':(-2,3.3),'O11':(0,2.2),'O13':(1.5,3.9),'O15':(2.7,.2)}
back={frozenset(pair) for pair in [(4,19),(19,'N'),('N',20),(20,10),(20,7),(13,12)]}
face_wedges={frozenset((11,'O11')):'solid',frozenset((15,'O15')):'solid',frozenset((13,'O13')):'dash',frozenset((1,'OAc')):'dash',frozenset((4,18)):'solid'}

def edge(ax,a,b,color='#343434',width=1.5,chemical=False):
    p=np.array(positions[a]);q=np.array(positions[b]);vec=q-p;length=np.linalg.norm(vec);normal=np.array([-vec[1],vec[0]])/length
    key=frozenset((a,b))
    if chemical and key in face_wedges:
        if key==frozenset((4,18)):p=np.array(positions[4]);q=np.array(positions[18])
        elif isinstance(a,int):p=np.array(positions[a]);q=np.array(positions[b])
        else:p=np.array(positions[b]);q=np.array(positions[a])
        vec=q-p;length=np.linalg.norm(vec);normal=np.array([-vec[1],vec[0]])/length
        stop=p+vec*.78
        if face_wedges[key]=='solid':ax.add_patch(Polygon([p,stop+normal*.09,stop-normal*.09],closed=True,color=color))
        else:
            for t in np.linspace(.12,.78,7):
                point=p+vec*t;half=.09*t/.78
                ax.plot([point[0]-normal[0]*half,point[0]+normal[0]*half],[point[1]-normal[1]*half,point[1]+normal[1]*half],color=color,lw=1.15)
        return
    if {a,b}=={11,12}:
        t=(.75-p[0])/(q[0]-p[0]);lo=max(0,t-.09);hi=min(1,t+.09)
        for s,e in [(0,lo),(hi,1)]:
            p1=p+vec*s;p2=p+vec*e;ax.plot([p1[0],p2[0]],[p1[1],p2[1]],color=color,lw=width)
        return
    linestyle=(0,(4,3)) if key in back else '-'
    if {a,b} in [{16,17},{23,'Ocarbonyl'}]:
        for offset in [-.045,.045]:
            pp=p+normal*offset;qq=q+normal*offset;ax.plot([pp[0],qq[0]],[pp[1],qq[1]],color=color,lw=width)
    else:ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=width,ls=linestyle)

def skeleton(ax,mode='letters',highlight=(),chemical=False,title='',focus=()):
    active=positions if chemical else {k:v for k,v in positions.items() if isinstance(k,int) and k<=22 or k=='N'}
    bright={frozenset(pair) for pair in highlight}
    for a,b in model['edges']:
        if a not in active or b not in active:continue
        selected=frozenset((a,b)) in bright
        color='#bf3e2f' if selected else ('#343434' if not bright else '#b5bcc3')
        edge(ax,a,b,color,2.7 if selected else 1.4,chemical)
    for name,(x,y) in active.items():
        if chemical:
            if isinstance(name,int):
                offset={1:(-.23,.02),4:(-.20,-.20),5:(-.10,-.22),8:(.16,-.16),9:(-.10,.20),10:(.13,-.22),11:(-.27,.10),12:(.10,.10),13:(-.28,.13),14:(.10,.13),15:(.10,.05),16:(-.22,.07),18:(.06,-.13),19:(-.18,-.10),20:(-.23,.10),21:(-.18,-.15),22:(-.18,.10),23:(-.24,.10),24:(-.22,-.15)}.get(name,(.1,.05))
                ax.text(x+offset[0],y+offset[1],str(name),fontsize=10,color='#333333')
            else:
                word='N' if name=='N' else ('O' if name in ['OAc','Ocarbonyl'] else ('HO' if name=='O11' else 'OH'))
                ax.text(x,y,word,ha='center',va='center',fontsize=19,bbox={'facecolor':'white','edgecolor':'none','pad':1})
        else:
            text='氮' if name=='N' else (letters[name] if mode=='letters' else str(name))
            color='#245278' if name in focus else '#343434'
            ax.text(x,y,text,ha='center',va='center',fontsize=11 if mode=='letters' else 10,color=color,bbox={'facecolor':'white','edgecolor':'none','boxstyle':'circle,pad=.23'})
    ax.set_xlim(-3.65,3.3);ax.set_ylim(-2.55,4.45 if chemical else 3.95);ax.set_aspect('equal');ax.set_axis_off();ax.set_title(title,fontsize=13)

def chain(ax,names,kinds):
    ax.set_axis_off();ax.set_xlim(-.55,len(names)-.45);ax.set_ylim(-.8,.8)
    for i,(name,kind) in enumerate(zip(names,kinds)):
        if i:ax.plot([i-1+.15,i-.15],[0,0],color='#3c5870',lw=2)
        ax.text(i,0,name,ha='center',va='center',fontsize=17,bbox={'facecolor':'#edf2f5','edgecolor':'none','boxstyle':'circle,pad=.35'})
        ax.text(i,-.56,kind,ha='center',fontsize=10)

fig,axes=plt.subplots(1,2,figsize=(11.8,4.3),constrained_layout=True)
types=['CH3','CH2','CH','无氢碳'];counts=[3,7,9,5];hh=[9,14,9,0]
axes[0].bar(types,counts,color=['#7caec4','#427b9d','#21536f','#a9b4bd']);axes[0].set_ylim(0,10.5);axes[0].set_ylabel('碳的个数');axes[0].set_title('二十四个主碳的类型')
for i,n in enumerate(counts):axes[0].text(i,n+.25,str(n),ha='center',fontsize=14)
axes[1].bar(['CH3 上','CH2 上','CH 上','三个 OH'],[9,14,9,3],color=['#7caec4','#427b9d','#21536f','#cb8d46']);axes[1].set_ylim(0,16);axes[1].set_ylabel('氢的个数');axes[1].set_title('32 个碳上氢 + 3 个 OH 氢 = 35H')
for i,n in enumerate([9,14,9,3]):axes[1].text(i,n+.3,str(n),ha='center',fontsize=14)
save(fig,'图11_碳氢类型与氢数.png')

fig,axes=plt.subplots(1,3,figsize=(12.5,4.4),constrained_layout=True)
contour(axes[0],'07_HMBC',2.30,2.66,54,70,'乙基 CH2 氢的长程相关',.10)
contour(axes[1],'07_HMBC',3.30,3.45,50,61,'3.37 氢对含氮 CH2 的相关',.10)
ax=axes[2];ax.set_axis_off();ax.set_xlim(-1,1);ax.set_ylim(-1.1,1.1)
for xy,label in [((0,.8),'L：N-乙基 CH2'),((-.75,-.55),'I：57.33 / CH2'),((.75,-.55),'H：66.47 / CH')]:
    ax.plot([0,xy[0]],[0,xy[1]],color='#245278',lw=2);ax.text(*xy,label,ha='center',va='center',fontsize=10,bbox={'facecolor':'white','edgecolor':'none','pad':3})
ax.text(0,0,'氮',ha='center',va='center',fontsize=21,bbox={'facecolor':'white','edgecolor':'none','pad':4});ax.set_title('氮的三个碳连接')
save(fig,'图12_含氮片段与元素分配.png')

fig,axes=plt.subplots(2,3,figsize=(12.5,6.4),gridspec_kw={'height_ratios':[1,2.4]},constrained_layout=True)
chain(axes[0,0],['E','T','Q'],['CH(OAc)','CH2','CH2'])
chain(axes[0,1],['K','V','O'],['CH','CH2','CH'])
chain(axes[0,2],['N','G','P','F','S'],['CH','CH(OH)','CH','CH(OH)','CH2'])
contour(axes[1,0],'05_COSY',1.25,2.65,5.15,5.40,'酯化氢对脂肪氢区的相关',.08)
contour(axes[1,1],'05_COSY',1.25,2.30,1.28,1.60,'1.45 氢所在的局部自旋系统',.08)
contour(axes[1,2],'05_COSY',1.50,3.05,3.90,4.10,'含氧氢对 1.65、2.90 区域的相关',.04)
save(fig,'图13_三段COSY氢链.png')

fig,axes=plt.subplots(1,3,figsize=(12.5,4.4),constrained_layout=True)
contour(axes[0],'05_COSY',3.91,4.09,1.54,1.76,'靠近 1.65 氢的一端',.10)
contour(axes[1],'05_COSY',3.91,4.09,1.80,1.98,'靠近 1.90 氢区的一端',.06)
contour(axes[2],'05_COSY',3.91,4.09,2.80,3.00,'2.90 氢所处的中间位置',.10)
save(fig,'图14_含氧氢链两端的相关.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,5.2),constrained_layout=True)
contour(axes[0],'07_HMBC',.66,.78,28,61,'0.72 甲基的 HMBC 邻域',.05)
ax=axes[1];ax.set_axis_off();ax.set_xlim(-1.35,1.35);ax.set_ylim(-1.35,1.35)
for xy,text in [((0,1),'U / CH3'),((-1,0),'Q / CH2'),((1,0),'K / CH'),((0,-1),'I / N-CH2')]:
    ax.plot([0,xy[0]],[0,xy[1]],color='#245278',lw=2);ax.text(*xy,text,ha='center',va='center',fontsize=13,bbox={'facecolor':'white','edgecolor':'none','pad':4})
ax.text(0,0,'R\n34.09 / C',ha='center',va='center',fontsize=15,bbox={'facecolor':'#edf2f5','edgecolor':'none','boxstyle':'circle,pad=.4'});ax.set_title('季碳 R 的四个邻接碳')
save(fig,'图15_骨架甲基与季碳连接.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,5.2),constrained_layout=True)
contour(axes[0],'07_HMBC',3.30,3.45,20,62,'3.37 氢对骨架碳区的相关',.07)
skeleton(axes[1],highlight=[(5,6),(6,7),(7,20),(20,10),(10,5),(4,19),(19,'N'),('N',20)],title='K–V–O–H–M 闭环与氮桥')
save(fig,'图16_氮桥与五元碳环.png')

fig,axes=plt.subplots(1,2,figsize=(12.2,5.2),constrained_layout=True)
skeleton(axes[0],highlight=[(10,1),(10,5),(10,9),(10,20)],title='桥头 M：E、K、N、H')
skeleton(axes[1],highlight=[(8,7),(8,9),(8,14),(8,15)],title='桥头 J：O、N、S、D')
save(fig,'图17_桥头碳与骨架闭环.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,5.2),constrained_layout=True)
contour(axes[0],'07_HMBC',5.07,5.36,40,80,'烯氢对约 44 与 77 ppm 碳区的相关',.10)
skeleton(axes[1],highlight=[(8,15),(15,16),(16,17),(16,12),(12,13),(13,14),(14,8)],title='双键连接到 D 与 P，形成另一闭环')
save(fig,'图18_双键连接与价态限制.png')

fig,axes=plt.subplots(1,2,figsize=(12.2,5.2),constrained_layout=True)
skeleton(axes[0],title='按谱峰字母记录的完整连接')
skeleton(axes[1],mode='numbers',title='连接确定后加入骨架编号')
save(fig,'图19_字母标签与结构编号.png')

fig,axes=plt.subplots(1,2,figsize=(11.8,4.6),constrained_layout=True)
contour(axes[0],'06_NOESY',5.21,5.35,1.25,1.80,'H1 对 H5、H9 区域的 NOESY',.08,both=True)
contour(axes[1],'06_NOESY',4.12,4.25,.93,2.13,'H15 对 H7 及 H14 的 NOESY',.065,both=True)
save(fig,'图20_H1与H15的NOESY.png')

fig=plt.figure(figsize=(12.5,6.2),constrained_layout=True);grid=fig.add_gridspec(2,2,width_ratios=[1,1.25])
ax1=fig.add_subplot(grid[0,0]);ax2=fig.add_subplot(grid[1,0]);ax3=fig.add_subplot(grid[:,1])
contour(ax1,'06_NOESY',3.91,4.09,3.29,3.46,'H20 对约 4.00 ppm 含氧氢区',.08,both=True)
contour(ax2,'06_NOESY',3.91,4.09,5.06,5.19,'烯氢对约 4.00 ppm 含氧氢区',.08,both=True)
skeleton(ax3,mode='numbers',focus=[11,13,17,20],title='在完整骨架中联合归属两组含氧氢')
ax3.text(-3.4,3.6,'H11：α\nOH11：β',fontsize=11,color='#245278');ax3.text(1.85,3.6,'H13：β\nOH13：α',fontsize=11,color='#af6220')
save(fig,'图21_含氧氢空间相关与构型.png')

fig,ax=plt.subplots(figsize=(9,8.2),constrained_layout=True)
skeleton(ax,mode='numbers',chemical=True,title='完整结构与相对构型')
ax.text(-3.4,-2.45,'1α–OAc；11β–OH；13α–OH；15β–OH',fontsize=13,color='#245278')
save(fig,'图22_完整结构与相对构型.png')
print('Generated continuation figures 11–22 from task spectra and the validated connection model.')
