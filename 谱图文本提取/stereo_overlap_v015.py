from pathlib import Path
import sys,json,subprocess
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'立体构型再核验_v015';assert not OUT.exists();OUT.mkdir()
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import find_peaks
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':font.get_name(),'axes.unicode_minus':False,'font.size':12})
DATA=ROOT/'MestReNova文本导出'
two={s:(np.loadtxt(DATA/f'{s}_axis_F1.txt'),np.loadtxt(DATA/f'{s}_axis_F2.txt'),np.loadtxt(DATA/f'{s}_real_matrix.tsv')) for s in ['04_HSQC','05_COSY','06_NOESY','07_HMBC']}

def shape(x,c,w,kind):
    t=(x-c)/w
    g=np.exp(-4*np.log(2)*t*t);l=1/(1+4*t*t)
    return g if kind=='G' else l if kind=='L' else .5*g+.5*l

ca,ha,z=two['04_HSQC'];cm=(ca>=65.8)&(ca<=72);hm=(ha>=3.89)&(ha<=4.13)
CC,HH=np.meshgrid(ca[cm],ha[hm],indexing='ij');zz=z[np.ix_(cm,hm)]/1000
fits=[]
for kindc,kindh in [('G','G'),('G','L'),('P','G'),('P','L'),('L','G')]:
    for initial in [(4.00,4.02),(4.02,4.00),(3.98,4.02),(4.008,4.008)]:
        p0=[2.5,2.5,.02,1.4,*initial,.028,.032,0,0,0]
        low=[.01,.01,-.35,.65,3.94,3.94,.012,.012,-.25,-.15,-1]
        high=[10,10,.35,2.5,4.065,4.065,.09,.09,.25,.15,1]
        def comp(p):
            af,ag,dc,wc,hf,hg,wf,wg,b0,bc,bh=p
            f=af*shape(CC,69.03+dc,wc,kindc)*shape(HH,hf,wf,kindh)
            g=ag*shape(CC,67.86+dc,wc,kindc)*shape(HH,hg,wg,kindh)
            return f,g,b0+bc*(CC-68.5)+bh*(HH-4.01)
        fit=least_squares(lambda p:(sum(comp(p))-zz).ravel(),p0,bounds=(low,high),max_nfev=600)
        rms=float(np.sqrt(np.mean(fit.fun**2)));cov=np.linalg.pinv(fit.jac.T@fit.jac)*float(np.sum(fit.fun**2)/(fit.fun.size-len(fit.x)))
        fits.append({'carbon_shape':kindc,'proton_shape':kindh,'initial_H':initial,'rms_scaled':rms,'parameters':fit.x.tolist(),'H_F':float(fit.x[4]),'H_G':float(fit.x[5]),'delta_H_G_minus_F':float(fit.x[5]-fit.x[4]),'conditional_H_standard_errors':np.sqrt(np.maximum(0,np.diag(cov)))[4:6].tolist(),'success':bool(fit.success),'CFWHM':float(fit.x[3]),'HFWHMs':fit.x[6:8].tolist()})
best_by_model=[]
for kc,kh in [('G','G'),('G','L'),('P','G'),('P','L'),('L','G')]:best_by_model.append(min((f for f in fits if f['carbon_shape']==kc and f['proton_shape']==kh),key=lambda f:f['rms_scaled']))
with (OUT/'HSQC双组分敏感性拟合.json').open('x',encoding='utf-8') as f:json.dump({'qualification':'Conditional line-shape fits of processed HSQC pixels, not newly acquired resolution. Different profile assumptions must be compared before any stereochemical claim. F/G denote measured carbon labels, not preassigned NOE partners.','best_by_model':best_by_model,'all_fits':fits},f,ensure_ascii=False,indent=2)
print(json.dumps([{k:v for k,v in f.items() if k not in ['parameters']} for f in best_by_model],ensure_ascii=False),flush=True)

# Compare direct-dimension profiles without replacing them by interpolated peaks.
profiles=[]
for stem,partners,polarity in [('05_COSY',[(1.65,.035,'COSY：N / H9'),(1.90,.045,'COSY：S / H14'),(2.90,.03,'COSY：P / H12')],1),('06_NOESY',[(3.37,.03,'NOESY：H20'),(5.13,.025,'NOESY：H17b'),(1.65,.035,'NOESY：H9'),(2.90,.03,'NOESY：H12'),(1.90,.04,'NOESY：H14')],-1),('07_HMBC',[(66.47,.65,'HMBC：含氮 CH 碳区'),(44.78,.5,'HMBC：约 44 ppm 碳区'),(67.86,.45,'HMBC：约 68 ppm 碳区')],1)]:
    a,b,zz=two[stem];bm=(b>=3.89)&(b<=4.13)
    for centre,width,label in partners:
        am=abs(a-centre)<=width;yy=polarity*np.mean(zz[am,:],axis=0)[bm]
        x=b[bm];k=int(np.argmax(yy));above=np.maximum(yy-np.quantile(yy,.15),0)
        profiles.append({'label':label,'stem':stem,'x':x,'y':yy,'top_H':float(x[k]),'weighted_centroid':float(np.sum(x*above)/np.sum(above))})
fig,axes=plt.subplots(3,1,figsize=(10.8,8.8),constrained_layout=True)
for ax,stem in zip(axes,['05_COSY','06_NOESY','07_HMBC']):
    for p in profiles:
        if p['stem']==stem:
            norm=max(abs(p['y']).max(),1);ax.plot(p['x'],p['y']/norm,marker='.',ms=3,lw=1,label=p['label'])
    ax.set_xlim(4.10,3.91);ax.axhline(0,color='#aaa',lw=.6);ax.set_ylabel('各剖面归一化强度');ax.legend(fontsize=10,ncol=2);ax.set_xlabel('δH / ppm')
axes[0].set_title('含氧氢区的原始采样剖面：各实验保留自身坐标')
fig.savefig(OUT/'含氧氢区多实验剖面.png',dpi=180);plt.close(fig)
with (OUT/'含氧氢区剖面数值.json').open('x',encoding='utf-8') as f:json.dump([{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in p.items()} for p in profiles],f,ensure_ascii=False,indent=2)

# Render existing literature pages for visual reference only.
poppler=Path('./.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
ref=OUT/'文献图式参考';ref.mkdir()
targets=[(ROOT.parent/'参考SI'/'2026来自乌头摆根部的两种新二萜类生物碱.pdf',4),(ROOT.parent/'参考SI'/'2026来自乌头摆根部的两种新二萜类生物碱.pdf',5),(ROOT.parent/'参考SI'/'12-epi-Turpelline（文献）.pdf',4)]
for i,(file,page) in enumerate(targets,1):
    proc=subprocess.run([str(poppler),'-f',str(page),'-l',str(page),'-r','160','-png','-singlefile',str(file),str(ref/f'ref-{i:02d}')],capture_output=True)
    assert proc.returncode==0,proc.stderr
print('Raw slices, conditional fits and literature reference pages saved.',flush=True)

