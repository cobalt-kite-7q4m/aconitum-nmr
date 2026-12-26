from pathlib import Path
import sys, re, json, shutil, math

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / '谱图文本提取' / '分析工具包'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = ROOT / '内部复习本' / 'v001'
FIG = OUT / '配图'
SVG = OUT / '矢量教学图'
FIG.mkdir(exist_ok=True)
SVG.mkdir(exist_ok=True)
SOURCE = ROOT / '解谱作业_正推稿' / 'v030'
DATA = ROOT / '谱图文本提取' / 'MestReNova文本导出'
MD = OUT / '解谱内部复习本_从碳氢谱到六环结构_v001.md'
plt.rcParams.update({'font.family': ['Times New Roman','SimSun'], 'font.size': 14,
                     'axes.unicode_minus': False, 'svg.fonttype': 'path'})
NAVY, BLUE, GOLD, RED, GREEN = '#29475b','#377e9c','#ad8124','#b84d60','#45876c'
LIGHT = '#eef4f7'

def save(fig, name):
    target = FIG / (name + '.png')
    assert not target.exists(), target
    fig.savefig(target, dpi=210, bbox_inches='tight', facecolor='white')
    fig.savefig(SVG / (name+'.svg'), bbox_inches='tight', facecolor='white')
    plt.close(fig)

def clean(ax):
    ax.set(xlim=(0,1), ylim=(0,1));ax.axis('off')

def box(ax, x, y, w, h, title, text, color=BLUE):
    p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008,rounding_size=.016',
                    fc=LIGHT,ec=color,lw=1.15)
    ax.add_patch(p)
    ax.text(x+w/2,y+h*.73,title,ha='center',va='center',fontsize=15,color=color)
    ax.text(x+w/2,y+h*.32,text,ha='center',va='center',fontsize=13.5,color=NAVY,linespacing=1.65)

def arrow(ax,p,q,color=BLUE):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=15,lw=1.1,color=color))

fig,ax=plt.subplots(figsize=(10.8,5.6));clean(ax)
positions=[(.025,.57),(.285,.57),(.545,.57),(.805,.57),(.805,.15),(.545,.15),(.285,.15),(.025,.15)]
cards=[('1  题目条件','记下分子式\n辨认已标注杂质'),('2  碳氢清单','碳谱、DEPT、HSQC\n确定类型和直接氢'),
       ('3  整数氢数','先归一化面积\n再用碳类型核对'),('4  局部片段','乙酸酯、N-乙基\n以及末端亚甲基'),
       ('5  元素守恒','得到六个独立环\n以及三个游离OH'),('6  连接片段','COSY走链\nHMBC与价态接桥'),
       ('7  全图验算','碳、氢、氧与氮闭合\n检查价态及环数'),('8  相对排列','环约束、NOE与J\n放回具体骨架')]
for (x,y),(t,b) in zip(positions,cards):box(ax,x,y,.17,.29,t,b)
for a,b in zip(positions,positions[1:]):
    if a[1]==b[1]:
        direction=1 if b[0]>a[0] else -1
        arrow(ax,(a[0]+(.177 if direction==1 else -.007),a[1]+.145),(b[0]+(-.007 if direction==1 else .177),b[1]+.145))
    else:arrow(ax,(a[0]+.085,a[1]-.015),(b[0]+.085,b[1]+.305))
save(fig,'教学01_推理路线')

fig=plt.figure(figsize=(10.8,5.3));gs=fig.add_gridspec(2,3,hspace=.65,wspace=.35)
x=np.linspace(-12,12,6000)
def lorentz(centers,weights):
    return sum(w*.23/np.pi/((x-c)**2+.23**2) for c,w in zip(centers,weights))
for i,(centers,weights,label) in enumerate([([0],[1],'单峰：1H，总面积1'),([-3,3],[.5,.5],'二重峰：1H，总面积1'),([-4.5,-1.5,1.5,4.5],[.25]*4,'双二重峰：1H，总面积1')]):
    ax=fig.add_subplot(gs[0,i]);y=lorentz(centers,weights);ax.plot(x,y,color=BLUE,lw=1.25);ax.fill_between(x,0,y,alpha=.13,color=BLUE)
    ax.set(xlim=(12,-12),ylim=(0,1.5),yticks=[],xlabel='相对频率 / Hz',title=label);ax.spines[['top','right','left']].set_visible(False)
