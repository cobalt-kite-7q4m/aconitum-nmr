from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'立体构型再核验_v015'
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
from scipy.signal import find_peaks
from scipy.optimize import least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc');plt.rcParams.update({'font.family':font.get_name(),'axes.unicode_minus':False,'font.size':12})
DATA=ROOT/'MestReNova文本导出';x=np.loadtxt(DATA/'01_1H_axis_F1.txt');y=np.loadtxt(DATA/'01_1H_real.txt')
fig,axes=plt.subplots(3,1,figsize=(10.3,7.8),constrained_layout=True);peak_record=[]
for ax,lo,hi,title in zip(axes,[3.92,1.60,2.855],[4.09,1.705,2.95],['H11/H13 所在含氧氢区','H9 所在区域：邻接碳中 C11 带氢','H12 所在区域：同时邻接 C11、C13']):
    mask=(x>=lo)&(x<=hi);xx=x[mask];yy=y[mask];peaks,prop=find_peaks(yy,prominence=.04*max(yy))
    positions=xx[peaks].tolist();peak_record.append({'region':title,'resolved_local_maxima_ppm':positions})
    ax.plot(xx,yy/1e6,lw=1,color='#263e50');ax.set_xlim(hi,lo);ax.set_ylabel('相对强度 / 10⁶');ax.set_xlabel('δH / ppm');ax.set_title(title)
    for pos in positions:ax.axvline(pos,color='#c5c5c5',ls=':',lw=.5)
fig.savefig(OUT/'含氧氢与两侧CH的精细裂分.png',dpi=190);plt.close(fig)
with (OUT/'一维局部极大值.json').open('x',encoding='utf-8') as f:json.dump(peak_record,f,ensure_ascii=False,indent=2)

fits=json.loads((OUT/'HSQC双组分敏感性拟合.json').read_text(encoding='utf-8'))['best_by_model']
profiles=json.loads((OUT/'含氧氢区剖面数值.json').read_text(encoding='utf-8'))
noe=[p for p in profiles if p['label'] in ['NOESY：H20','NOESY：H17b']]
results=[]
for hs in fits:
    for kind in ['G','L']:
        for delta0 in [-.012,-.005,.005]:
            def shape(xx,c,w):
                t=(xx-c)/w
                return np.exp(-4*np.log(2)*t*t) if kind=='G' else 1/(1+4*t*t)
            def residual(p):
                delta,wf,wg=p[:3];parts=[]
                for i,item in enumerate(noe):
                    xx=np.array(item['x']);yy=np.array(item['y']);yy=yy/max(abs(yy).max(),1)
                    af,ag,b0,b1=p[3+4*i:7+4*i]
                    model=af*shape(xx,hs['H_F']+delta,wf)+ag*shape(xx,hs['H_G']+delta,wg)+b0+b1*(xx-4.01)
                    parts.extend(model-yy)
                return parts
            p0=[delta0,.030,.030, .6,.6,0,0, .6,.6,0,0]
            low=[-.03,.008,.008,0,0,-.15,-1,0,0,-.15,-1];high=[.015,.065,.065,2,2,.15,1,2,2,.15,1]
            fit=least_squares(residual,p0,bounds=(low,high),max_nfev=800)
            fractions={item['label']:float(fit.x[3+4*i]/max(fit.x[3+4*i]+fit.x[4+4*i],1e-12)) for i,item in enumerate(noe)}
            results.append({'HSQC_model':hs['carbon_shape']+hs['proton_shape'],'NOE_shape':kind,'initial_offset':delta0,'rms':float(np.sqrt(np.mean(np.array(fit.fun)**2))),'offset':float(fit.x[0]),'width_F_G':fit.x[1:3].tolist(),'F_fraction':fractions,'parameters':fit.x.tolist()})
best=[]
for hm in set(r['HSQC_model'] for r in results):
    for kind in ['G','L']:best.append(min((r for r in results if r['HSQC_model']==hm and r['NOE_shape']==kind),key=lambda r:r['rms']))
with (OUT/'NOESY双组分的模型依赖性.json').open('x',encoding='utf-8') as f:json.dump({'qualification':'Conditional fits using HSQC-derived centroids and common NOE lineshapes. Fractions are model parameters, not separately observed crosspeaks. Similar fits with different fractions prevent independent assignments.','best_by_model':best,'all_fits':results},f,ensure_ascii=False,indent=2)
print(json.dumps([{k:v for k,v in r.items() if k!='parameters'} for r in best],ensure_ascii=False),flush=True)
