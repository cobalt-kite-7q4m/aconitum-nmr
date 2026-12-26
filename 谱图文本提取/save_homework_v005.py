from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v004'
OUT = BASE / 'v005'
assert not OUT.exists(), 'Create a new version instead of overwriting.'
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')
text = (PREVIOUS / '解谱作业第一部分和第二部分_v004.md').read_text(encoding='utf-8')
edits = {
    '原题展示的碳谱最高到约 180 ppm，本稿按题面显示的范围整理碳信号。仅凭这张图，不能判断 180 ppm 以外有没有信号。后续确定不饱和键数和环数时，需要先核对样品碳信号与分子式中的二十四个碳是否对应，并检查重叠峰和较弱峰会怎样影响这项核对。':
    '题目中的碳谱最高显示到约 180 ppm。本题要求根据所给谱图完成结构解析，因此分析采用题目信息完整这一前提：会影响结构判断的关键谱学信息已在题面中给出。题目还明确标出了乙酸、丙酮和油等杂质，有助于辨认样品本身的信号。在这一前提下，可以排除另有酮或醛羰基位于题图显示范围之外的情况。图内约 171.61 ppm 的羰基怎样连接，则继续由它与甲基及含氧氢的相关来判断。',
    '经过前两部分，谱图中的峰位和相关点已经组成了几组可用于构造结构的局部单元。末端 C=CH2 和乙酸酯羰基各贡献一个不饱和度，乙酸酯占用两个氧，乙基和乙酰基合计包含四个碳。下一步将把这些片段与二十四个碳、一个氮、五个氧和 DBE = 8 一起核对，再由碳氢类型、剩余不饱和度及片段连接逐步确定骨架和环数。':
    '经过前两部分，谱图中的峰位和相关点已经组成了几组可用于构造结构的局部单元。末端 C=CH2 和乙酸酯羰基各贡献一个不饱和度，乙酸酯占用两个氧，乙基和乙酰基合计包含四个碳。图内整理出的二十四组主碳信号与分子式的碳数吻合，其中 A 对应乙酸酯羰基，B、C 对应末端亚甲基的两个烯碳，其余主碳信号处于脂肪碳区域。结合题目信息完整的前提和这些碳的类型，本题的不饱和键可以归结为一个 C=O 和一个 C=C。\n\n分子式给出的 DBE 为 8，这两个双键各占一个，剩余六个不饱和度由环贡献，因此分子具有六个独立环，即 8 = 1（C=O）+ 1（C=C）+ 6（独立环）。这一步把局部片段推进到了整体结构的限制条件。下一步可以在这些条件下核对骨架碳数、其余三个氧的形式以及氮的连接，再利用 COSY、HSQC 和 HMBC 逐步确定六环骨架的具体连接。',
}
for old, new in edits.items():
    assert old in text, old
    text = text.replace(old, new)
text = text.replace((PREVIOUS / '配图').as_posix() + '/', (OUT / '配图').as_posix() + '/')
assert not any(value in text for value in ['218', '不能判断 180 ppm 以外', '补查图面', '补画了'])
with (OUT / '解谱作业第一部分和第二部分_v005.md').open('x', encoding='utf-8') as file:
    file.write(text)

converter = (ROOT / '谱图文本提取' / 'build_homework_pdf.py').read_text(encoding='utf-8')
converter = converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v005'")
converter = converter.replace('解谱作业第一部分和第二部分.md', '解谱作业第一部分和第二部分_v005.md').replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v005.pdf').replace('解谱作业前两部分_图文稿.zip', '解谱作业前两部分_图文稿_v005.zip')
converter = converter.replace("shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')", '')
converter = converter.replace("MD.write_text(text,encoding='utf-8')", '')
converter = converter.replace('    return value\n', '    value=value.replace("<sub>","<font size=8><sub>").replace("</sub>","</sub></font>")\n    return value\n')
exec(compile(converter, 'typeset_v005', 'exec'))
after = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before == after
(OUT / '版本记录.json').write_text(json.dumps({
    'version': 'v005', 'previous_version': 'v004', 'previous_files_unchanged': True,
    'changes': edits,
    'reasoning_source': '新建文件夹/乌头生物碱_C24H35NO5_检索与解谱记录.md, lines 1195–1203: 题目完备性。',
    'reasoning_premise': 'This assigned structure-elucidation problem supplies the essential evidence needed to solve it; apply this explicitly stated premise rather than inventing an unshown essential carbonyl.',
    'scope': 'Use the displayed assignment spectra. No additional high-shift data or known-answer assignments are premises.',
    'previous_version_sha256': before,
}, ensure_ascii=False, indent=2), encoding='utf-8')
render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v005'").replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v005.pdf')
exec(compile(render, 'render_v005', 'exec'))
print('v004 preserved. v005 created and rendered for visual review.')
