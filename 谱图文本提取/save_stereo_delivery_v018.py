from pathlib import Path
import re, json, shutil, hashlib

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v017'
OUT = BASE / 'v018'
assert not OUT.exists()
files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
text = (PREVIOUS / '解谱作业_立体核验与作图优化稿_v017.md').read_text(encoding='utf-8')
text = text.replace((PREVIOUS / '配图').as_posix(), (OUT / '配图').as_posix())
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')
shutil.copytree(PREVIOUS / '矢量原图', OUT / '矢量原图')
md = OUT / '解谱作业_立体核验与作图优化稿_v018.md'
with md.open('x', encoding='utf-8') as f:
    f.write(text)

writer = (ROOT / '谱图文本提取' / 'save_stereo_delivery_v017.py').read_text(encoding='utf-8')
start = writer.index("writer = (ROOT / '谱图文本提取' / 'save_stereo_delivery_v016.py')")
end = writer.index("exec(compile(converter, 'typeset_v017', 'exec'))", start)
setup = writer[start:end].replace('v017', 'v018')
exec(compile(setup, 'converter_setup_v018', 'exec'))
legacy_source = 'Task spectra and classroom workflow provide the presented evidence. The already known answer was used privately to check the final assignment; no named scaffold or answer reference is used as a premise in this revision.'
assert legacy_source in converter
converter = converter.replace(legacy_source,
    'Task spectra and classroom workflow support the planar assembly and numerical assignments. The already known answer is recorded in the private audit. Authorized literature comparison is explicitly used after planar assembly for spatial criteria, the C13-alpha full model and drawing style; it is not new experimental proof.')
exec(compile(converter, 'typeset_v018', 'exec'))
assert before == {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
record = {
    'version': 'v018', 'previous_version': 'v017', 'analysis_baseline': 'v014',
    'previous_files_unchanged': True, 'all_original_final_numerical_cells_preserved': True,
    'figures': 30, 'tables': 7, 'editable_SVG_figures': 6,
    'changes': ['Updated the inherited internal source metadata to explicitly include the authorized post-assembly literature comparison. The public text, drawings and reviewed layout are unchanged from v017.'],
    'previous_version_sha256': before,
}
with (OUT / '版本记录.json').open('x', encoding='utf-8') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
private = ROOT / '谱图文本提取' / '内部复核记录' / 'v018'
private.mkdir()
review = (private.parent / 'v017' / '立体核验及作图说明_v017.md').read_text(encoding='utf-8')
review = review.replace('# v017 内部复核：', '# v018 内部复核：', 1)
review += '\n\nv018 的排版来源记录已同步明确文献的实际用途；正文、图式与 v017 相同。C13 的独立唯一归属仍未获得，完整模型的文献支持已在正文标注。\n'
with (private / '立体核验及作图说明_v018.md').open('x', encoding='utf-8') as f:
    f.write(review)
render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v018'")
render = render.replace('解谱作业第一部分和第二部分.pdf', '解谱作业_立体核验与作图优化稿_v018.pdf')
exec(compile(render, 'render_v018', 'exec'))
print('Previous saves preserved; v018 final rendering complete.')
