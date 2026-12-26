from pathlib import Path
import re,json,shutil,hashlib
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿';PREVIOUS=BASE/'v019';OUT=BASE/'v020'
assert not OUT.exists()
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in PREVIOUS.rglob('*') if p.is_file()}
text=(PREVIOUS/'解谱作业_NOE分组图解稿_v019.md').read_text(encoding='utf-8').replace((PREVIOUS/'配图').as_posix(),(OUT/'配图').as_posix())
OUT.mkdir();shutil.copytree(PREVIOUS/'配图',OUT/'配图');shutil.copytree(PREVIOUS/'矢量原图',OUT/'矢量原图')
md=OUT/'解谱作业_NOE分组图解稿_v020.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
writer=(ROOT/'谱图文本提取'/'save_noe_groups_v019.py').read_text(encoding='utf-8')
start=writer.index("writer=(ROOT/'谱图文本提取'/'save_stereo_delivery_v018.py')")
end=writer.index("exec(compile(converter,'typeset_v019','exec'))",start)
setup=writer[start:end].replace('v019','v020')
exec(compile(setup,'converter_setup_v020','exec'))
for source,target in [
    ('解谱作业_立体核验与作图优化稿_v020.pdf','解谱作业_NOE分组图解稿_v020.pdf'),
    ('解谱作业_立体核验与作图优化图文包_v020.zip','解谱作业_NOE分组图解图文包_v020.zip')]:
    assert source in converter
    converter=converter.replace(source,target)
original="story.append(KeepTogether([Spacer(1,7),picture,Spacer(1,7),Paragraph(rich(caption),styles['caption'])]))"
replacement="""block=[Spacer(1,7),picture,Spacer(1,7),Paragraph(rich(caption),styles['caption'])]
        if path.name.startswith(('图27_','图28_','图29_','图30_','图31_','图32_','图34_','图36_','图37_')):
            if story and isinstance(story[-1],Paragraph) and story[-1].style.name=='body':
                block.insert(0,story.pop())
        story.append(KeepTogether(block))"""
assert original in converter
converter=converter.replace(original,replacement,1)
exec(compile(converter,'typeset_v020','exec'))
assert before=={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in PREVIOUS.rglob('*') if p.is_file()}
record={'version':'v020','previous_version':'v019','previous_files_unchanged':True,'original_final_numerical_assignments_unchanged':True,'figures':39,'tables':7,'editable_SVG_figures':15,'changes':['Kept every new pair-diagram explanation with its image and caption on the same page.','Aligned the PDF and archive filenames with the NOE grouped-diagram manuscript.','All scientific text and figures are preserved from v019.'],'previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
private=ROOT/'谱图文本提取'/'内部复核记录'/'v020';private.mkdir()
review=(private.parent/'v019'/'立体图分组及证据边界_v019.md').read_text(encoding='utf-8').replace('# v019 内部复核：','# v020 内部复核：',1)
review+='\n\nv020 将九幅单组空间图各自的分析段落、图与图注保持在同一页，方便逐组阅读；科学文字与空间图保留 v019 的内容。\n'
with (private/'立体图分组及证据边界_v020.md').open('x',encoding='utf-8') as f:f.write(review)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8').replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v020'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_NOE分组图解稿_v020.pdf')
exec(compile(render,'render_v020','exec'))
print('v020 ready for final grouped-page review; all previous versions preserved.')
