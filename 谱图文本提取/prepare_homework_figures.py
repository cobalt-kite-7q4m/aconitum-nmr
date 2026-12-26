from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from scipy.signal import find_peaks
OUT=ROOT.parent/'解谱作业_正推稿'
FIG=OUT/'配图';FIG.mkdir(parents=True,exist_ok=True)
DATA=ROOT/'MestReNova文本导出'
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':font.get_name(),'axes.unicode_minus':False,'font.size':12})
one={s:(np.loadtxt(DATA/f'{s}_axis_F1.txt'),np.loadtxt(DATA/f'{s}_real.txt')) for s in ['01_1H','02_13C','03_DEPT135']}
two={s:(np.loadtxt(DATA/f'{s}_axis_F1.txt'),np.loadtxt(DATA/f'{s}_axis_F2.txt'),np.loadtxt(DATA/f'{s}_real_matrix.tsv')) for s in ['04_HSQC','05_COSY','06_NOESY','07_HMBC']}

def line(ax,stem,lo,hi,title,scale=1):
    x,y=one[stem];m=(x>=lo)&(x<=hi)
    ax.plot(x[m],y[m]/scale,lw=1,color='#193d5c')
    ax.set_xlim(hi,lo);ax.set_xlabel('δ / ppm');ax.set_ylabel('相对强度');ax.set_title(title)
    ax.axhline(0,color='.65',lw=.5)

def contour(ax,stem,lo,hi,cl,ch,title,fraction=.08,both=False,levels=7):
    a,b,z=two[stem];rm=(a>=cl)&(a<=ch);cm=(b>=lo)&(b<=hi)
    zz=z[np.ix_(rm,cm)]
    sigma=np.median(abs(z-np.median(z)))/.67449
    top=float(np.max(abs(zz)) if both else np.max(zz))
    start=max(3*sigma,top*fraction)
    lev=np.geomspace(start,top*.88,levels)
    if top>start:
        ax.contour(b[cm],a[rm],zz,levels=lev,colors='#b33030',linewidths=.7)
        if both:ax.contour(b[cm],a[rm],zz,levels=-lev[::-1],colors='#235caf',linewidths=.7)
    ax.set_xlim(hi,lo);ax.set_ylim(ch,cl)
    ax.set_xlabel('δH / ppm');ax.set_ylabel(('δC' if stem in ['04_HSQC','07_HMBC'] else 'δH')+' / ppm')
    ax.set_title(title)

def save(fig,name):
    fig.savefig(FIG/name,dpi=190,bbox_inches='tight',facecolor='white');plt.close(fig)

fig,axes=plt.subplots(4,1,figsize=(11.4,8.8),constrained_layout=True)
line(axes[0],'01_1H',-.15,7.55,'题目中的 1H 谱',1e6)
for pos,label in [(7.26,'CHCl3'),(2.135,'丙酮与乙酸'),(1.76,'水'),(1.25,'油')]:
    axes[0].axvline(pos,ls=':',color='#666',lw=.7)
    axes[0].text(pos,.90,label,transform=axes[0].get_xaxis_transform(),rotation=90,ha='right',va='top',fontsize=8)
line(axes[1],'02_13C',10,180,'13C 谱主信号与溶剂区',1e4)
axes[1].set_ylim(-.5,3.5);axes[1].text(77.2,3.15,'溶剂强峰超出纵轴范围',ha='center',fontsize=9)
line(axes[2],'03_DEPT135',10,180,'DEPT-135 的正负相位',1e3)
axes[2].set_ylim(-3.8,4.5)
line(axes[3],'02_13C',180,218.4,'补查图面以外的 180–218 ppm 数值谱',1e4)
axes[3].set_ylim(-.3,3.5)
save(fig,'图02_一维谱总览.png')

fig,axes=plt.subplots(1,3,figsize=(11.3,3.5),constrained_layout=True)
line(axes[0],'02_13C',50.65,51.15,'50–51 ppm 的两个近邻碳')
line(axes[1],'03_DEPT135',50.60,51.04,'同一区域有一正峰和一负峰')
axes[1].set_ylim(-1100,1350)
axes[1].annotate('正相位',xy=(50.847,932),xytext=(50.97,1100),arrowprops={'arrowstyle':'-'},fontsize=9)
axes[1].annotate('负相位',xy=(50.768,-689),xytext=(50.70,-920),arrowprops={'arrowstyle':'-'},fontsize=9)
contour(axes[2],'04_HSQC',1.20,2.72,48,54,'HSQC 尚不能分开两个碳',.12)
save(fig,'图03_近邻碳与HSQC分辨率.png')

fig,axes=plt.subplots(1,2,figsize=(11.3,3.8),constrained_layout=True)
line(axes[0],'01_1H',.665,.79,'0.72 ppm 的单峰：相对面积约 3.00',1e6)
line(axes[1],'01_1H',3.325,3.445,'3.37 ppm 的表观单峰：相对面积约 0.95',1e6)
for ax,stem,lo,hi in [(axes[0],'01_1H',.665,.79),(axes[1],'01_1H',3.325,3.445)]:
    x,y=one[stem];m=(x>=lo)&(x<=hi);ax.fill_between(x[m],0,y[m]/1e6,color='#77add0',alpha=.25)
save(fig,'图04_谱线数与氢数.png')

fig,axes=plt.subplots(1,2,figsize=(11.3,4.5),constrained_layout=True)
contour(axes[0],'04_HSQC',.65,5.5,10,118,'HSQC 给出直接碳氢对应',.026)
contour(axes[1],'04_HSQC',3.87,4.27,64,79,'4.00 ppm 的两个碳相关尚未分开',.08)
save(fig,'图05_HSQC总览与重叠区.png')

