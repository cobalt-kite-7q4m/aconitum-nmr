from pathlib import Path
import json,csv,hashlib,zipfile

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'氢数积分核验'
native=json.loads((OUT/'MestReNova_integrals.json').read_text(encoding='utf-8'))
robust=json.loads((OUT/'积分敏感性分析.json').read_text(encoding='utf-8'))
dept=json.loads((OUT/'DEPT正负峰核验.json').read_text(encoding='utf-8'))
model=json.loads((OUT/'1.06ppm重叠模型核验.json').read_text(encoding='utf-8'))
source_info=json.loads((ROOT/'Word内嵌数据清单.json').read_text(encoding='utf-8'))
assert hashlib.sha256((ROOT.parent/source_info['source']).read_bytes()).hexdigest()==source_info['source_sha256']

labels=['约 5.30 重叠区','5.13 参考信号','约 4.18','约 4.00 重叠区','3.37','约 2.90','约 2.76 宽峰',
        '2.32–2.68 重叠区','2.13–2.32 含丙酮区','2.00–2.13 含乙酸区','1.85–2.00 重叠区','1.69–1.85 含水区',
        '1.50–1.69 重叠区','1.30–1.50 重叠区','1.20–1.30 含油区','约 1.05 重叠区','约 0.72']
judgments={
 0:('支持 2H 合计','较可靠','HSQC 显示约 5.31 ppm 的末端 CH2 氢与约 5.28 ppm 的另一含氧碳上氢重叠；不能当作单一 2H 基团。'),
 1:('1H 参考','结构支持的参照','HSQC 约 5.31 和 5.13 ppm 两个信号连到同一个约 111.98 ppm 碳；DEPT 约 111.76 ppm 为负峰，支持 CH2。取其中较孤立的 5.13 ppm 信号为 1H。'),
 2:('支持 1H','较可靠','积分约 1.04；HSQC 约 4.19 ppm 连到约 76.85 ppm 碳，DEPT 相应区为正峰。'),
 3:('倾向 2H 合计 待确认','暂定','原谱积分仅 1.85，敏感性检验约 1.63–1.87。13C/DEPT 在约 69.03 与 67.86 ppm 存在两个正相位碳峰，但 HSQC 此区分辨与逐个对应不足，不作为已确认的两个 1H 归属。'),
 4:('支持 1H','较可靠','积分约 0.95；HSQC 约 3.39 ppm 连到约 66.54 ppm 碳，DEPT 相应区为正峰。'),
 5:('支持 1H','较可靠','积分约 1.00；HSQC 在约 2.91 ppm 有相关，DEPT 44 ppm 附近相位为正；碳的逐一精确对应尚未定。'),
 6:('待定','不取整','宽峰对基线和积分边界敏感；未见足够可靠的 C H 对应，不能直接认定为一个交换氢。'),
 15:('倾向 4H 合计 待确认','暂定','HSQC 同区至少涉及约 13.68 与 32.05 ppm 两个碳，后者在 DEPT 对应负峰；存在重叠。三重峰加其他组分模型没有稳定给出 3H 与 1H 分量，因此不能报告已确认的 3+1 拆分。'),
 16:('支持 3H','较可靠','一维主峰位置约 0.719 ppm，积分约 3.00；HSQC 约 0.72 ppm 连到约 25.93 ppm 碳，DEPT 相应正峰，结合强单峰及相对面积支持 CH3。')
}
for i in range(7,15):
    judgments[i]=('待定','不取整','存在多信号重叠或已标注杂质；区域总积分不能等同于主化合物氢数。')
rows=[]
for i,r in enumerate(native['rows']):
    judgement,level,evidence=judgments[i]
    s=robust['regions'][i]
    rows.append({'region':labels[i],'low_ppm':r['low_ppm'],'high_ppm':r['high_ppm'],
        'native_integral':r['raw_native_integral'],'relative_integral':r['normalized_to_terminal_CH2_H1'],
        'method_sensitivity_min':s['minimum'],'method_sensitivity_max':s['maximum'],
        'hydrogen_count_judgment':judgement,'confidence':level,'evidence':evidence})
