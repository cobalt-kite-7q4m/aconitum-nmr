from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
from scipy.signal import find_peaks
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
OUT=ROOT/'综合个数分析';OUT.mkdir(exist_ok=True)
DATA=ROOT/'MestReNova文本导出'
x=np.loadtxt(DATA/'01_1H_axis_F1.txt')[::-1]
y=np.loadtxt(DATA/'01_1H_real.txt')[::-1]
pk=json.loads((DATA/'01_1H_auto_peaks.json').read_text(encoding='utf-8'))['peaks']
freq=400.132470802

def get_lines(lo,hi,minheight=100000):
    return sorted([p['shift_ppm'][0] for p in pk if lo<p['shift_ppm'][0]<hi and p['intensity']>minheight])

checks=[]
for name,bounds,pattern,lines in [
 ('5.31', [5.301,5.32],'app d',[5.30704,5.31191]),
 ('5.27',[5.245,5.302],'app dd',get_lines(5.245,5.302)),
 ('5.13',[5.118,5.138],'app d',get_lines(5.118,5.138)),
 ('4.18',[4.16,4.2],'app d',get_lines(4.16,4.2)),
 ('3.37',[3.355,3.39],'app s',get_lines(3.355,3.39)),
 ('2.90',[2.88,2.93],'app dd',get_lines(2.88,2.93)),
 ('2.05',[2.048,2.057],'s',get_lines(2.048,2.057)),
 ('1.05',[1.01,1.08],'app t with overlap',[1.032764,1.050632,1.068432]),
 ('0.72',[.70,.74],'s',get_lines(.70,.74))]:
    lines=sorted(lines)
    if len(lines)==1: center=lines[0]
    else:center=float(np.mean(lines))
    spacings=[(b-a)*freq for a,b in zip(lines[:-1],lines[1:])]
    js=[]
    if pattern=='app d' and len(lines)==2:js=spacings
    elif pattern=='app dd' and len(lines)==4:
        small=(spacings[0]+spacings[2])/2
        js=[small+spacings[1],small]
    elif pattern.startswith('app t') and len(lines)==3:js=[float(np.mean(spacings))]
    checks.append({'name':name,'bounds':bounds,'appearance':pattern,'center_ppm':center,
        'line_positions_ppm':lines,'adjacent_line_spacings_Hz':spacings,
        'apparent_J_Hz':js,'warning':'Peak spacing describes the apparent pattern; unresolved couplings and overlap can remain.'})
for c in checks:
    c['fitted_component_pattern_hint']=c['appearance']
    c['J_is_component_model_estimate_not_confirmed_measurement']=True
    if c['name'] in ['5.31','5.13']:
        c['appearance']='br s with unresolved fine splitting; do not assert d'
    elif c['name']=='2.90':
        c['appearance']='m; a dd-like component pattern is only a model hint'
raw_line_checks=[]
for lo,hi in [(5.301,5.322),(5.245,5.302),(5.118,5.14),(4.13,4.24),(2.88,2.94)]:
    m=(x>lo)&(x<hi);rx=x[m];ry=y[m]
    indexes,props=find_peaks(ry,prominence=float(ry.max())*.03)
    raw_line_checks.append({'bounds':[lo,hi],'lines':[{'ppm':float(rx[i]),'height':float(ry[i]),'prominence':float(prom)} for i,prom in zip(indexes,props['prominences'])]})

# Validate key cross-peaks against the full numeric matrices, without treating noise hits as assignments.
points={'04_HSQC':[(111.98,5.308),(111.98,5.131),(75.24,5.283),(76.85,4.190),(66.54,3.387),(25.93,.722),(22.06,2.060),(13.68,1.054),(32.05,1.035),(32.05,1.903)],
        '07_HMBC':[(171.59,5.281),(171.59,2.064),(154.40,5.126),(153.97,5.315)],
        '05_COSY':[(4.002,2.905),(1.893,1.028),(2.485,1.036)],
        '06_NOESY':[(5.307,5.128),(4.009,3.375)]}
