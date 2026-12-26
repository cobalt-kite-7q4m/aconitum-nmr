from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'分析工具包'))
import numpy as np
DATA=ROOT/'MestReNova文本导出'
OUT=ROOT/'后续正推核验'
OUT.mkdir(exist_ok=True)
C={'A':171.61,'B':153.99,'C':111.95,'D':76.90,'E':75.26,'F':69.03,'G':67.86,'H':66.47,'I':57.33,'J':51.53,'K':50.96,'L':50.90,'M':50.25,'N':44.78,'O':44.35,'P':44.16,'Q':38.18,'R':34.09,'S':31.78,'T':26.30,'U':25.88,'V':23.54,'W':22.06,'X':13.66}
H={'C_a':5.31,'C_b':5.13,'D':4.18,'E':5.27,'F':3.98,'G':4.01,'H':3.37,'I_a':2.49,'I_b':2.23,'K':1.45,'L_a':2.54,'L_b':2.41,'N':1.65,'O':2.03,'P':2.90,'Q_a':1.56,'Q_b':1.36,'S_a':1.90,'S_b':1.04,'T_a':2.43,'T_b':2.03,'U':.72,'V_a':2.15,'V_b':1.35,'W':2.05,'X':1.05}
experiments={}
for stem in ['04_HSQC','05_COSY','06_NOESY','07_HMBC']:
    a=np.loadtxt(DATA/f'{stem}_axis_F1.txt');b=np.loadtxt(DATA/f'{stem}_axis_F2.txt');z=np.loadtxt(DATA/f'{stem}_real_matrix.tsv')
    sigma=float(np.median(np.abs(z-np.median(z)))/.67449)
    experiments[stem]=(a,b,z,sigma)

def probe(stem,f1,f2,w1,w2):
    a,b,z,noise=experiments[stem]
    rr=np.where(abs(a-f1)<=w1)[0];cc=np.where(abs(b-f2)<=w2)[0]
    if len(rr)==0:rr=np.array([int(np.argmin(abs(a-f1)))])
    if len(cc)==0:cc=np.array([int(np.argmin(abs(b-f2)))])
    patch=z[np.ix_(rr,cc)]
    p=np.unravel_index(np.argmax(abs(patch)),patch.shape)
    val=float(patch[p]);r=int(rr[p[0]]);c=int(cc[p[1]])
    return {'intensity':val,'noise_ratio':round(abs(val)/noise,2),'peak_F1':round(float(a[r]),4),'peak_F2':round(float(b[c]),4)}

hmbc=[]
for h,hv in H.items():
    for c,cv in C.items():
        if c==h.split('_')[0]:continue
        value=probe('07_HMBC',cv,hv,.7,.015)
        if value['noise_ratio']>=4:
            hmbc.append({'H_label':h,'C_label':c,'target_H':hv,'target_C':cv,**value})
target_pairs=[('E','T_a'),('E','T_b'),('T_a','Q_a'),('T_a','Q_b'),('T_b','Q_a'),('T_b','Q_b'),('K','V_a'),('K','V_b'),('V_a','O'),('V_b','O'),('N','G'),('N','F'),('G','P'),('F','P'),('G','S_a'),('F','S_a'),('G','S_b'),('F','S_b'),('D','G'),('D','F'),('S_a','S_b'),('X','L_a'),('X','L_b')]
cosy=[]
for h1,h2 in target_pairs:
    val=probe('05_COSY',H[h1],H[h2],.025,.025)
    reciprocal=probe('05_COSY',H[h2],H[h1],.025,.025)
    cosy.append({'H1':h1,'H2':h2,'shifts':[H[h1],H[h2]],**val,'reciprocal_noise_ratio':reciprocal['noise_ratio'],'reciprocal_F1':reciprocal['peak_F1'],'reciprocal_F2':reciprocal['peak_F2']})
noe_pairs=[('E','N'),('E','K'),('E','H'),('D','O'),('D','S_a'),('D','S_b'),('D','N'),('G','H'),('F','H'),('F','C_a'),('F','C_b'),('G','C_a'),('G','C_b'),('U','K'),('U','H'),('N','K'),('H','I_a'),('H','I_b')]
noesy=[]
for h1,h2 in noe_pairs:
    val=probe('06_NOESY',H[h1],H[h2],.018,.018)
    reciprocal=probe('06_NOESY',H[h2],H[h1],.018,.018)
    noesy.append({'H1':h1,'H2':h2,'shifts':[H[h1],H[h2]],**val,'reciprocal_noise_ratio':reciprocal['noise_ratio'],'reciprocal_F1':reciprocal['peak_F1'],'reciprocal_F2':reciprocal['peak_F2']})

for name,rows in [('HMBC局部核验',hmbc),('COSY局部核验',cosy),('NOESY局部核验',noesy)]:
    target=OUT/(name+'.json')
    assert not target.exists(),target
    with target.open('x',encoding='utf-8') as f:json.dump(rows,f,ensure_ascii=False,indent=2)
    with (OUT/(name+'.tsv')).open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');writer.writeheader();writer.writerows(rows)
print(json.dumps({'noise':{s:v[3] for s,v in experiments.items()},'COSY':cosy,'NOESY':noesy,'HMBC_anchor_rows':[r for r in hmbc if r['H_label'] in ['U','H','C_a','C_b','E','L_a','L_b']]},ensure_ascii=False,indent=2))