fig,axes=plt.subplots(1,2,figsize=(11.3,4.2),constrained_layout=True)
contour(axes[0],'07_HMBC',4.80,5.65,107,118,'HMBC 中需核查的一键耦合残留',.09,both=True)
for h in [5.308,5.131]:axes[0].axvline(h,color='.5',ls=':',lw=.8)
contour(axes[1],'06_NOESY',.80,1.60,1.60,2.80,'NOESY 中的不同相位需要分别核查',.08,both=True)
axes[1].legend(handles=[Line2D([0],[0],color='#b33030',label='正相位'),Line2D([0],[0],color='#235caf',label='负相位')],loc='upper right',fontsize=8)
save(fig,'图06_二维谱中的相位与残留.png')

fig,axes=plt.subplots(2,2,figsize=(11.3,7.4),constrained_layout=True)
line(axes[0,0],'01_1H',5.06,5.35,'5.31、5.27 和 5.13 附近的氢信号',1e6)
contour(axes[0,1],'04_HSQC',5.07,5.36,106,117,'5.31 和 5.13 的氢连接同一个碳',.10)
line(axes[1,0],'03_DEPT135',111.35,112.25,'约 112 ppm 的碳在 DEPT 中为负相位')
contour(axes[1,1],'07_HMBC',5.07,5.37,148,159,'两个烯氢与约 154 ppm 碳的长程相关',.13)
save(fig,'图07_末端亚甲基的证据.png')

fig,axes=plt.subplots(1,3,figsize=(11.3,3.8),constrained_layout=True)
line(axes[0],'01_1H',1.99,2.17,'2.05 主峰与 2.10 乙酸信号',1e6)
for h,label in [(2.052,'主峰'),(2.099,'乙酸')]:
    x,y=one['01_1H'];v=float(np.interp(h,x[::-1],y[::-1]))/1e6
    axes[0].annotate(label,xy=(h,v),xytext=(h,v+.6),ha='center',fontsize=8,arrowprops={'arrowstyle':'-'})
axes[0].set_ylim(top=8.0)
contour(axes[1],'07_HMBC',1.96,2.17,166,177,'约 2.06 的氢与羰基相关',.08)
contour(axes[2],'07_HMBC',5.18,5.38,166,177,'约 5.28 的氢与同一羰基相关',.10)
save(fig,'图08_乙酸酯的长程相关.png')

fig,axes=plt.subplots(2,2,figsize=(11.3,6.8),constrained_layout=True)
line(axes[0,0],'01_1H',.985,1.105,'1.05 ppm 的三重峰外观与重叠',1e6)
contour(axes[0,1],'04_HSQC',.97,1.12,10,36,'同一氢区分别关联约 14 和 32 ppm 的碳',.10)
contour(axes[1,0],'05_COSY',.97,1.12,2.25,2.68,'甲基区与 2.4–2.6 ppm 区的 COSY 相关',.10)
contour(axes[1,1],'04_HSQC',2.25,2.68,48,60,'区分约 51 和 57 ppm 的碳氢对应',.10)
save(fig,'图09_乙基片段的证据.png')

fig,axes=plt.subplots(1,3,figsize=(11.3,3.3),constrained_layout=True)
for ax in axes:ax.set_axis_off();ax.set_xlim(0,1);ax.set_ylim(0,1)
axes[0].text(.5,.75,'末端亚甲基',ha='center',fontsize=13)
axes[0].text(.5,.48,'>C=CH2',ha='center',fontsize=23)
axes[0].text(.5,.20,'取代端不带氢；末端碳带两个氢。',ha='center',fontsize=11)
axes[1].text(.5,.75,'乙酸酯',ha='center',fontsize=13)
axes[1].text(.5,.48,'CH—O—C(=O)—CH3',ha='center',fontsize=15)
axes[1].text(.5,.20,'含氧 CH 与乙酰甲基关联同一羰基。',ha='center',fontsize=11)
axes[2].text(.5,.75,'N-乙基的工作归属',ha='center',fontsize=13)
axes[2].text(.5,.48,'N—CH2—CH3',ha='center',fontsize=20)
axes[2].text(.5,.20,'乙基自旋系统与含氮 CH2 环境相符。',ha='center',fontsize=11)
save(fig,'图10_第二部分得到的局部结构.png')

checks={}
for stem,targets in {'05_COSY':[(4.18,4.01),(4.01,4.18),(2.53,1.05),(1.05,2.53),(2.41,1.05),(1.05,2.41),(1.90,1.03)],'07_HMBC':[(57.33,2.53),(66.47,2.55),(57.33,2.41)]}.items():
    a,b,z=two[stem];sig=float(np.median(abs(z-np.median(z)))/.67449);items=[]
    for va,vb in targets:
        ri=int(np.argmin(abs(a-va)));ci=int(np.argmin(abs(b-vb)))
        patch=z[max(0,ri-2):ri+3,max(0,ci-3):ci+4]
        val=float(patch.ravel()[np.argmax(abs(patch))])
        items.append({'F1':va,'F2':vb,'nearby_extreme':val,'descriptive_abs_over_global_noise':abs(val)/sig})
    checks[stem]=items
axis={s:{'min':float(x.min()),'max':float(x.max()),'points':len(x)} for s,(x,y) in one.items()}
(OUT/'配图核验记录.json').write_text(json.dumps({'axes':axis,'cross_checks':checks,'note':'Local maxima over a small patch are descriptive checks, not unique assignments or statistical confidence.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'figures':len(list(FIG.glob('图*.png'))),'axes':axis,'selected_points':checks},ensure_ascii=False,indent=2))