cross_checks={}
for stem,targets in points.items():
    a=np.loadtxt(DATA/f'{stem}_axis_F1.txt');b=np.loadtxt(DATA/f'{stem}_axis_F2.txt')
    z=np.loadtxt(DATA/f'{stem}_real_matrix.tsv')
    med=float(np.median(z));sigma=float(np.median(np.abs(z-med))/.67449)
    rows=[]
    for va,vb in targets:
        r=int(np.argmin(abs(a-va)));c=int(np.argmin(abs(b-vb)))
        patch=z[max(0,r-2):r+3,max(0,c-3):c+4]
        ind=np.unravel_index(np.argmax(np.abs(patch)),patch.shape)
        val=float(patch[ind])
        rows.append({'F1_ppm':va,'F2_ppm':vb,'nearby_extreme_intensity':val,
                     'global_robust_noise_sigma':sigma,'extreme_abs_over_global_sigma':abs(val-med)/sigma if sigma else None,
                     'qualification':'Noise ratio is descriptive only; axis streaks and coincident peaks must still be inspected.'})
    cross_checks[stem]=rows

# Keep a main-carbon inventory with an explicitly heuristic threshold and known solvent exclusions.
cdata=json.loads((DATA/'02_13C_auto_peaks.json').read_text(encoding='utf-8'))['peaks']
strong=[p for p in cdata if p['intensity']>5000 and 10<p['shift_ppm'][0]<180]
solvents=[77.477,77.363,77.160,76.844]
carbon=[p['shift_ppm'][0] for p in strong if min(abs(p['shift_ppm'][0]-v) for v in solvents)>.02]
carbon.sort(reverse=True)

fig,axes=plt.subplots(4,2,figsize=(13,12),constrained_layout=True)
display=[(5.22,5.335,'5.31 与 5.27 重叠 两个 1H 信号'),(5.08,5.17,'5.13 带肩峰的宽信号 1H 细裂分未定'),
         (4.13,4.24,'4.18 表观双峰 1H'),(3.94,4.07,'4.00 重叠区 约 2H 暂定'),
         (3.32,3.43,'3.37 表观单峰 1H'),(2.84,2.97,'2.90 复杂多重峰 1H'),
         (1.99,2.17,'2.05 主单峰 与 2.10 乙酸杂质'),(.985,1.10,'1.05 三重峰与其他信号重叠')]
for ax,(lo,hi,title) in zip(axes.ravel(),display):
    m=(x>=lo)&(x<=hi);ax.plot(x[m],y[m]/1e6,color='#9a2020',lw=1.2)
    ax.set_xlim(hi,lo);ax.set_title(title,fontproperties=font,fontsize=12)
    ax.set_xlabel('δ / ppm');ax.set_ylabel('Intensity / 10⁶')
    relevant=[p for p in pk if lo<p['shift_ppm'][0]<hi and p['intensity']>100000]
    if hi<5.4 and lo>5.2:
        for text,c in [('CH2 的一个 H',5.3095),('另一 CH 上的 H',5.2738)]:
            yi=float(np.interp(c,x,y))/1e6
            ax.annotate(text,xy=(c,yi),xytext=(c,yi+.20),ha='center',fontproperties=font,fontsize=8,
                        arrowprops={'arrowstyle':'-','lw':.7})
        ax.set_ylim(top=max(y[m])/1e6*1.3)
    elif 1.99<=lo<2.01:
        for c,text in [(2.05183,'主化合物候选'),(2.09908,'已标注乙酸')]:
            yi=float(np.interp(c,x,y))/1e6
            ax.annotate(text,xy=(c,yi),xytext=(c,yi+.6),ha='center',fontproperties=font,fontsize=9,
                        arrowprops={'arrowstyle':'-','lw':.7})
        ax.set_ylim(top=max(y[m])/1e6*1.25)