ax=fig.add_subplot(gs[1,:]);y=lorentz([0],[3]);ax.plot(x,y,color=GOLD);ax.fill_between(x,0,y,alpha=.2,color=GOLD)
ax.set(xlim=(12,-12),ylim=(0,4.5),yticks=[],xlabel='相对频率 / Hz',title='单峰：3H，总面积3');ax.spines[['top','right','left']].set_visible(False)
save(fig,'教学02_面积与裂分示意')

fig,ax=plt.subplots(figsize=(10.8,4.2));ax.axhline(0,color='#9aabb4',lw=.8)
types=[(140,1,'CH3\n正相位',GREEN),(100,-1,'CH2\n负相位',RED),(60,1,'CH\n正相位',BLUE),(20,0,'无氢碳\n通常不出现',NAVY)]
for xx,yy,lab,col in types:
    if yy:ax.plot([xx,xx],[0,yy],color=col,lw=2.5)
    else:ax.plot([xx],[0],marker='o',mfc='white',mec=col,ms=7)
    ax.text(xx,1.25 if yy>=0 else -1.18,lab,ha='center',va='bottom' if yy>=0 else 'top',fontsize=15,color=col,linespacing=1.5)
ax.set(xlim=(165,0),ylim=(-1.9,2),yticks=[],xlabel='示意横轴；各类型位置仅为展示',xticks=[])
ax.spines[['top','right','left','bottom']].set_visible(False)
save(fig,'教学03_DEPT分类')

h=np.loadtxt(DATA/'04_HSQC_axis_F2.txt');c=np.loadtxt(DATA/'04_HSQC_axis_F1.txt');z=np.loadtxt(DATA/'04_HSQC_real_matrix.tsv')
fig,axs=plt.subplots(2,1,figsize=(10.8,6.1),gridspec_kw={'height_ratios':[1,1]},layout='constrained')
for ax,cl,ch in [(axs[0],107,116),(axs[1],70,80)]:
    cm=(h>5.06)&(h<5.38);rm=(c>cl)&(c<ch);zz=z[np.ix_(rm,cm)]
    levels=np.geomspace(np.max(zz)*.12,np.max(zz)*.9,6)
    ax.contour(h[cm],c[rm],zz,levels=levels,colors=BLUE,linewidths=.95)
    ax.set(xlim=(5.39,5.05),ylim=(ch,cl),ylabel='δC / ppm',xlabel='δH / ppm')
for hh,label in [(5.31,'5.31：C上的一个氢'),(5.13,'5.13：C上的另一个氢')]:
    axs[0].axvline(hh,ls=':',color=GOLD,lw=1)
    axs[0].text(hh,108.0,label,ha='center',va='center',fontsize=12.5,color=GOLD)
axs[0].set_title('同一碳行：末端CH2的两个直接氢',fontsize=16)
axs[1].axvline(5.28,ls=':',color=RED,lw=1);axs[1].text(5.28,71.6,'约5.28：E上的氢',ha='center',fontsize=14,color=RED)
axs[1].set_title('另一碳行：E上酯化CH的直接氢',fontsize=16)
save(fig,'教学04_HSQC坐标追踪')

hx=np.loadtxt(DATA/'01_1H_axis_F1.txt');hy=np.loadtxt(DATA/'01_1H_real.txt')
fig,axs=plt.subplots(2,2,figsize=(10.8,6.7),layout='constrained')
for ax,(lo,hi,title,val) in zip(axs.flat,[(5.075,5.175,'参照烯氢','1.000 → 1H'),(.665,.790,'骨架甲基','2.996 → 3H'),(3.325,3.445,'含氮CH','0.951 → 1H'),(3.935,4.070,'含氧合并区','1.855 → 约2H')]):
    m=(hx>=lo)&(hx<=hi);xx=hx[m];yy=hy[m]/1e6;ax.plot(xx,yy,color=BLUE,lw=1.1);ax.fill_between(xx,0,yy,color=BLUE,alpha=.15)
    ax.axhline(0,lw=.6,color='#a0a9af');ax.set(xlim=(hi,lo),xlabel='δH / ppm',ylabel='强度（各图独立缩放）',title=title)
    ax.text(.95,.9,val,transform=ax.transAxes,ha='right',va='top',color=RED,fontsize=15)
    ax.set_ylim(bottom=min(float(np.min(yy)),0),top=float(np.max(yy))*1.3)
save(fig,'教学05_真实积分区间')