with (OUT/'积分到氢数核验表.tsv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter='\t')
    writer.writerow(['区域','低限_ppm','高限_ppm','Mnova原始面积积分','以5.13为1H的相对积分','方法敏感性下界','方法敏感性上界','氢数判断','可靠程度','依据'])
    for r in rows:writer.writerow(r.values())
with (OUT/'DEPT正负极值表.tsv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,delimiter='\t');writer.writerow(['DEPT自身化学位移_ppm','强度','相位正负','prominence'])
    writer.writerows([p['ppm'],p['intensity'],p['sign'],p['prominence']] for p in dept['extrema'])
(OUT/'积分到氢数核验表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

lines=['# ¹H 积分与氢数核验','',
       '**部分区域的积分和其他谱图能支持整数氢数；其余区域保留为暂定或待定，不能保证全谱逐信号的整数分配正确。**',
       '', '本次重新计算的是峰面积。此前导出的“强度”列为峰高，不能直接用于氢数换算。MestReNova 在原 Word 内嵌 ¹H 数据的副本上按 17 个区间进行 Sum 积分；原 Word 未修改。',
       '', '## 较可靠的区域','',
       '| 区域 δ ppm | MestReNova 相对积分 | 氢数判断 |', '|---|---:|---|']
for i in [0,1,2,4,5,16]:
    r=rows[i];lines.append(f"| {r['region']} | {r['relative_integral']:.3f} | {r['hydrogen_count_judgment']} |")
lines+=['','“较可靠”指积分、峰形和 HSQC/DEPT 的现有证据相互支持；仍以主化合物信号解释和给定谱数据为前提，不等于已经完成全部原子归属。5.30 ppm 的 2H 是重叠区域总数。',
        '', '## 暂定与不能取整的区域','',
        '| 区域 δ ppm | 相对积分 | 当前判断 |', '|---|---:|---|']
for i in [3,6,7,8,9,10,11,12,13,14,15]:
    r=rows[i];lines.append(f"| {r['region']} | {r['relative_integral']:.3f} | {r['hydrogen_count_judgment']} |")
lines+=['','约 4.00 ppm 暂倾向 2H，约 1.06 ppm 暂倾向 4H，均为区域合计。1.06 ppm 的 HSQC 有多个碳相关，且拆峰模型未能给出可信的 3H 与 1H 分量，不能把拆分当作确认结果。',
        '', '2.17 ppm 丙酮、2.10 ppm 乙酸、1.76 ppm 水、1.25 ppm 油及其他已标注杂质会影响积分。一处区域积分为 2.29 或 5.24，并不表示主化合物在该区域一定有 2H 或 5H。原有标注位置来自 Word 内嵌数据，未擅自把这些杂质面积计入分子。',
        '', '## 归一化依据','',
        'HSQC 中约 5.308 与 5.131 ppm 的两个信号均关联约 111.981 ppm 的碳；DEPT 在约 111.757 ppm 为负相位，结合两图支持末端 CH2。将较孤立的 5.13 ppm 信号作为一个氢的参考，而不是把最小积分自动设为 1H。',
        '', f"该参考区间为 {native['reference_region']['low_ppm']:.3f}–{native['reference_region']['high_ppm']:.3f} ppm，MestReNova 原始积分 {native['normalization_factor']:.3f}。各区相对积分为区域面积除以这个参考面积。参考栏的 1.000 是归一化定义，不是独立精密测量证明。", 
        '', '约 0.72 ppm 的孤立强信号积分为 2.996，支持甲基 3H；按这个 3H 假设改作归一化参照，尺度只改变约 0.14%。这是一项内部一致性检查，不是独立校准。',
        '', '## 正确性的边界','',
        '更换基线估计方案，并将各区积分边界同时收缩或扩展 0.01–0.02 ppm 后，重叠区域的积分明显变化。敏感性范围记录于积分敏感性分析.json 和核验图；范围表示方法选择造成的差异，**不是统计置信区间，也不覆盖所有实验误差**。',
        '', '原谱参数为 zg30、弛豫延迟 1 s、采集时间约 4.00 s。未见各信号 T1 测量记录，因此无法从这些参数证明积分是严格定量的；这不等于这张常规谱不能用于整数氢数判断。定量准确性与重复间隔、翻转角及 T1 有关，见 [Mestrelab 采集说明](https://mestrelab.com/guide/qnmr-purity-recipe-book-2-nmr-acquisition.html) 和 [脉冲角说明](https://mestrelab.com/resources/qnmr-the-best-pulse-length-for-acquisition-2.html)。',
        '', '杂质重叠需要可靠拟合或额外实验才能消除。软件也将杂质剔除作为独立的积分处理步骤，见 [Mestrelab Edited Sum 积分说明](https://support.mestrelab.com/kb/article/503-edited-sum-integration-for-qnmr/)。本次没有把不唯一的拟合结果写成确定氢数。',
        '', '分子式 C24H35NO5 的 35 个总氢包含可能的交换氢；不能把含杂质且可能漏测交换信号的所有积分硬归一化为 35H。',
        '', '## 交叉核验细节','']
for i in [0,1,2,3,4,5,15,16]:
    lines+=[f"**{labels[i]}**：{judgments[i][2]}",'']
lines+=['DEPT 与 13C 图的化学位移有小幅差别。本次仅为峰相位比对对 DEPT 轴作约 +0.135 ppm 平移，原始数据不改；邻近峰或不唯一的匹配不用于确定原子归属。此前软件默认 DEPT 候选峰列表只列正峰，本次另外从完整数值谱核对了负峰，并输出 DEPT正负极值表.tsv。',
        '', '## 查看结果','',
        '- 积分到氢数核验表.tsv：全部 17 区的数值、判断与依据。',
        '- 1H_integrated_review.mnova：保留浮点相对积分，暂定区域没有伪装为整数标签。',
        '- 积分区间核验.png：可视检查区间及参考信号。',
        '- DEPT正负相位核验.png：关键正负相位。',
        '- 1.06ppm重叠模型核验.json：拆峰的辅助结果及限制。',
        '', '所有输入来自指定 Word 或本次此前从该 Word 导出的文件；未读取工作目录的其他原有文件。']
(OUT/'积分与氢数核验说明.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
files=['积分与氢数核验说明.md','积分到氢数核验表.tsv','积分到氢数核验表.json','MestReNova_integrals.json',
       '1H_integrated_review.mnova','积分区间.json','积分敏感性分析.json','积分区间核验.png','积分区间核验.pdf',
       'DEPT正负极值表.tsv','DEPT正负峰核验.json','DEPT正负相位核验.png','1.06ppm重叠模型核验.json','1.06ppm重叠模型核验.png']
with zipfile.ZipFile(OUT/'积分与氢数核验结果.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in files:
        f=OUT/name
        if not f.exists():raise FileNotFoundError(f)
        z.write(f,name)
print(json.dumps({'output':str(OUT),'regions':len(rows),'source_word_unchanged':True},ensure_ascii=False))
