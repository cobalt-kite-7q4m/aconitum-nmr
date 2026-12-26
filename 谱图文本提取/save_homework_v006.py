from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v005'
OUT = BASE / 'v006'
assert not OUT.exists(), 'Create a new version instead of overwriting.'
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
old_text = (PREVIOUS / '解谱作业第一部分和第二部分_v005.md').read_text(encoding='utf-8')
new_text = (ROOT / '谱图文本提取' / 'homework_v006_draft.md').read_text(encoding='utf-8')

def tables(value):
    result, current = [], []
    for line in value.splitlines() + ['']:
        if line.startswith('|'):
            current.append([cell.strip() for cell in line.strip('|').split('|')])
        elif current:
            result.append(current)
            current = []
    return result

old_tables, new_tables = tables(old_text), tables(new_text)
assert len(old_tables) == len(new_tables) == 2
assert [(row[0], row[1]) for row in old_tables[0][2:]] == [(row[0], row[1]) for row in new_tables[0][2:]]
assert [(row[0], row[1]) for row in old_tables[1][2:]] == [(row[0], row[1]) for row in new_tables[1][2:]]
assert all(term not in new_text for term in ['218', '尚待', '尚未', '暂未', '需要结合', '优先归为'])
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')
new_text = new_text.replace('@FIG@', (OUT / '配图').as_posix())
with (OUT / '解谱作业第一部分和第二部分_v006.md').open('x', encoding='utf-8') as file:
    file.write(new_text)

# Regenerate scientific figure panels from the exported spectra with descriptive labels.
figure_source = (ROOT / '谱图文本提取' / 'prepare_homework_figures.py').read_text(encoding='utf-8')
prefix = figure_source.split('fig,axes=plt.subplots(4,1', 1)[0]
prefix = prefix.replace("OUT=ROOT.parent/'解谱作业_正推稿'", "OUT=ROOT.parent/'解谱作业_正推稿'/'v006'")
plot_namespace = {'__file__': str(ROOT / '谱图文本提取' / 'prepare_homework_figures.py')}
exec(compile(prefix, 'figure_helpers_v006', 'exec'), plot_namespace)
blocks = [
    ('fig,axes=plt.subplots(1,3,figsize=(11.3,3.5)', 'fig,axes=plt.subplots(1,2,figsize=(11.3,3.8)'),
    ('fig,axes=plt.subplots(1,2,figsize=(11.3,4.5)', 'fig,axes=plt.subplots(1,2,figsize=(11.3,4.2)'),
    ('fig,axes=plt.subplots(1,2,figsize=(11.3,4.2)', 'fig,axes=plt.subplots(2,2,figsize=(11.3,7.4)'),
    ('fig,axes=plt.subplots(1,3,figsize=(11.3,3.3)', 'checks={}'),
]
figure_labels = {
    'HSQC 尚不能分开两个碳': 'HSQC 中的合并碳氢相关',
    '4.00 ppm 的两个碳相关尚未分开': '4.00 ppm 的合并碳氢相关',
    'HMBC 中需核查的一键耦合残留': 'HMBC 中的一键耦合残留形状',
    'NOESY 中的不同相位需要分别核查': 'NOESY 中的正负相位相关',
    'N-乙基的工作归属': 'N-乙基',
    '>C=CH2': '>C=CH$_2$',
    'CH—O—C(=O)—CH3': 'CH—O—C(=O)—CH$_3$',
    'N—CH2—CH3': 'N—CH$_2$—CH$_3$',
    '取代端不带氢；末端碳带两个氢。': '末端烯碳带两个氢，另一烯碳为取代端。',
    '乙基自旋系统与含氮 CH2 环境相符。': '乙基的 CH2 处于胺氮邻近的化学环境。',
}
for start, end in blocks:
    block = start + figure_source.split(start, 1)[1].split(end, 1)[0]
    for old, new in figure_labels.items():
        block = block.replace(old, new)
    exec(compile(block, 'figure_panels_v006', 'exec'), plot_namespace)

converter = (ROOT / '谱图文本提取' / 'build_homework_pdf.py').read_text(encoding='utf-8')
converter = converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v006'")
converter = converter.replace('解谱作业第一部分和第二部分.md', '解谱作业第一部分和第二部分_v006.md').replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v006.pdf').replace('解谱作业前两部分_图文稿.zip', '解谱作业前两部分_图文稿_v006.zip')
converter = converter.replace("shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')", '')
converter = converter.replace("MD.write_text(text,encoding='utf-8')", '')
converter = converter.replace("('C24','C<sub>24</sub>')", "('C24','C<sub>24</sub>'),('C20','C<sub>20</sub>')")
converter = converter.replace('    return value\n', '    value=value.replace("<sub>","<font size=8><sub>").replace("</sub>","</sub></font>")\n    return value\n')
exec(compile(converter, 'typeset_v006', 'exec'))
after = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before == after
(OUT / '版本记录.json').write_text(json.dumps({
    'version': 'v006', 'previous_version': 'v005', 'previous_files_unchanged': True,
    'changes': [
        'Rewrote both parts as the actual sequence of spectral analysis, using 我们 for decisions and observations.',
        'Moved coordinate matching and analysis methods to the beginning.',
        'Stated fragment assignments and the six independent rings directly, with their supporting evidence.',
        'Described overlap and recorded region areas as observations rather than repeated expressions of doubt.',
        'Updated figure labels from instructions and provisional wording to descriptions of the observed results.',
    ],
    'carbon_labels_and_shifts_preserved': True,
    'integration_ranges_and_areas_preserved': True,
    'source_boundary': 'Displayed assignment spectra; explicit completeness premise. No unshown high-shift segment or known identity used as a premise.',
    'previous_version_sha256': before,
}, ensure_ascii=False, indent=2), encoding='utf-8')
render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v006'").replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v006.pdf')
exec(compile(render, 'render_v006', 'exec'))
print('v005 preserved. v006 created and rendered for review.')
