from pathlib import Path
ROOT=Path(__file__).resolve().parent
source=(ROOT/'prepare_homework_figures.py').read_text(encoding='utf-8').split('fig,axes=plt.subplots(4,1',1)[0]
source=source.replace("OUT=ROOT.parent/'解谱作业_正推稿'", "OUT=ROOT/'后续正推核验'")
exec(compile(source,'continuation_helpers','exec'))

fig,axes=plt.subplots(1,3,figsize=(14,5),constrained_layout=True)
contour(axes[0],'05_COSY',3.91,4.09,1.54,1.76,'COSY：1.65 对约 4.00 的相关',.10,both=True)
contour(axes[1],'05_COSY',3.91,4.09,1.80,1.98,'COSY：1.90 对约 4.00 的相关',.06,both=True)
contour(axes[2],'05_COSY',3.91,4.09,2.80,3.00,'COSY：2.90 对约 4.00 的相关',.10,both=True)
save(fig,'核验01_COSY含氧氢.png')

fig,axes=plt.subplots(6,1,figsize=(11,10),constrained_layout=True)
profiles=[('05_COSY',1.65,'COSY：1.65'),('05_COSY',1.90,'COSY：1.90'),('05_COSY',2.90,'COSY：2.90'),('06_NOESY',3.37,'NOESY：3.37'),('06_NOESY',5.31,'NOESY：5.31'),('06_NOESY',5.13,'NOESY：5.13')]
for ax,(stem,h,title) in zip(axes,profiles):
    a,b,z=two[stem];rm=abs(a-h)<.025;cm=(b>3.9)&(b<4.1)
    profile=z[rm][:,cm].sum(axis=0)
    ax.plot(b[cm],profile/max(abs(profile)),color='#194d72')
    ax.set_xlim(4.10,3.90);ax.set_ylim(-1.15,1.15);ax.axhline(0,color='.6',lw=.5)
    ax.set_title(title);ax.set_xlabel('δH / ppm')
    for x in [4.01,3.98]:ax.axvline(x,color='.6',ls=':',lw=.7)
save(fig,'核验02_含氧区相关截面.png')

fig,axes=plt.subplots(1,3,figsize=(14,6),constrained_layout=True)
contour(axes[0],'07_HMBC',.66,.78,28,61,'HMBC：0.72 甲基的碳邻域',.05)
contour(axes[1],'07_HMBC',3.30,3.45,42,69,'HMBC：3.37 的含氮碳相关',.08)
contour(axes[2],'07_HMBC',5.07,5.36,40,80,'HMBC：两个烯氢的脂肪碳相关',.10)
save(fig,'核验03_HMBC骨架位置.png')

fig,axes=plt.subplots(1,3,figsize=(14,5),constrained_layout=True)
contour(axes[0],'06_NOESY',3.91,4.09,3.29,3.46,'NOESY：3.37 对含氧氢',.08,both=True)
contour(axes[1],'06_NOESY',3.91,4.09,5.23,5.36,'NOESY：约 5.31 对含氧氢',.08,both=True)
contour(axes[2],'06_NOESY',3.91,4.09,5.06,5.19,'NOESY：约 5.13 对含氧氢',.08,both=True)
save(fig,'核验04_NOESY含氧氢.png')
print('Four spectral inspection panels saved.')
