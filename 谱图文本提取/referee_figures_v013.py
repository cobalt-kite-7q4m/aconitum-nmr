from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'评议加固配图_v013'
assert not OUT.exists()
source=(ROOT/'prepare_homework_figures.py').read_text(encoding='utf-8').split('fig,axes=plt.subplots(4,1',1)[0]
source=source.replace("OUT=ROOT.parent/'解谱作业_正推稿'","OUT=ROOT/'评议加固配图_v013'")
exec(compile(source,'referee_figure_helpers','exec'))
from matplotlib.patches import FancyBboxPatch

fig,axes=plt.subplots(2,2,figsize=(12.1,7.1),constrained_layout=True)
contour(axes[0,0],'07_HMBC',5.235,5.315,63,70,'E 氢组对约 66–69 ppm 碳区的联系',.08)
contour(axes[0,1],'07_HMBC',1.605,1.695,73,79,'N 氢组对约 75–77 ppm 碳区的联系',.08)
contour(axes[1,0],'07_HMBC',1.86,1.95,73,79,'S 氢组对约 75–77 ppm 碳区的联系',.08)
contour(axes[1,1],'07_HMBC',1.605,1.695,30,33.5,'N 氢组对 S 所在碳区的联系',.08)
save(fig,'图40_桥头两侧的长程联系.png')

def text_node(ax,x,y,label,fontsize=14,color='#245278'):
    ax.text(x,y,label,ha='center',va='center',fontsize=fontsize,color=color,bbox={'facecolor':'white','edgecolor':'#aab7c0','boxstyle':'round,pad=.3'})
fig,axes=plt.subplots(1,2,figsize=(12.5,6.3),constrained_layout=True)
items=[('M',50.25,['E\nCH(OAc)','K\nCH','N\nCH','H\nCH(N)'],
        ['E 的氢 → M：氢–[E]–[M]。','E 的氢 → N / H：经 M 传递三键联系。','N 的氢 → E：氢–[N]–[M]–[E]。'],
        '闭合 E–T–Q–R–K–M–E；连接含氮 CH。'),
       ('J',51.53,['S\nCH2','O\nCH','N\nCH','D\nCH(OH)'],
        ['S 的氢 → J：氢–[S]–[J]。','S 的氢 → N / D：经 J 传递三键联系。','N 的氢 → S：氢–[N]–[J]–[S]。'],
        '闭合含氧氢链；连接 D 及含氮桥的 O 端。')]
for ax,(hub,ppm,neighbours,paths,task) in zip(axes,items):
    ax.set_axis_off();ax.set_xlim(-1.75,1.75);ax.set_ylim(-2.05,1.95)
    positions=[(-1.18,.65),(0,1.4),(1.18,.65),(0,-.1)]
    for (x,y),label in zip(positions,neighbours):
        ax.plot([0,x],[.65,y],lw=1.8,color='#427895');text_node(ax,x,y,label,14)
    text_node(ax,0,.65,f'{hub}\n{ppm:.2f} / 无氢碳',15)
    ax.text(0,-.65,task,ha='center',fontsize=12,color='#245278')
    for i,path in enumerate(paths):ax.text(-1.66,-1.05-i*.34,path,ha='left',fontsize=12,color='#333333')
    ax.set_title(f'桥头 {hub} 的四个邻接位置及相关路径',fontsize=14)
fig.supxlabel('线段表示组装后的单键；下方路径解释对应区域 HMBC，具体峰位配对同时结合图17。',fontsize=12)
save(fig,'图19_桥头碳与骨架闭环.png')

fig,axes=plt.subplots(1,2,figsize=(12.2,5.6),constrained_layout=True)
contour(axes[0],'07_HMBC',5.07,5.36,40,80,'烯氢对约 44 与 77 ppm 碳区的联系',.10)
ax=axes[1];ax.set_axis_off();ax.set_xlim(-1.75,1.75);ax.set_ylim(-1.45,1.95)
pos={'C':(0,1.3),'B':(0,.4),'D':(-1.15,-.15),'P':(1.15,-.15)}
for a,b in [('B','D'),('B','P')]:
    p=pos[a];q=pos[b];ax.plot([p[0],q[0]],[p[1],q[1]],color='#427895',lw=2)
for dx in [-.04,.04]:ax.plot([dx,dx],[.4,1.3],color='#427895',lw=1.8)
for key,(x,y) in pos.items():
    labels={'C':'C / CH2\n5.31、5.13','B':'B / 无氢烯碳\n153.99','D':'D / CH(OH)\n76.90','P':'P / CH\n44.16'}
    text_node(ax,x,y,labels[key],14)
ax.text(0,-.75,'D、P 各保留一个碳键位置，B 各以一个单键接入。',ha='center',fontsize=12)
ax.text(0,-1.10,'C 上烯氢 → D / P：氢–[C]–[B]–[D / P]。',ha='center',fontsize=12)
ax.set_title('双键两端的局部连接与三键路径',fontsize=14)
save(fig,'图20_双键连接与价态限制.png')
print('Created three focused bridge/alkene figures without using a named scaffold.')