fig.suptitle('把谱线外观和氢数分别看清楚',fontproperties=font,fontsize=18)
fig.savefig(OUT/'主要信号裂分图.png',dpi=170)
plt.close(fig)

# Crops of numeric heteronuclear spectra show the two useful motifs for beginners.
fig,axes=plt.subplots(1,3,figsize=(14,6),constrained_layout=True)
for ax,stem,bounds,targets,title in [
 (axes[0],'04_HSQC',(5.07,5.36,106,117),[(5.308,111.98),(5.131,111.98)],'HSQC 两个氢连接到同一个碳'),
 (axes[1],'07_HMBC',(5.18,5.38,166,177),[(5.281,171.59)],'HMBC 5.28 ppm 氢关联羰基'),
 (axes[2],'07_HMBC',(1.96,2.17,166,177),[(2.064,171.59)],'HMBC 2.06 ppm 氢关联同一羰基')]:
    a=np.loadtxt(DATA/f'{stem}_axis_F1.txt');b=np.loadtxt(DATA/f'{stem}_axis_F2.txt');z=np.loadtxt(DATA/f'{stem}_real_matrix.tsv')
    lo,hi,yl,yh=bounds;rm=(a>=yl)&(a<=yh);cm=(b>=lo)&(b<=hi)
    zz=z[np.ix_(rm,cm)];xa=b[cm];ya=a[rm]
    noise=float(np.median(abs(z-np.median(z)))/.67449)
    levels=np.geomspace(max(float(zz.max())*.07,3*noise),float(zz.max())*.8,7)
    ax.contour(xa,ya,zz,levels=levels,colors='#b21f2d',linewidths=.8)
    for h,c in targets:
        ax.plot(h,c,'o',ms=7,mfc='none',mec='#126a94')
        ax.annotate(f'H {h:.2f} / C {c:.1f}',xy=(h,c),xytext=(0,20),textcoords='offset points',ha='center',fontsize=9)
    ax.set_xlim(hi,lo);ax.set_ylim(yh,yl);ax.set_xlabel('¹H δ / ppm');ax.set_ylabel('¹³C δ / ppm')
    ax.set_title(title,fontproperties=font,fontsize=12)
fig.savefig(OUT/'二维相关示例.png',dpi=170)
plt.close(fig)

fig,axes=plt.subplots(1,2,figsize=(11,4.8),constrained_layout=True)
for ax,lo,hi,title,count in [(axes[0],.665,.79,'0.72 ppm 单峰','相对面积约 3.00 支持 3H'),
                          (axes[1],3.325,3.445,'3.37 ppm 表观单峰','相对面积约 0.95 支持 1H')]:
    m=(x>=lo)&(x<=hi);ax.plot(x[m],y[m]/1e6,color='#9a2020',lw=1.2)
    ax.fill_between(x[m],y[m]/1e6,color='#8abce5',alpha=.3)
    ax.set_xlim(hi,lo);ax.set_xlabel('δ / ppm');ax.set_ylabel('Intensity / 10⁶')
    ax.set_title(title,fontproperties=font,fontsize=14)
    ax.text(.03,.90,count,transform=ax.transAxes,fontproperties=font,fontsize=11)
fig.suptitle('都是一条主要谱线 但氢数可以不同',fontproperties=font,fontsize=17)
fig.savefig(OUT/'单峰与氢数示例.png',dpi=170)
plt.close(fig)

(OUT/'综合核验数据.json').write_text(json.dumps({'apparent_patterns':checks,'raw_curve_line_checks':raw_line_checks,'key_2D_checks':cross_checks,
    'heuristic_main_carbon_inventory':carbon,'heuristic_carbon_count':len(carbon),
    'inventory_warning':'Height threshold and known-solvent exclusions produce a working inventory, not proof that every remaining line is analyte.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'raw_curve_lines':raw_line_checks,'carbon_count':len(carbon)},ensure_ascii=False,indent=2))
