from pathlib import Path
import re, json, shutil, hashlib

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v016'
OUT = BASE / 'v017'
assert not OUT.exists()
files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
old = (PREVIOUS / '解谱作业_立体核验与作图优化稿_v016.md').read_text(encoding='utf-8')
text = old

replacements = [
    (
        'H9 已经由 H1、H5 和 C18 甲基构成的空间邻域归到 β 侧。在刚性含氧环中，较大的 H9–H11 邻位耦合支持两者在该环中呈反式关系，将 H11 安排到 α 侧、C11–OH 安排到 β 侧。这个安排同时解释合并含氧氢区与 H20 的空间联系。C11 的取向由邻位耦合、已建立的 H9 朝向和空间邻域联合归属，证据也由此从合并 NOE 区域延伸到了另一组较孤立的氢。',
        'H9 已由 H1、H5 和 C18 甲基的空间邻域归到 β 侧。较大的 H9–H11 邻位耦合支持两者在刚性含氧环中呈反式关系，因此将 H11 归为 α 向、C11–OH 归为 β 向。这个安排也解释合并含氧区与 H20 的空间联系，使 C11 的方向由邻位耦合、H9 的已定朝向和空间邻域共同支持。'
    ),
    (
        '我们进一步比较了这两组含氧氢的峰形，并将不同 OH 取向放入同一连接图建立空间模型。HSQC 支持两个近邻含氧碳的共同信号，但改变合理的峰形假设后，NOESY 中两组氢的分配仍会变化。空间模型也显示，末端烯氢在某些构象中能够接近 H11。因此，合并区对烯氢的一条联系需要由整组空间关系解释，C13 的朝向在独立题谱归属中继续保留未定。',
        '我们将含氧氢的峰形与空间模型继续对照。HSQC 支持两个近邻含氧碳的共同信号，NOESY 的双组分恢复仍依赖峰形假设；某些构象中的 H11 也能接近烯氢。因此，区域 NOE 由整组空间关系解释，C13 的独立取向保留未定。'
    ),
]
for a, b in replacements:
    assert text.count(a) == 1
    text = text.replace(a, b, 1)
text = text.replace((PREVIOUS / '配图').as_posix(), (OUT / '配图').as_posix())
OUT.mkdir()
shutil.copytree(PREVIOUS / '配图', OUT / '配图')
shutil.copytree(PREVIOUS / '矢量原图', OUT / '矢量原图')
md = OUT / '解谱作业_立体核验与作图优化稿_v017.md'
with md.open('x', encoding='utf-8') as f:
    f.write(text)

writer = (ROOT / '谱图文本提取' / 'save_stereo_delivery_v016.py').read_text(encoding='utf-8')
start = writer.index("writer=(ROOT/'谱图文本提取'/'finish_stereo_revision_v015.py')")
end = writer.index("exec(compile(converter,'typeset_v016','exec'))", start)
setup = writer[start:end].replace("/'v016'", " / 'v017'")
setup = setup.replace('解谱作业_立体核验与作图优化稿_v016.pdf', '解谱作业_立体核验与作图优化稿_v017.pdf')
setup = setup.replace('解谱作业_立体核验与作图优化图文包_v016.zip', '解谱作业_立体核验与作图优化图文包_v017.zip')
exec(compile(setup, 'converter_setup_v017', 'exec'))
converter = converter.replace(
    'Task spectra and classroom workflow only; published answer assignments are not used as premises.',
    'The planar assembly and numerical assignments use task spectra and classroom workflow. Literature is explicitly used after planar assembly for stereochemical comparison, the C13-alpha full model and drawing style; it is not new experimental proof.'
)
exec(compile(converter, 'typeset_v017', 'exec'))

assert before == {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
baseline = BASE / 'v014'
old14 = (baseline / '解谱作业_评议加固定稿_v014.md').read_text(encoding='utf-8')

def rows(t):
    return {line.split('|')[1].strip(): [x.strip() for x in line.split('|')[2:5]]
            for line in t.splitlines() if re.match(r'^\| C\d+（', line)}

assert rows(old14) == rows(text)
record = {
    'version': 'v017', 'previous_version': 'v016', 'analysis_baseline': 'v014',
    'previous_files_unchanged': True, 'all_original_final_numerical_cells_preserved': True,
    'figures': 30, 'tables': 7, 'editable_SVG_figures': 6,
    'changes': [
        'Retained the H9 main-peak spacing as a scalar-coupling clue for a joint C11-beta-OH assignment.',
        'Retained separate drawings of the independently unresolved C13 position and the literature-supported C13-alpha full model.',
        'Shortened two repeated explanations to keep paragraphs and the stereochemistry summary table together.',
        'Corrected source metadata to describe the authorized literature comparison explicitly.'
    ],
    'previous_version_sha256': before,
}
with (OUT / '版本记录.json').open('x', encoding='utf-8') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)

private = ROOT / '谱图文本提取' / '内部复核记录' / 'v017'
private.mkdir()
review = (private.parent / 'v016' / '立体核验及作图说明_v016.md').read_text(encoding='utf-8')
review = review.replace('# v016 内部复核：', '# v017 内部复核：', 1)
review += '\n\nv017 将两段重复说明压缩以避免孤行和表格末行跨页，科学结论、数值及图式与 v016 一致。来源元数据同步注明了获准使用的文献核对。\n'
with (private / '立体核验及作图说明_v017.md').open('x', encoding='utf-8') as f:
    f.write(review)

render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v017'")
render = render.replace('解谱作业第一部分和第二部分.pdf', '解谱作业_立体核验与作图优化稿_v017.pdf')
exec(compile(render, 'render_v017', 'exec'))
print('All earlier files preserved; v017 ready for final page inspection.')
