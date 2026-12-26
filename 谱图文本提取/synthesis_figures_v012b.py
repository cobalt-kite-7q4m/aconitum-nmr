from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'综合正推配图_v012b'
assert not OUT.exists(), 'Keep every earlier figure version.'
old=(ROOT/'prepare_continuation_figures_v008.py').read_text(encoding='utf-8')
source=old.split('fig,axes=plt.subplots(1,2,figsize=(11.8,4.3)',1)[0]
source=source.replace('source=source.replace("OUT=ROOT.parent/\'解谱作业_正推稿\'", "OUT=ROOT.parent/\'解谱作业_正推稿\'/\'v008\'")', 'source=source.replace("OUT=ROOT.parent/\'解谱作业_正推稿\'", "OUT=ROOT/\'综合正推配图_v012b\'")')
source=source.replace("    if {a,b}=={11,12}:", """    if chemical and key in {frozenset((11,'O11')),frozenset((13,'O13'))}:
        t=np.linspace(.09,.83,120)
        wave=p[None,:]+t[:,None]*vec[None,:]+(.025*np.sin(12*np.pi*(t-.09)/.74))[:,None]*normal[None,:]
        ax.plot(wave[:,0],wave[:,1],color=color,lw=1.6)
        return
    if key==frozenset((21,'N')):
        t=(-2-p[0])/(q[0]-p[0]);lo=max(0,t-.055);hi=min(1,t+.055)
        for s,e in [(0,lo),(hi,1)]:
            p1=p+vec*s;p2=p+vec*e;ax.plot([p1[0],p2[0]],[p1[1],p2[1]],color=color,lw=width)
        return
    if {a,b}=={11,12}:""")
# Leave the two overlapping OH sites without assigned faces.
source=source.replace("frozenset((11,'O11')):'solid',",'').replace("frozenset((13,'O13')):'dash',",'')
source=source.replace("1:(-.23,.02),4:", "1:(-.23,.02),2:(-.28,-.03),3:(-.28,-.08),6:(0,-.25),4:")
source=source.replace("11:(-.27,.10)","11:(-.32,-.18)").replace("16:(-.22,.07)","16:(.08,-.22)").replace("18:(.06,-.13)","18:(-.08,-.16)")
source=source.replace('stop=p+vec*.78','stop=p+vec*(1.0 if key==frozenset((4,18)) else .78)')
exec(compile(source,'synthesis_helpers_v012','exec'))

fig=plt.figure(figsize=(12.2,6.6),constrained_layout=True)
grid=fig.add_gridspec(2,2,height_ratios=[1,1.05])
ax1=fig.add_subplot(grid[0,0]);ax2=fig.add_subplot(grid[0,1]);ax3=fig.add_subplot(grid[1,:])
contour(ax1,'07_HMBC',5.23,5.32,47.5,54.5,'E 氢组对桥头碳区的相关分布',.08)
contour(ax2,'07_HMBC',1.87,1.94,47.5,54.5,'S 氢组对桥头碳区的相关分布',.08)
for ax in (ax1,ax2):
    for ppm,label in [(50.25,'M'),(51.53,'J')]:
        ax.axhline(ppm,color='#929a9f',ls=':',lw=.7)
        ax.text(.98,ppm,f'{label}：{ppm:.2f}',transform=ax.get_yaxis_transform(),ha='right',va='bottom',fontsize=10,color='#52626c')
contour(ax3,'07_HMBC',2.85,2.96,150,158,'P 上 2.90 ppm 氢对 B 双键碳区的较弱联系',.08,levels=5)
save(fig,'图37_桥头配对与双键支点.png')

def node(ax,x,y,label,size=15):
    ax.text(x,y,label,ha='center',va='center',fontsize=size,bbox={'facecolor':'white','edgecolor':'#9cabb5','boxstyle':'circle,pad=.30'})
fig,axes=plt.subplots(1,3,figsize=(12.5,4.1),constrained_layout=True)
for ax,attach,title,word in [(axes[0],0,'H 接 K：K 在已建片段中满价','K 已接 R、V、M 并带一个氢，\n再增加 H 桥键会超过四价。'),(axes[1],2,'H 接 O：整体组装采用','H 对 V 的联系沿 H–O–V 传递。'),(axes[2],1,'H 直接接 V：超过四价','V 已有两个碳键和两个氢，\n再加一个碳键即超过四价。')]:
    ax.set_axis_off();ax.set_xlim(-.6,2.6);ax.set_ylim(-1,1.4)
    for i,label in enumerate(['K','V','O']):
        if i:ax.plot([i-1+.1,i-.1],[0,0],color='#405869',lw=2)
        node(ax,i,0,label);ax.text(i,-.4,['CH','CH2','CH'][i],ha='center',fontsize=11)
    if attach==0:
        for x,y,label in [(-.42,.56,'R'),(.52,.56,'M')]:
            ax.plot([0,x],[0,y],color='#405869',lw=1.7);node(ax,x,y,label,12)
    color='#245278' if attach==2 else '#b04e36'
    ax.plot([attach,attach],[.1,.8],color=color,lw=2);node(ax,attach,1,'H')
    ax.text(1,-.82,word,ha='center',fontsize=10,linespacing=1.5);ax.set_title(title,fontsize=13)
save(fig,'图30_H桥接两端的比较.png')

fig,ax=plt.subplots(figsize=(9,8.2),constrained_layout=True)
skeleton(ax,mode='numbers',chemical=True,title='完整连接与取代基的相对朝向')
ax.text(-3.4,-2.45,'1α–OAc；15β–OH；C11、C13 的 OH 以波浪键表示',fontsize=12,color='#245278')
save(fig,'图40_最终结构与两处未定取向.png')
print('Created three new scientific figures from the task data and final connection graph.')
