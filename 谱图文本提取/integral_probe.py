from pathlib import Path
import numpy as np
import json

root=Path(__file__).resolve().parent
out=root/'氢数积分核验'
out.mkdir(exist_ok=True)
data=root/'MestReNova文本导出'
x=np.loadtxt(data/'01_1H_axis_F1.txt')[::-1]
y=np.loadtxt(data/'01_1H_real.txt')[::-1]
windows=[('5.30 重叠区',5.22,5.44),('5.13',5.07,5.19),('4.19',4.14,4.26),('4.01',3.93,4.09),('3.40',3.34,3.45),
         ('2.93',2.86,3.00),('2.78',2.71,2.85),('2.35–2.64',2.32,2.68),('2.13–2.32',2.13,2.32),('AcOH 与 2.07 重叠区',2.00,2.13),
         ('1.86–1.97',1.85,1.98),('1.76 水重叠区',1.69,1.84),('1.52–1.68',1.50,1.68),('1.30–1.50',1.30,1.50),
         ('1.24 油重叠区',1.20,1.30),('1.06',0.98,1.14),('0.87 杂质区',0.81,0.95),('0.73',0.67,0.79)]
def area(lo,hi,method='linear'):
    mask=(x>=lo)&(x<=hi)
    xx=x[mask];yy=y[mask]
    left=np.median(y[(x>=lo-0.01)&(x<=lo+0.006)])
    right=np.median(y[(x>=hi-0.006)&(x<=hi+0.01)])
    if method=='linear':yy=yy-np.interp(xx,[lo,hi],[left,right])
    elif method=='constant':yy=yy-(left+right)/2
    return float(np.trapezoid(yy,xx)),left,right
unit=area(5.07,5.19)[0]
result=[]
for name,lo,hi in windows:
    a,l,r=area(lo,hi)
    result.append({'region':name,'from':lo,'to':hi,'area':a,'relative_to_5.13_H1':a/unit,'baseline_left':l,'baseline_right':r})
(out/'初步分区积分.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
