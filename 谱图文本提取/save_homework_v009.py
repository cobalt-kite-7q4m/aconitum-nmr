from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
PREVIOUS = BASE / 'v008'
OUT = BASE / 'v009'
assert not OUT.exists(), 'Create a new version instead of overwriting.'
previous_files = sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
OUT.mkdir()
(OUT / '配图').mkdir()
for old_image in (PREVIOUS / '配图').glob('*.png'):
    number = int(old_image.name[1:3])
    if number < 16:
        shutil.copy2(old_image, OUT / '配图' / old_image.name)
text = (PREVIOUS / '解谱作业_完整正推稿_v008.md').read_text(encoding='utf-8')
text = text.replace((PREVIOUS / '配图').as_posix() + '/', (OUT / '配图').as_posix() + '/')
text = text.replace('[K]–[V]–O–H–[M]', '[K]–[V]–[O]–[H]–[M]')
with (OUT / '解谱作业_完整正推稿_v009.md').open('x', encoding='utf-8') as file:
    file.write(text)

figure_file = ROOT / '谱图文本提取' / 'prepare_continuation_figures_v008.py'
source = figure_file.read_text(encoding='utf-8')
prefix = source.split('fig,axes=plt.subplots(1,2,figsize=(11.8,4.3)', 1)[0]
start = source.index("fig,axes=plt.subplots(1,2,figsize=(11.8,5.2),constrained_layout=True)\ncontour(axes[0],'07_HMBC',3.30")
figures = prefix + source[start:]
figures = figures.replace("/'v008'", "/'v009'")
figures = figures.replace("    if {a,b}=={11,12}:", """    if key==frozenset((21,'N')):
        t=(-2-p[0])/(q[0]-p[0]);lo=max(0,t-.055);hi=min(1,t+.055)
        for s,e in [(0,lo),(hi,1)]:
            p1=p+vec*s;p2=p+vec*e;ax.plot([p1[0],p2[0]],[p1[1],p2[1]],color=color,lw=width)
        return
    if {a,b}=={11,12}:""")
figures = figures.replace("1:(-.23,.02),4:", "1:(-.23,.02),2:(-.28,-.03),3:(-.28,-.08),6:(0,-.25),4:")
figures = figures.replace("11:(-.27,.10)", "11:(-.32,-.18)").replace("16:(-.22,.07)", "16:(.08,-.22)")
figures = figures.replace("18:(.06,-.13)", "18:(-.08,-.16)")
figures = figures.replace("stop=p+vec*.78", "stop=p+vec*(1.0 if key==frozenset((4,18)) else .78)")
exec(compile(figures, 'figures_v009', 'exec'), {'__file__': str(figure_file)})

writer = (ROOT / '谱图文本提取' / 'save_homework_v008.py').read_text(encoding='utf-8')
begin = writer.index('converter = (ROOT')
end = writer.index("exec(compile(converter, 'typeset_v008', 'exec'))")
converter_setup = writer[begin:end]
converter_setup = converter_setup.replace("/'v008'", "/'v009'").replace('_v008.', '_v009.')
exec(compile(converter_setup, 'converter_setup_v009', 'exec'))
converter = converter.replace("('C24','C<sub>24</sub>'),('C20','C<sub>20</sub>')", "('unused_subscript_marker','unused_subscript_marker')")
converter = converter.replace('widths=[64,49,50,198,WIDTH-361]', 'widths=[74,68,50,188,WIDTH-380]')
converter = converter.replace("('TOPPADDING',(0,0),(-1,-1),5)", "('TOPPADDING',(0,0),(-1,-1),7 if rows[0][0]=='编号与碳标签' else 5)")
converter = converter.replace("('BOTTOMPADDING',(0,0),(-1,-1),5)", "('BOTTOMPADDING',(0,0),(-1,-1),7 if rows[0][0]=='编号与碳标签' else 5)")
exec(compile(converter, 'typeset_v009', 'exec'))

after = {str(p.relative_to(PREVIOUS)): hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before == after
with (OUT / '版本记录.json').open('x', encoding='utf-8') as file:
    json.dump({
        'version': 'v009', 'previous_version': 'v008', 'previous_files_unchanged': True,
        'changes': ['Moved chemical-structure carbon labels clear of bond lines and wedges.', 'Separated the crossing N-ethyl bond from the C2-C3 bond in diagrams.', 'Made all anonymous carbon labels explicit in the figure 16 caption.', 'Improved final assignment table column widths and row spacing.', 'Preserved all numerical shifts and scientific conclusions.'],
        'previous_version_sha256': before,
    }, file, ensure_ascii=False, indent=2)

render = (ROOT / '谱图文本提取' / 'render_homework_pdf.py').read_text(encoding='utf-8')
render = render.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v009'").replace('解谱作业第一部分和第二部分.pdf', '解谱作业_完整正推稿_v009.pdf')
exec(compile(render, 'render_v009', 'exec'))
print('v008 preserved. Complete v009 rendered for final visual review.')
