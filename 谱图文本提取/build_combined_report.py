from pathlib import Path
import csv, hashlib, json, re, shutil, zipfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT / '综合个数分析'
PREVIOUS = ROOT / '氢数积分核验'
REPORT = OUT / '氢数与裂分综合解析.md'

manifest = json.loads((ROOT / 'Word内嵌数据清单.json').read_text(encoding='utf-8'))
source = ROOT.parent / manifest['source']
current_hash = hashlib.sha256(source.read_bytes()).hexdigest()
assert current_hash == manifest['source_sha256'], 'Source Word changed; investigate before delivery.'

fields = ['signal', 'notation', 'count', 'count_status', 'multiplicity_status', 'evidence', 'overlap_note']
rows = [
    ['5.31', '5.31（br s，1H；细裂分未定）', 1, '较可靠：积分合区加二维结构支持', '宽单峰外观，细裂分未定', '与5.13共同关联约112的负相位CH2碳；与5.27所在区总积分1.993', '与5.27重叠，区域2H不是此信号单独2H'],
    ['5.27', '5.27（app dd，1H）', 1, '较可靠：积分合区加二维结构支持', '表观dd，未宣称完整耦合已解析', '四条主要线，HSQC指向约75.24；与5.31所在区总积分1.993', '与5.31重叠'],
    ['5.13', '5.13（br s，1H；细裂分未定）', 1, '结构支持的积分参照', '宽单峰带肩峰，细裂分未定', '与5.31共同关联约112的负相位CH2碳；按其中一个氢设为1.000', '1.000为归一化定义'],
    ['4.18', '4.18（app d，1H）', 1, '较可靠', '表观d', '积分1.036，HSQC指向约76.85，DEPT对应正相位', '未解析所有细裂分'],
    ['3.37', '3.37（app s，1H）', 1, '较可靠', '表观s', '积分0.951，HSQC指向约66.54，DEPT对应正相位', '单峰不自动等于3H'],
    ['2.90', '2.90（m，1H）', 1, '较可靠', '复杂多重峰，保守记m', '积分1.003，HSQC在44ppm碳区有相关', '44ppm近邻碳逐一对应未定'],
    ['0.72', '0.72（s，3H）', 3, '较可靠', 's', '积分2.996，HSQC指向25.93，DEPT正相位', '一维主峰0.719，按两位小数写0.72'],
    ['约4.00重叠区', '4.02–3.97（m，约2H；暂定）', 2, '暂定区域合计', '重叠m', '宽区积分1.855，方法敏感性1.63–1.87；69.03/67.86两个正相位候选碳', '未分别确认两个1H；宽积分区为3.935–4.070'],
    ['2.05', '2.05（s，3H；乙酰甲基候选）', 3, '甲基结构归属较强，净积分未独立确认', 's', 'HSQC约2.06→C22.06；HMBC约2.06及5.28→C171.59', '2.00–2.13全区5.237含其他氢与乙酸，不能当净甲基面积'],
    ['1.05', '1.05（app t，3H；暂定、重叠）', 3, '甲基候选，净面积未确认', '表观t', '三条主线近等间距；HSQC有C13.68相关', '0.985–1.135整区4.163；3+1独立拆分不稳定'],
    ['约1.03', '约1.03（m，1H；CH2氢候选）', 1, '暂定结构候选，独立积分未确认', '重叠m，独立裂分未定', 'HSQC约1.035及1.903→C32.05，负相位及COSY支持CH2一对', '与1.05甲基重叠，勿重复计算同一区域'],
    ['2.76', '2.76（br s，氢数未定）', None, '未定，不取整', '宽信号外观', '相对面积0.955，基线敏感，缺少可靠直接C-H对应', 'OH/NH仅为可能解释，未确认'],
]
signals = [dict(zip(fields, row)) for row in rows]
assert sum(r['count'] for r in signals[:7]) == 9
(OUT / '氢数与裂分标注表.json').write_text(json.dumps(signals, ensure_ascii=False, indent=2), encoding='utf-8')
headers = ['信号δH_ppm', '建议标注', '氢数_空白表示未定', '氢数支持程度', '裂分支持程度', '依据', '重叠与计数限制']
with (OUT / '氢数与裂分标注表.tsv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f, delimiter='\t')
    writer.writerow(headers)
    for row in rows:
        writer.writerow(row)

shutil.copy2(PREVIOUS / '1H_integrated_review.mnova', OUT / '1H_integrated_review.mnova')
shutil.copy2(PREVIOUS / '积分到氢数核验表.tsv', OUT / '全部分区积分核验表.tsv')

# The app copy uses absolute image paths; the archive copy remains portable.
report_text = REPORT.read_text(encoding='utf-8')
image_names = ['单峰与氢数示例.png', '二维相关示例.png', '主要信号裂分图.png']
for name in image_names:
    report_text = re.sub(r'(!\[[^\]]*\]\()[^\n)]*' + re.escape(name) + r'(\))',
                         lambda m: m.group(1) + (OUT / name).as_posix() + m.group(2), report_text)
REPORT.write_text(report_text, encoding='utf-8')
portable_report = report_text
for name in image_names:
    portable_report = portable_report.replace((OUT / name).as_posix(), name)

bundle_names = ['氢数与裂分综合解析.md', '氢数与裂分标注表.tsv', '氢数与裂分标注表.json',
                '综合核验数据.json', *image_names, '1H_integrated_review.mnova', '全部分区积分核验表.tsv']
result_manifest = {
    'source_word': manifest['source'],
    'source_sha256': current_hash,
    'source_word_unchanged': True,
    'major_signal_count_sum': 9,
    'complete_35H_assignment': False,
    'file_scope': 'Only the designated Word and outputs derived from it; no other original workspace files.',
    'note': 'Do not sum regional totals with overlapping component assignments. Tentative counts must retain their labels.',
    'files': {name: {'size': (OUT / name).stat().st_size,
                     'sha256_app_copy': hashlib.sha256((OUT / name).read_bytes()).hexdigest()} for name in bundle_names},
}
(OUT / '结果来源与校验.json').write_text(json.dumps(result_manifest, ensure_ascii=False, indent=2), encoding='utf-8')
archive = OUT / '氢数与裂分综合解析_完整包.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('氢数与裂分综合解析.md', portable_report)
    for name in bundle_names[1:] + ['结果来源与校验.json']:
        z.write(OUT / name, name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == 10

print(json.dumps({'report': str(REPORT), 'report_characters': len(report_text),
                  'signal_rows': len(rows), 'confirmed_major_H_sum': 9,
                  'source_unchanged': True, 'archive_bytes': archive.stat().st_size,
                  'archive_CRC_check': 'passed'}, ensure_ascii=False, indent=2))
