from pathlib import Path
import hashlib, json, re, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v007'
OUT = BASE / 'v008'
assert not OUT.exists(), 'Create a new version instead of overwriting.'
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')

first = (PREVIOUS / '解谱作业第一部分和第二部分_v007.md').read_text(encoding='utf-8')
first = first.replace((PREVIOUS / '配图').as_posix() + '/', (OUT / '配图').as_posix() + '/')
old_intro = first.split('\n\n')[1]
new_intro = '题目中的未知物来自乌头属植物，分子式为 C24H35NO5。我们从分子式和一维谱入手，先整理碳信号与氢信号，再把不同实验中的对应关系联系起来。分析由此逐步展开：碳氢对应和积分首先确定了末端亚甲基、乙酸酯与 N-乙基，元素计数给出了三个羟基和六个独立环；随后，COSY 氢链、HMBC 相关与价态约束共同完成骨架连接，NOESY 再确定取代基的相对朝向。下面按照这一分析历程展开。'
first = first.replace(old_intro, new_intro, 1)
continuation = (ROOT / '谱图文本提取' / 'homework_continuation_v008.md').read_text(encoding='utf-8')
for source, target in [('L–N–I', '[L]–氮–[I]'), ('L–N–H', '[L]–氮–[H]'), ('I–N–H', '[I]–氮–[H]')]:
    continuation = continuation.replace(source, target)
chains = sorted(set(re.findall(r'(?<![A-Za-z0-9])(?:[A-X]–){1,}[A-X](?![A-Za-z0-9])', continuation)), key=len, reverse=True)
for chain in chains:
    if chain == 'C–N–C':
        continue
    continuation = continuation.replace(chain, '–'.join(f'[{c}]' for c in chain.split('–')))
# H-C-N-C is a path of elements rather than a path of anonymous carbon labels.
continuation = continuation.replace('[H]–[C]–[N]–[C]', 'H–C–N–C')
continuation = continuation.replace('[O]–[H]', 'O–H')
continuation = continuation.replace('由此得到 M、J 的连接分工，而不是把一组宽的相关重复分配给多个独立碳。', '由此得到 M、J 的连接分工，每组区域相关都参与整套连接的核对。')
continuation = continuation.replace('@FIG@', (OUT / '配图').as_posix())
whole = first.rstrip() + '\n\n' + continuation
assert '@FIG@' not in whole
with (OUT / '解谱作业_完整正推稿_v008.md').open('x', encoding='utf-8') as file:
    file.write(whole)

figure_file = ROOT / '谱图文本提取' / 'prepare_continuation_figures_v008.py'
exec(compile(figure_file.read_text(encoding='utf-8'), str(figure_file), 'exec'), {'__file__': str(figure_file)})

converter = (ROOT / '谱图文本提取' / 'build_homework_pdf.py').read_text(encoding='utf-8')
converter = converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v008'")
converter = converter.replace('解谱作业第一部分和第二部分.md', '解谱作业_完整正推稿_v008.md').replace('解谱作业第一部分和第二部分.pdf', '解谱作业_完整正推稿_v008.pdf').replace('解谱作业前两部分_图文稿.zip', '解谱作业_完整图文稿_v008.zip')
converter = converter.replace("shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')", '')
converter = converter.replace("MD.write_text(text,encoding='utf-8')", '')
converter = converter.replace("('C24','C<sub>24</sub>')", "('C24','C<sub>24</sub>'),('C20','C<sub>20</sub>')")
converter = converter.replace('    return value\n', '    value=value.replace("<sub>","<font size=8><sub>").replace("</sub>","</sub></font>")\n    return value\n')
converter = converter.replace('from pypdf import PdfReader', '''from pypdf import PdfReader
from reportlab.lib import textsplit as cjk_split
import reportlab.platypus.paragraph as cjk_paragraph
cjk_split.ALL_CANNOT_START += '，；：！？％”’'
cjk_paragraph.ALL_CANNOT_START += '，；：！？％”’'
''')
converter = converter.replace("n=len(rows[0]);widths=[36,58,86,99,WIDTH-279] if n==5 else [105,65,WIDTH-170]", """n=len(rows[0])
        if n==4:
            widths=[80,265,75,WIDTH-420]
        elif n==5 and rows[0][0]=='编号与碳标签':
            widths=[64,49,50,198,WIDTH-361]
        elif n==5:
            widths=[36,58,86,99,WIDTH-279]
        elif rows[0][0]=='核对项目':
            widths=[88,201,WIDTH-289]
        else:
            widths=[105,65,WIDTH-170]""")
converter = converter.replace("title='乌头属生物碱的谱图解析 第一部分和第二部分'", "title='乌头属生物碱的谱图解析 完整正推稿'")
converter = converter.replace('range(1,11)', 'range(1,23)').replace('len(image_refs)==10', 'len(image_refs)==22').replace('table_count==2', 'table_count==5')
converter = converter.replace("assert not any(s in alltext for s in ['Pendulumine','Table 1','H17','H1：'])", "assert all(s in alltext for s in ['第三部分','第四部分','第五部分','第六部分','第七部分','Pendulumine H'])")
exec(compile(converter, 'typeset_v008', 'exec'))

after = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before == after
with (OUT / '版本记录.json').open('x', encoding='utf-8') as file:
    json.dump({
        'version': 'v008', 'previous_version': 'v007', 'previous_files_unchanged': True,
        'changes': ['Added parts 3–7, twelve scientific figures, the full carbon/proton assignment table and whole-molecule validation.', 'Updated the introductory paragraph to describe the complete analysis.', 'Preserved the previous first two parts, images and numerical tables.'],
        'previous_version_sha256': before,
    }, file, ensure_ascii=False, indent=2)

render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v008'").replace('解谱作业第一部分和第二部分.pdf', '解谱作业_完整正推稿_v008.pdf')
exec(compile(render, 'render_v008', 'exec'))
print('v007 preserved. Complete v008 created and rendered for visual review.')
