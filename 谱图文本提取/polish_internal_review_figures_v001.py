from pathlib import Path
import sys,shutil
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'谱图文本提取'/'分析工具包'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
OUT=ROOT/'内部复习本'/'v001';FIG=OUT/'配图';SVG=OUT/'矢量教学图';OLD=OUT/'_制作核验'/'教学图草稿_01';OLD.mkdir()
for name in ['教学01_推理路线','教学06_元素与羟基守恒']:
    for folder,extension in [(FIG,'.png'),(SVG,'.svg')]:shutil.move(str(folder/(name+extension)),str(OLD/(name+extension)))
plt.rcParams.update({'font.family':['Times New Roman','SimSun'],'font.size':14,'axes.unicode_minus':False,'svg.fonttype':'path'})
NAVY,BLUE,GOLD,GREEN='#29475b','#377e9c','#ad8124','#45876c'
def clean(ax):ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
def box(ax,x,y,w,h,title,body,color=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.005,rounding_size=.012',fc='#eef4f7',ec=color,lw=1.2))
    ax.text(x+w/2,y+h*.77,title,ha='center',va='center',fontsize=16,color=color)
    ax.text(x+w/2,y+h*.35,body,ha='center',va='center',fontsize=14,color=NAVY,linespacing=1.6)
def arrow(ax,p,q):ax.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=15,lw=1.1,color=BLUE))
def save(fig,name):
    fig.savefig(FIG/(name+'.png'),dpi=210,bbox_inches='tight',facecolor='white')
    fig.savefig(SVG/(name+'.svg'),bbox_inches='tight',facecolor='white');plt.close(fig)
fig,ax=plt.subplots(figsize=(10.8,7.7));clean(ax)
positions=[(.03,.78),(.57,.78),(.57,.54),(.03,.54),(.03,.30),(.57,.30),(.57,.06),(.03,.06)]
cards=[('1  题目条件','记下分子式，辨认杂质。'),('2  碳氢清单','碳谱、DEPT与HSQC共同确定\n碳类型与直接氢。'),('3  整数氢数','先归一化面积，\n再用碳类型核对。'),('4  局部片段','确定乙酸酯、N-乙基\n与末端亚甲基。'),('5  元素守恒','得到六个独立环\n以及三个游离OH。'),('6  连接片段','COSY追踪氢链，\nHMBC与价态共同接桥。'),('7  全图验算','检查原子数、价态和环数，\n把相关放回完整图。'),('8  相对排列','用环约束、NOE和J\n讨论具体空间排列。')]
for (x,y),(title,body) in zip(positions,cards):box(ax,x,y,.40,.18,title,body)
for (x,y),(xx,yy) in zip(positions,positions[1:]):
    if y==yy:
        if xx>x:arrow(ax,(x+.412,y+.09),(xx-.012,yy+.09))
        else:arrow(ax,(x-.012,y+.09),(xx+.412,yy+.09))
    else:arrow(ax,(x+.20,y-.012),(xx+.20,yy+.192))
save(fig,'教学01_推理路线')
fig,ax=plt.subplots(figsize=(10.8,5.8));clean(ax)
box(ax,.025,.66,.42,.25,'先数碳上的氢','3×3 + 7×2 + 9 = 32',BLUE)
box(ax,.555,.66,.42,.25,'与分子式H35比较','还余三个氢，连在杂原子上。',GOLD)
box(ax,.025,.30,.42,.25,'氮已与三个碳相连','连接L、I、H，采用叔胺，无N-H。',GREEN)
box(ax,.555,.30,.42,.25,'剩余三个氧正好承载3H','5O − 酯的2O = 3O\n每个氧各带一个氢。',GREEN)
arrow(ax,(.46,.785),(.54,.785));arrow(ax,(.765,.645),(.765,.565));arrow(ax,(.46,.425),(.54,.425))
ax.text(.5,.15,'一个乙酸酯 + 三个游离OH',ha='center',fontsize=17,color=NAVY)
ax.text(.5,.065,'碳上32H + OH上3H = H35',ha='center',fontsize=16,color=NAVY)
save(fig,'教学06_元素与羟基守恒')
print('Updated two teaching diagrams; earlier images retained in QA.')