fig,ax=plt.subplots(figsize=(10.8,5.7));clean(ax)
box(ax,.03,.65,.36,.24,'碳类型给出碳上H数','3×3 + 7×2 + 9 = 32',BLUE)
box(ax,.61,.65,.36,.24,'分子式给出总H数','H35，因此还余3个杂原子氢',GOLD)
arrow(ax,(.4,.77),(.6,.77))
box(ax,.03,.29,.36,.24,'氮的连接已经补足','氮接L、I、H三个碳，无N-H',GREEN)
box(ax,.61,.29,.36,.24,'氧的数目正好闭合','5O − 酯的2O = 3O\n三个氧分别带一个H',GREEN)
arrow(ax,(.79,.64),(.79,.55));arrow(ax,(.4,.41),(.6,.41))
ax.text(.5,.12,'因此：一个乙酸酯 + 三个游离OH；碳上32H + OH上3H = H35',ha='center',fontsize=15,color=NAVY)
save(fig,'教学06_元素与羟基守恒')

fig,ax=plt.subplots(figsize=(10.8,4.5));clean(ax)
box(ax,.025,.44,.25,.40,'起点：先读HSQC','5.27 ppm的氢\n直接连接E',BLUE)
box(ax,.375,.44,.25,.40,'中间：转到COSY','E上氢联系\n2.43、2.03 ppm氢',GOLD)
box(ax,.725,.44,.25,.40,'终点：再读HSQC','这两组氢\n直接连接T',GREEN)
arrow(ax,(.29,.64),(.36,.64));arrow(ax,(.64,.64),(.71,.64))
ax.text(.5,.23,'得到E—T；沿T的氢继续往返，得到E—T—Q。',ha='center',fontsize=17,color=NAVY)
ax.text(.5,.09,'在重叠区始终保留碳标签，才能知道自己正在追踪哪一组氢。',ha='center',fontsize=14,color=NAVY)
save(fig,'教学07_COSY往返流程')

fig,axs=plt.subplots(4,1,figsize=(10.8,6.5),layout='constrained')
routes=[(['H','U','R'],'二键：U甲基氢到R'),(['H','U','R','Q'],'三键：U甲基氢经R到Q'),(['H13','C13','C12','C11'],'三键：H13经C12到C11'),(['H13','C13','C12','C16'],'三键：H13经C12到C16')]
for ax,(names,title) in zip(axs,routes):
    clean(ax);xs=np.linspace(.09,.63,len(names))
    for i,(xx,n) in enumerate(zip(xs,names)):
        ax.text(xx,.53,n,ha='center',va='center',fontsize=19,color=GOLD if i==0 else BLUE)
        if i<len(names)-1:
            ax.plot([xx+.035,xs[i+1]-.035],[.53,.53],color=BLUE,lw=1.5)
            ax.text((xx+xs[i+1])/2,.79,str(i+1),ha='center',fontsize=13,color=RED)
    ax.text(.74,.53,title,ha='left',va='center',fontsize=13.5,color=NAVY)
save(fig,'教学08_HMBC数键')

fig,axs=plt.subplots(2,2,figsize=(10.8,6.0),layout='constrained')
items=[('CH2','带两个H，只剩两个非氢单键。', [('H',.5,.85),('H',.5,.15),('C',.15,.5),('C',.85,.5)]),
       ('CH','带一个H，可接三个碳单键。',[('H',.5,.85),('C',.17,.5),('C',.83,.5),('C',.5,.15)]),
       ('CH(OH)','已经接H与O，最多接两个碳。',[('H',.5,.85),('OH',.5,.15),('C',.17,.5),('C',.83,.5)]),
       ('CH(N)','已经接H与N，最多接两个碳。',[('H',.5,.85),('N',.5,.15),('C',.17,.5),('C',.83,.5)])]
for ax,(title,note,points) in zip(axs.flat,items):
    clean(ax);ax.text(.5,.51,'C',ha='center',va='center',fontsize=22,color=NAVY)
    for lab,xx,yy in points:
        ax.plot([.5+(xx-.5)*.13,xx-(xx-.5)*.19],[.51+(yy-.51)*.13,yy-(yy-.51)*.22],color=BLUE,lw=1.5)
        ax.text(xx,yy,lab,ha='center',va='center',fontsize=18,color=GOLD if lab=='H' else RED if lab in ['N','OH'] else BLUE)
    ax.set_title(title,fontsize=18,pad=10);ax.text(.5,-.08,note,ha='center',fontsize=13,color=NAVY)
save(fig,'教学09_碳的剩余键位')

