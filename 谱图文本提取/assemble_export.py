from pathlib import Path
import csv
import json
import hashlib
import zipfile
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'MestReNova文本导出'
STEMS = ['01_1H','02_13C','03_DEPT135','04_HSQC','05_COSY','06_NOESY','07_HMBC']
LABELS = ['¹H NMR','¹³C NMR','DEPT 135','HSQC','COSY','NOESY','HMBC']
IR_LABELS = ['3414.71','2930.22','1715.10','1668.8','1464.6','1374.98','1255.18','1077.01','1037.34','898.70','474.19','422.10','410.00']

def write_tsv(path, headers, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(headers)
        writer.writerows(rows)

def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def peak_csv(stem, meta, data, suffix):
    dims=meta['dimensions']
    names=['序号']+[f"F{d}_{meta['axes'][d-1]['nucleus']}_ppm" for d in range(1,dims+1)]
    names+=['强度']+[f'F{d}_峰宽_ppm' for d in range(1,dims+1)]+['原注释','软件杂质标识','软件峰类型代码','软件峰模式代码']
    rows=[]
    for i,p in enumerate(data,1):
        rows.append([i]+p['shift_ppm']+[p['intensity']]+p['width_ppm']+
                    [p.get('annotation',''),p.get('compound_label',''),p.get('type',''),p.get('mode','')])
    write_tsv(OUT/f'{stem}_{suffix}.tsv',names,rows)

manifest=load_json(ROOT/'Word内嵌数据清单.json')
source=ROOT.parent/manifest['source']
assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256'], 'Source Word changed'
log=[]
all_meta={}
visible_labels=load_json(OUT/'Word图中文字及位置.json')
for stem in STEMS:
    meta=load_json(OUT/f'{stem}_metadata.json')
    auto=load_json(OUT/f'{stem}_auto_peaks.json')
    axes=[np.loadtxt(OUT/a['axis_file']) for a in meta['axes']]
    if meta['dimensions']==1:
        real=np.loadtxt(OUT/f'{stem}_real.txt')
        imag=np.loadtxt(OUT/f'{stem}_imag.txt')
        assert len(real)==len(imag)==len(axes[0])==meta['axes'][0]['points']
        write_tsv(OUT/f'{stem}_完整数值谱.tsv',['点序号','化学位移_ppm','实部强度','虚部强度'],
                  ([i,float(x),float(y),float(z)] for i,(x,y,z) in enumerate(zip(axes[0],real,imag))))
        shape=real.shape
    else:
        real=np.loadtxt(OUT/f'{stem}_real_matrix.tsv')
        imag=np.loadtxt(OUT/f'{stem}_imag_matrix.tsv')
        assert real.shape==imag.shape==(len(axes[0]),len(axes[1]))
        shape=real.shape
    assert np.isfinite(real).all() and np.isfinite(imag).all()
    peak_checks=[]
    for p in meta['original_peaks']:
        indexes=[int(np.argmin(np.abs(ax-shift))) for ax,shift in zip(axes,p['shift_ppm'])]
        if len(indexes)==1:
            left=max(0,indexes[0]-3);right=min(len(real),indexes[0]+4)
            nearby=real[left:right]
        else:
            r,c=indexes
            nearby=real[max(0,r-2):r+3,max(0,c-2):c+3]
        measured=float(nearby.max() if p['intensity']>=0 else nearby.min())
        peak_checks.append({'shift_ppm':p['shift_ppm'],'saved_intensity':p['intensity'],'nearby_matrix_extremum':measured})
    peak_csv(stem,meta,meta['original_peaks'],'原有峰及标注')
    peak_csv(stem,meta,auto['peaks'],'自动候选峰')
    item={'spectrum':stem,'matrix_shape':list(shape),'data_points':int(real.size),
          'original_peaks':len(meta['original_peaks']),'auto_candidates':auto['count'],
          'all_finite':True,'imaginary_all_zero':bool(np.all(imag==0)),
          'axis_strictly_descending':[bool(np.all(np.diff(a)<0)) for a in axes],
          'original_peak_intensity_checks':peak_checks}
    log.append(item)
    all_meta[stem]={'metadata':meta,'automatic_candidates':auto,
                    'word_visible_text':visible_labels[stem]['readable_groups']}
    initial=load_json(OUT/f'{stem}_candidate_peaks.json')
    initial['method']='MestReNova Peaks(spectrum, full-scale region); existing recorded peaks are used when present, otherwise automatically detected'
    (OUT/f'{stem}_candidate_peaks.json').write_text(json.dumps(initial,ensure_ascii=False,indent=2),encoding='utf-8')

# Raster IR is the only spectrum without a Word-embedded native Mnova object.
pixels=np.asarray(Image.open(ROOT/'原Word内嵌谱图'/'image1.png').convert('RGB'))
ir_rows=[]
for x in range(111,1260):
    col=pixels[40:559,x,:]
    ys=np.flatnonzero((col[:,0]>220)&(col[:,1]<120)&(col[:,2]>220))+40
    if not len(ys):
        continue
    wave=4000+(x-111)*(400-4000)/(1259-111)
    t=93+(558-float(np.median(ys)))*(102-93)/(558-63)
    t_min=93+(558-float(ys.max()))*(102-93)/(558-63)
    t_max=93+(558-float(ys.min()))*(102-93)/(558-63)
    ir_rows.append([round(wave,3),round(t,4),round(t_min,4),round(t_max,4),x,int(len(ys))])
write_tsv(OUT/'00_IR_图片标注峰.tsv',['原图标注波数_cm-1','来源'],([s,'Word 内嵌 IR 图片可见标注'] for s in IR_LABELS))
write_tsv(OUT/'00_IR_曲线近似数字化.tsv',['波数_cm-1_近似','透过率百分比_近似','同列曲线透过率下界','同列曲线透过率上界','原图x像素','同列曲线像素数'],ir_rows)
ir_info={'native_object':False,'peak_labels_cm_inverse':IR_LABELS,'approximate_curve_points':len(ir_rows),
         'visible_footer':{'name':'YLS-6','sample':'2046','user':'Administrator','date':'2025-04-25'},
         'image_size':[pixels.shape[1],pixels.shape[0]],
         'calibration':{'x_pixels':[111,1259],'wavenumber':[4000,400],'y_pixels':[558,63],'transmittance_percent':[93,102]},
         'limitation':'IR curve digitization is approximate and cannot reproduce the original instrument data or unlabelled peaks exactly.'}
all_meta['00_IR']=ir_info
(OUT/'全部谱信息.json').write_text(json.dumps(all_meta,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'导出校验.json').write_text(json.dumps({'word_sha256':manifest['source_sha256'],'spectra':log,'ir':ir_info},ensure_ascii=False,indent=2),encoding='utf-8')

lines=['# Word 解谱任务谱信息文本','',
       '来源仅为 2D_NMR_Problems_2026_final_ver.docx。7 份 NMR 使用本机 MestReNova 读取 Word 内嵌原生数据并通过其原生脚本接口导出。IR 来自同一 Word 的内嵌图片。',
       '', '## 题目正文','',
       '某种 Aconitum 植物中分离得到一种生物碱。HR ESI MS 给出的分子式为 **C24H35NO5**。题目说明：所有显著杂质已标注。',
       '', '## 导出覆盖情况','',
       '7 份 NMR 的完整处理后谱数据均已转为文本，包含逐点化学位移、实部和虚部强度、原有峰、原有标注、软件参数，以及软件自动检测的候选峰。导出覆盖完整谱宽，包含 Word 显示区域之外的数据。',
       '', 'IR 的 13 个可见波数标注已转写；曲线另外做了近似数字化。IR 没有内嵌仪器原始数值，图片不能精确还原原始采样数据。',
       '', 'Word 内嵌的 7 份 NMR 均没有保存积分区间或多重峰分析结果，因此没有可直接导出的积分氢数、裂分归属或 J 值。自动候选峰保留杂质、噪声、伪峰和可能的重叠，不等于化合物归属表；二维候选峰也不等于已经确认的相关关系。',
       '', '| 谱 | 完整数值点数或矩阵尺寸 | 原有峰/标注数 | 自动候选峰数 |',
       '|---|---:|---:|---:|']
for label,item in zip(LABELS,log):
    shape=' × '.join(str(v) for v in item['matrix_shape'])
    lines.append(f"| {label} | {shape} | {item['original_peaks']} | {item['auto_candidates']} |")
lines+=['','## IR','', '原图标注波数（cm⁻¹）：'+', '.join(IR_LABELS)+'。',
        '',f'曲线近似数字化保留 {len(ir_rows)} 个横向像素位置，数值见 00_IR_曲线近似数字化.tsv。该表的透过率为图片估读值；同列上下界反映曲线线宽和陡峰造成的读图范围。',
        '', '## 文件读法','',
        '一维谱的“完整数值谱.tsv”可直接读取：点序号、化学位移 ppm、实部强度、虚部强度。',
        '', '二维谱的 real_matrix.tsv 和 imag_matrix.tsv 是完整强度矩阵：每一行对应 axis_F1.txt 的同序位置，每一列对应 axis_F2.txt 的同序位置。HSQC/HMBC 的 F1 为 ¹³C、F2 为 ¹H；COSY/NOESY 两轴均为 ¹H。轴顺序保留软件导出方向，均由高 ppm 到低 ppm。',
        '', '“原有峰及标注.tsv”保留 Word 内嵌数据已有的峰及注释；“自动候选峰.tsv”来自在未保存的副本里清空峰列表后调用 MestReNova 自动找峰。峰强度保留正负号；峰宽单位为 ppm。原有峰表中的软件保存强度可能与数值谱上的峰顶不同，两类数值分别保留。谱参数、峰模式和类型代码保留在各 metadata.json 及全部谱信息.json 中。',
        '', '“Word图中文字.txt”保留原图可见的坐标轴文字及标注，包括软件自动显示而未列入原有峰表的溶剂参考文字。其逐字记录与位置另存于 Word图中文字及位置.json。',
        '', '## 各谱已有信息','']
for label,stem in zip(LABELS,STEMS):
    meta=all_meta[stem]['metadata']
    lines+=['### '+label,'',f"溶剂：{meta['solvent']}；谱类型：{meta['experiment_type']}；内嵌数据标题：{meta['title']}。",'']
    for axis in meta['axes']:
        lines.append(f"F{axis['dimension']}（{axis['nucleus']}）：{axis['frequency_MHz']:.6f} MHz，{axis['points']} 点，{axis['first_ppm']:.6f} 至 {axis['last_ppm']:.6f} ppm。")
    image_annotations=[x['text'] for x in visible_labels[stem]['readable_groups'] if any(k in x['text'] for k in ['CHCl','CDCl','Impurity','Oil','Acetone','AcOH','Water','TMS'])]
    if image_annotations:
        lines+=['','Word 图上可见标注：'+'；'.join(image_annotations)+'。']
    lines+=['','已有峰及标注：','']
    if not meta['original_peaks']:
        lines+=['没有已保存的峰标注。另有自动候选峰表。','']
        continue
    headers=['序号']+[f"F{a['dimension']} {a['nucleus']} δ ppm" for a in meta['axes']]+['强度','原有注释/软件标识']
    lines+=['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']
    for i,p in enumerate(meta['original_peaks'],1):
        notes='; '.join(dict.fromkeys(s for s in [p.get('annotation',''),p.get('compound_label','')] if s))
        row=[str(i)]+[f'{v:.5f}' for v in p['shift_ppm']]+[f"{p['intensity']:.6g}",notes.replace('|','/') or '—']
        lines.append('| '+' | '.join(row)+' |')
    lines+=['']
lines+=['## 完整性校验','',
        '7 份谱的轴长度与强度数组/矩阵尺寸一致，数值均为有限值。源 Word 的 SHA256 与提取时一致。校验明细保存在导出校验.json。',
        '', '源 Word 未修改。未读取工作目录中其他原有文件；所有本机导出输入均为本次从 Word 内嵌数据生成的副本。']
report=ROOT/'谱信息文本汇总.md'
report.write_text('\n'.join(lines)+'\n',encoding='utf-8')

# Package final information and raw numeric text; omit working scripts and binary copies.
package=ROOT/'Word谱信息文本导出.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    z.write(report,report.name)
    z.write(ROOT/'Word正文.txt','Word正文.txt')
    for f in sorted(OUT.iterdir()):
        if f.is_file() and not (f.name.endswith('_candidate_peaks.json') or f.name.startswith('export_log_') or f.name.startswith('auto_log_') or f.name=='01_1H_数值谱.csv'):
            z.write(f,'MestReNova文本导出/'+f.name)
print(json.dumps({'report':str(report),'zip':str(package),'zip_bytes':package.stat().st_size,
                  'total_nmr_points':sum(item['data_points'] for item in log),
                  'spectra':[{k:item[k] for k in ['spectrum','matrix_shape','original_peaks','auto_candidates']} for item in log],
                  'ir_curve_points':len(ir_rows)},ensure_ascii=False,indent=2))
