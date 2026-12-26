from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
from scipy.optimize import least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
DATA=ROOT/'MestReNova文本导出';OUT=ROOT/'氢数积分核验'
x=np.loadtxt(DATA/'01_1H_axis_F1.txt')[::-1]
y=np.loadtxt(DATA/'01_1H_real.txt')[::-1]/1e6
dx=float(np.median(np.diff(x)))
native=json.loads((OUT/'MestReNova_integrals.json').read_text())
unit=native['normalization_factor']*dx/1e6

def peak(xx,c,w,a,eta):
    gamma=w/2
    lor=gamma/(np.pi*((xx-c)**2+gamma**2))
    sigma=w/(2*np.sqrt(2*np.log(2)))
    gau=np.exp(-.5*((xx-c)/sigma)**2)/(sigma*np.sqrt(2*np.pi))
    return a*(eta*lor+(1-eta)*gau)

centers=[1.0563,1.0458,1.0247,1.0153,1.0005]
fits=[]
for lo,hi in [(0.985,1.135),(0.975,1.145),(0.995,1.125)]:
    mask=(x>=lo)&(x<=hi);xx=x[mask];yy=y[mask]
    # Triplet area weights 1:2:1; other components are unrestricted nuisance peaks.
    def components(p):
        c,d,w,a,eta,b0,b1=p[:7]
        trip=sum(peak(xx,c+offset*d,w,a*weight,eta) for offset,weight in [(-1,.25),(0,.5),(1,.25)])
        others=np.zeros_like(xx)
        for k in range(5):
            cc,ww,aa=p[7+3*k:10+3*k]
            others+=peak(xx,cc,ww,aa,eta)
        base=b0+b1*(xx-1.05)
        return trip,others,base
    p0=[1.0506,.01782,.0055,.040,.85,.01,0]
    lower=[1.048,.015,.002,.01,.2,-.03,-.5]
    upper=[1.053,.02,.010,.08,1,.10,.5]
    for c in centers:
        p0.extend([c,.006,.003 if c>1.01 else .0004])
        lower.extend([c-.003,.002,0]);upper.extend([c+.003,.016,.018])
    fit=least_squares(lambda p:sum(components(p))-yy,p0,bounds=(lower,upper),max_nfev=1000)
    trip,others,base=components(fit.x)
    trip_area=float(np.trapezoid(trip,xx));other_area=float(np.trapezoid(others,xx))
    fits.append({'window':[lo,hi],'triplet_finite_window_H_equiv':trip_area/unit,
        'triplet_full_model_H_equiv':float(fit.x[3]/unit),
        'other_component_finite_window_H_equiv':other_area/unit,'residual_rms_million':float(np.sqrt(np.mean((trip+others+base-yy)**2))),
        'J_Hz':float(fit.x[1]*400.132470802),'pseudoVoigt_Lorentz_fraction':float(fit.x[4])})
    if lo==.985:
        fig,axes=plt.subplots(2,1,figsize=(10,7),constrained_layout=True,gridspec_kw={'height_ratios':[3,1]})
        ax=axes[0];ax.plot(xx,yy,color='black',lw=1,label='原始数值谱')
        ax.plot(xx,trip+others+base,color='#bc2222',lw=1,label='总拟合')
        ax.plot(xx,trip,color='#147f4d',lw=1,label='1:2:1 三重峰模型')
        ax.plot(xx,others,color='#225eaa',lw=1,label='其余重叠组分')
        ax.set_xlim(hi,lo);ax.set_ylabel('Intensity / 10⁶')
        ax.legend(prop=font)
        ax.set_title('约 1.06 ppm 的重叠核验 仅作辅助证据',fontproperties=font,fontsize=14)
        axes[1].plot(xx,yy-trip-others-base,color='#444444',lw=.8)
        axes[1].set_xlim(hi,lo);axes[1].set_ylabel('Residual');axes[1].set_xlabel('δ / ppm')
        fig.savefig(OUT/'1.06ppm重叠模型核验.png',dpi=180)
        plt.close(fig)
(OUT/'1.06ppm重叠模型核验.json').write_text(json.dumps({'warning':'A constrained line-shape model is auxiliary evidence; it does not uniquely identify overlapping components.',
    'reference_native_integral_area_ppm_million':unit,'fits':fits},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(fits,ensure_ascii=False,indent=2))
