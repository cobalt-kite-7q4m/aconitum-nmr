from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v003'
OUT = BASE / 'v004'
assert not OUT.exists(), 'Create a new version instead of overwriting.'
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')

text = (PREVIOUS / '解谱作业第一部分和第二部分_v003.md').read_text(encoding='utf-8')
edits = {
    '题目内嵌的处理后数值谱可以用来放大这些细节。13C 图面显示到约 180 ppm，而数值谱实际覆盖至约 218.45 ppm。补查 180–218 ppm 区域后，该区主要表现为背景起伏。后续判断羰基类型时，可以将这一观察、实际覆盖范围和主要碳信号清单一起考虑。这样，讨论依据的是已核查的谱图范围及碳数，而不是图面截取方式本身。':
    '原题展示的碳谱最高到约 180 ppm，本稿按题面显示的范围整理碳信号。仅凭这张图，不能判断 180 ppm 以外有没有信号。后续确定不饱和键数和环数时，需要先核对样品碳信号与分子式中的二十四个碳是否对应，并检查重叠峰和较弱峰会怎样影响这项核对。',
    '一维氢谱 碳谱 DEPT 和高位移区的数值谱': '一维氢谱 碳谱和DEPT',
    '图2把 1H、13C 和 DEPT-135 放在一起比较，并补画了 180–218 ppm 的碳谱。碳谱总览采用适合观察样品峰的纵轴范围，溶剂强峰的完整高度超出了这个范围。':
    '图2把 1H、13C 和 DEPT-135 放在一起比较，各图的横轴范围按原题展示的区域选取。碳谱总览采用适合观察样品峰的纵轴范围，溶剂强峰的完整高度超出了这个范围。',
    'DEPT-135 的负相位用于识别 CH2，正相位则需要进一步区分 CH 和 CH3。对于在 DEPT 和 HSQC 中均缺少明确对应的主碳峰，可以先记录为不带氢的候选，并结合碳谱峰、信号质量和其他相关检查。碳的化学位移有助于判断环境，具体碳氢类型仍以这些对应关系为依据。':
    'DEPT-135 的负相位用于识别 CH2，正相位则需要进一步区分 CH 和 CH3。判断对应关系时，先确认该碳是否位于相应谱图的显示范围内。对于位于 DEPT 和 HSQC 图示范围内、在两张谱中均缺少明确对应的主碳峰，可以先记录为不带氢的候选，再结合信号质量和其他相关检查。A、B 位于 DEPT 原图的显示范围外，A 也位于 HSQC 原图碳轴的显示范围外；这几处应记录为图示范围外，碳类型留待化学位移和片段归属共同判断。',
    '| A | 171.61 | 未见对应主峰 | 未见直接对应 | 羰基候选，不带氢。 |':
    '| A | 171.61 | 图示范围外 | 图示范围外 | 羰基候选，类型由后面的片段归属判断。 |',
    '| B | 153.99 | 未见对应主峰 | 未见直接对应 | 不带氢的不饱和碳候选。 |':
    '| B | 153.99 | 图示范围外 | 图示区未见明确对应 | 取代烯碳候选，结合末端亚甲基片段判断。 |',
    '先考虑 B、C 两个不饱和碳。B 的化学位移约为 153.99 ppm，表现为一个不带氢的不饱和碳候选；C 约为 111.95 ppm，在 DEPT 中为负相位，在 HSQC 中分别关联约 5.31 和 5.13 ppm 的两个氢。':
    '先考虑 B、C 两个不饱和碳。B 的化学位移约为 153.99 ppm，位于烯碳区域；C 约为 111.95 ppm，在 DEPT 中为负相位，在 HSQC 中分别关联约 5.31 和 5.13 ppm 的两个氢。',
}
for old, new in edits.items():
    assert old in text, old
    text = text.replace(old, new)
text = text.replace((PREVIOUS / '配图').as_posix() + '/', (OUT / '配图').as_posix() + '/')
assert not any(value in text for value in ['218', '补查图面', '补画了'])
with (OUT / '解谱作业第一部分和第二部分_v004.md').open('x', encoding='utf-8') as file:
    file.write(text)

# Reuse only the one-dimensional plot helpers; save solely into the new version.
figure_source = (ROOT / '谱图文本提取' / 'prepare_homework_figures.py').read_text(encoding='utf-8')
figure_source = figure_source.split('fig,axes=plt.subplots(4,1', 1)[0]
figure_source = figure_source.replace("OUT=ROOT.parent/'解谱作业_正推稿'", "OUT=ROOT.parent/'解谱作业_正推稿'/'v004'")
plot_namespace = {'__file__': str(ROOT / '谱图文本提取' / 'prepare_homework_figures.py')}
exec(compile(figure_source, 'figure_helpers_v004', 'exec'), plot_namespace)
exec(compile("""
fig,axes=plt.subplots(3,1,figsize=(11.4,7.4),constrained_layout=True)
line(axes[0],'01_1H',-.15,7.55,'题目中的 1H 谱',1e6)
for pos,label in [(7.26,'CHCl3'),(2.135,'丙酮与乙酸'),(1.76,'水'),(1.25,'油')]:
    axes[0].axvline(pos,ls=':',color='#666',lw=.7)
    axes[0].text(pos,.90,label,transform=axes[0].get_xaxis_transform(),rotation=90,ha='right',va='top',fontsize=8)
line(axes[1],'02_13C',0,180,'13C 谱：按原题展示范围整理',1e4)
axes[1].set_ylim(-.5,3.5)
axes[1].text(77.2,3.15,'溶剂强峰超出纵轴范围',ha='center',fontsize=9)
line(axes[2],'03_DEPT135',13,115,'DEPT-135：原图所示的正负相位',1e3)
axes[2].set_ylim(-3.8,4.5)
save(fig,'图02_一维谱总览.png')
""", 'figure_v004', 'exec'), plot_namespace)

converter = (ROOT / '谱图文本提取' / 'build_homework_pdf.py').read_text(encoding='utf-8')
converter = converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v004'")
converter = converter.replace('解谱作业第一部分和第二部分.md', '解谱作业第一部分和第二部分_v004.md').replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v004.pdf').replace('解谱作业前两部分_图文稿.zip', '解谱作业前两部分_图文稿_v004.zip')
converter = converter.replace("shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')", '')
converter = converter.replace("MD.write_text(text,encoding='utf-8')", '')
converter = converter.replace('    return value\n', '    value=value.replace("<sub>","<font size=8><sub>").replace("</sub>","</sub></font>")\n    return value\n')
exec(compile(converter, 'typeset_v004', 'exec'))

after = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before == after
(OUT / '版本记录.json').write_text(json.dumps({
    'version': 'v004', 'previous_version': 'v003', 'previous_files_unchanged': True,
    'changes': edits, 'figure_change': 'Figure 2 now shows three panels confined to the displayed Word ranges; no additional high-shift segment is used as evidence.',
    'previous_version_sha256': before,
}, ensure_ascii=False, indent=2), encoding='utf-8')

render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v004'").replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v004.pdf')
exec(compile(render, 'render_v004', 'exec'))
print('Previous version preserved. v004 created and rendered for visual review.')
