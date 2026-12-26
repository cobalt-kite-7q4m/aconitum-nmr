from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
from scipy.signal import find_peaks
from scipy import sparse
from scipy.sparse.linalg import spsolve
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
OUT=ROOT/'氢数积分核验'
DATA=ROOT/'MestReNova文本导出'
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')

def read(stem):
    return np.loadtxt(DATA/f'{stem}_axis_F1.txt')[::-1],np.loadtxt(DATA/f'{stem}_real.txt')[::-1]
x,y=read('01_1H')
regions=json.loads((OUT/'积分区间.json').read_text(encoding='utf-8'))
mask=(x>=0.55)&(x<=5.65)
xx=x[mask];yy=y[mask]

def asls(values,lam,p=0.001,iterations=15):
    n=len(values); D=sparse.diags([np.ones(n-2),-2*np.ones(n-2),np.ones(n-2)],[0,1,2],shape=(n-2,n),format='csc')
    penalty=lam*(D.T@D)
    w=np.ones(n)
    for _ in range(iterations):
        z=spsolve(sparse.diags(w,format='csc')+penalty,w*values)
        w=np.where(values>z,p,1-p)
    return z

baselines={'原谱不额外扣基线':np.zeros_like(y)}
for lam in [1e6,1e7,1e8]:
    z=asls(yy,lam)
    full=np.zeros_like(y);full[mask]=z
    baselines[f'AsLS_lambda_{int(lam)}']=full

def integrate(lo,hi,base):
    m=(x>=lo)&(x<=hi)
    return float(np.trapezoid((y-base)[m],x[m]))

variants=[]
for bname,base in baselines.items():
    for scale in [-0.01,0,0.01,0.02]:
        areas=[]
        for name,lo,hi in regions:
            areas.append(integrate(lo-scale,hi+scale,base))
        variants.append({'method':bname,'boundary_expansion_ppm':scale,'reference_area':areas[1],
                         'normalized':[a/areas[1] for a in areas]})

robust=[]
for idx,(name,lo,hi) in enumerate(regions):
    vals=[r['normalized'][idx] for r in variants]
    robust.append({'id':name,'bounds':[lo,hi],'minimum':min(vals),'maximum':max(vals),
                   'median':float(np.median(vals)),'all_variants':vals})
(OUT/'积分敏感性分析.json').write_text(json.dumps({'variants':variants,'regions':robust},ensure_ascii=False,indent=2),encoding='utf-8')

# Recover negative DEPT extrema; the preceding software default peak list was positive-only.
cx,cy=read('02_13C');dx,dy=read('03_DEPT135')
pos,pp=find_peaks(dy,prominence=800,distance=3)
neg,nprom=find_peaks(-dy,prominence=800,distance=3)
dept=[]
for sign,peaks,props in [(1,pos,pp),(-1,neg,nprom)]:
    for ind,prom in zip(peaks,props['prominences']):
        if 10<dx[ind]<120:
            dept.append({'ppm':float(dx[ind]),'intensity':float(dy[ind]),'sign':sign,'prominence':float(prom)})
dept.sort(key=lambda p:-p['ppm'])
carbon=json.loads((DATA/'02_13C_auto_peaks.json').read_text(encoding='utf-8'))['peaks']
comparisons=[]
for p in carbon:
    c=p['shift_ppm'][0]
    if not 10<c<180:continue
    predicted=c-0.135
    candidates=[q for q in dept if abs(q['ppm']-predicted)<0.10]
    best=max(candidates,key=lambda q:abs(q['intensity']),default=None)
    comparisons.append({'carbon_13C_ppm':c,'expected_DEPT_ppm_with_offset':predicted,'nearby_DEPT_extremum':best})
(OUT/'DEPT正负峰核验.json').write_text(json.dumps({'reference_offset_ppm':-0.135,'extrema':dept,'comparisons':comparisons},ensure_ascii=False,indent=2),encoding='utf-8')

# Overview and isolated regions, using readable units and showing the reference.
fig,axes=plt.subplots(4,2,figsize=(13,13),constrained_layout=True)
selected=[(0,'约 5.30 ppm 重叠区'),(1,'5.13 ppm 参考信号'),(2,'约 4.18 ppm'),(3,'约 4.00 ppm 重叠区'),
          (4,'3.37 ppm'),(5,'约 2.90 ppm'),(15,'约 1.06 ppm 重叠区'),(16,'约 0.73 ppm')]
for ax,(idx,title) in zip(axes.ravel(),selected):
    name,lo,hi=regions[idx]
    show=(x>lo-.06)&(x<hi+.06)
    ax.plot(x[show],y[show]/1e6,color='#9e1b1b',lw=1.1,label='原谱')
    ax.axvspan(lo,hi,color='#97c8ff',alpha=.25)
    ax.axvline(lo,color='#185a9d',ls='--',lw=.8);ax.axvline(hi,color='#185a9d',ls='--',lw=.8)
    ax.set_xlim(hi+.05,lo-.05)
    ax.set_title(title,fontproperties=font)
    ax.set_xlabel('δ / ppm');ax.set_ylabel('Intensity / 10⁶')
    r=robust[idx]
    sensitivity=f"Sensitivity {r['minimum']:.2f}–{r['maximum']:.2f}" if idx!=1 else 'Reference set to 1.00 H'
    ax.text(.02,.95,sensitivity,transform=ax.transAxes,va='top',fontsize=10)
fig.suptitle('¹H 积分区间与边界敏感性',fontproperties=font,fontsize=18)
fig.savefig(OUT/'积分区间核验.png',dpi=170)
fig.savefig(OUT/'积分区间核验.pdf')
plt.close(fig)

fig,axes=plt.subplots(3,1,figsize=(13,9),constrained_layout=True)
for ax,(lo,hi) in zip(axes,[(105,116),(62,80),(10,60)]):
    m=(dx>=lo)&(dx<=hi)
    ax.plot(dx[m]+.135,dy[m],color='#163a66',lw=1)
    ax.axhline(0,color='gray',lw=.7)
    ax.set_xlim(hi+.135,lo+.135)
    labelled=[]
    label_targets=[111.95,76.90,75.26,69.03,67.86,66.47,57.33,38.18,31.78,26.30,25.88,23.54,22.06,13.66]
    for c in comparisons:
        if lo+.135<c['carbon_13C_ppm']<hi+.135:
            ax.axvline(c['carbon_13C_ppm'],lw=.4,color='gray',alpha=.5)
            if c['nearby_DEPT_extremum'] and min(abs(c['carbon_13C_ppm']-t) for t in label_targets)<.02 and not any(abs(c['carbon_13C_ppm']-t)<.12 for t in labelled):
                p=c['nearby_DEPT_extremum']
                ax.annotate(f"{c['carbon_13C_ppm']:.2f}",xy=(p['ppm']+.135,p['intensity']),
                            xytext=(0,10 if p['sign']>0 else -16),textcoords='offset points',ha='center',fontsize=8)
                labelled.append(c['carbon_13C_ppm'])
    ax.margins(y=.16)
    ax.set_xlabel('δ / ppm (DEPT axis shifted +0.135 ppm)');ax.set_ylabel('DEPT intensity')
fig.suptitle('DEPT 135 正负相位核验',fontproperties=font,fontsize=17)
fig.savefig(OUT/'DEPT正负相位核验.png',dpi=170)
plt.close(fig)
print(json.dumps({'robustness':[{k:r[k] for k in ['id','minimum','maximum','median']} for r in robust],
                  'dept_matches':comparisons},ensure_ascii=False,indent=2))
