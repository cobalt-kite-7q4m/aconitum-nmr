from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v006'
OUT = BASE / 'v007'
assert not OUT.exists(), 'Create a new version instead of overwriting.'
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')
text = (PREVIOUS / '解谱作业第一部分和第二部分_v006.md').read_text(encoding='utf-8')
text = text.replace((PREVIOUS / '配图').as_posix() + '/', (OUT / '配图').as_posix() + '/')
with (OUT / '解谱作业第一部分和第二部分_v007.md').open('x', encoding='utf-8') as file:
    file.write(text)

converter = (ROOT / '谱图文本提取' / 'build_homework_pdf.py').read_text(encoding='utf-8')
converter = converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v007'")
converter = converter.replace('解谱作业第一部分和第二部分.md', '解谱作业第一部分和第二部分_v007.md').replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v007.pdf').replace('解谱作业前两部分_图文稿.zip', '解谱作业前两部分_图文稿_v007.zip')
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
exec(compile(converter, 'typeset_v007', 'exec'))
after = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before == after
(OUT / '版本记录.json').write_text(json.dumps({
    'version': 'v007', 'previous_version': 'v006', 'previous_files_unchanged': True,
    'changes': ['Added full-width Chinese closing punctuation to the in-memory line-breaking rules.', 'Preserved the v006 narrative text, scientific figures, shifts, integration values, and reasoning.'],
    'narrative_revision': 'v006',
    'previous_version_sha256': before,
}, ensure_ascii=False, indent=2), encoding='utf-8')
render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v007'").replace('解谱作业第一部分和第二部分.pdf', '解谱作业第一部分和第二部分_v007.pdf')
exec(compile(render, 'render_v007', 'exec'))
print('v006 preserved. v007 created and rendered for visual review.')