fig,ax=plt.subplots(figsize=(10.8,4.7));clean(ax)
start=np.array([.10,.52]);end=np.array([.67,.52]);cols=[BLUE,GREEN,GOLD]
paths=[[start,np.array([.3,.86]),np.array([.50,.86]),end],[start,np.array([.30,.52]),np.array([.50,.52]),end],[start,np.array([.385,.18]),end]]
for i,(points,col) in enumerate(zip(paths,cols)):
    a=np.array(points);ax.plot(a[:,0],a[:,1],color=col,lw=2)
    for p in a[1:-1]:ax.plot(p[0],p[1],'o',color=col,ms=8)
    ax.text(.39,[.94,.60,.08][i],['桥A：内部2个原子','桥B：内部2个原子','桥C：内部1个原子'][i],ha='center',fontsize=14,color=col)
for p,label in [(start,'桥头1'),(end,'桥头2')]:
    ax.plot(p[0],p[1],'o',color=NAVY,ms=11);ax.text(p[0]-.025,p[1]-.13,label,fontsize=14,ha='center',color=NAVY)
ax.text(.79,.75,'A + B：六元环',fontsize=15,color=NAVY);ax.text(.79,.57,'A + C：五元环',fontsize=15,color=NAVY);ax.text(.79,.39,'B + C：五元环',fontsize=15,color=NAVY)
ax.text(.79,.16,'共三个可画出的圈\n两个独立环',fontsize=14,color=RED,linespacing=1.7)
save(fig,'教学10_独立环与闭合路线')

fig,axs=plt.subplots(2,1,figsize=(10.8,4.7),layout='constrained')
for ax,title,formula,note in [(axs[0],'模拟甲：乙酸乙酯','CH3—C(=O)—O—CH2—CH3','连氧碳是CH2：δC 60.4；δH 4.12（q，2H）'),(axs[1],'模拟乙：丙酸甲酯','CH3—CH2—C(=O)—O—CH3','连氧碳是CH3：δC 51.5；δH 3.65（s，3H）')]:
    clean(ax);ax.text(.02,.80,title,fontsize=17,color=BLUE);ax.text(.5,.51,formula,fontsize=23,ha='center',color=NAVY);ax.text(.5,.14,note,fontsize=14,ha='center',color=GREEN)
save(fig,'教学11_两个模拟酯的比较')

# Collect only images referenced by this book, using explicit v030 filenames.
text = MD.read_text(encoding='utf-8')
original_images = []
for number in sorted(set(re.findall(r'配图/原稿图(\d+)\.png',text))):
    options = list((SOURCE/'配图').glob(f'图{number}_*.png'))
    assert len(options)==1,(number,options)
    dest=FIG/f'原稿图{number}.png'
    assert not dest.exists()
    shutil.copy2(options[0],dest)
    original_images.append({'bookFile':dest.name,'source':str(options[0])})

original_md=(SOURCE/'解谱作业_C13与立体图修订稿_v030.md').read_text(encoding='utf-8')
def md_table_with_first_header(header):
    groups=re.findall(r'(?:^\|[^\n]*\n)+',original_md,re.M)
    return next(g.strip() for g in groups if g.startswith('| '+header+' |'))
raw=md_table_with_first_header('标签')
final=md_table_with_first_header('编号与碳标签')
assert '{{RAW_CARBON_TABLE}}' in text and '{{FINAL_ASSIGNMENT_TABLE}}' in text
text=text.replace('{{RAW_CARBON_TABLE}}',raw).replace('{{FINAL_ASSIGNMENT_TABLE}}',final)
index=0
def caption(match):
    global index
    index+=1
    return '图'+str(index)+'　'+match.group(1)
text=re.sub(r'^图注：(.+)$',caption,text,flags=re.M)
MD.write_text(text,encoding='utf-8')
assert index==len(re.findall(r'^!\[',text,re.M))
for relative in re.findall(r'^!\[[^]]*\]\(([^)]+)\)',text,re.M):
    assert (OUT/relative).exists(),relative
record={'newTeachingFigures':11,'reusedFigures':len(original_images),'totalFigures':index,
        'textCharacters':len(text),'ChineseCharacters':len(re.findall(r'[\u4e00-\u9fff]',text)),
        'sourceFigures':original_images,'rawCarbonTableExact':raw in text,'finalAssignmentTableExact':final in text}
(OUT/'_制作核验').mkdir(exist_ok=True)
(OUT/'_制作核验'/'配图与数据核对.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in record.items() if k!='sourceFigures'},ensure_ascii=True))
