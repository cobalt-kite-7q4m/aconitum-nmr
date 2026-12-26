from pathlib import Path
import hashlib, json, shutil

ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿'
PREVIOUS=BASE/'v010'
OUT=BASE/'v011'
assert not OUT.exists()
previous_files=sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}

figure_file=ROOT/'谱图文本提取'/'reader_new_figures_v010.py'
source=figure_file.read_text(encoding='utf-8')
prefix=source.split('fig,ax=plt.subplots(figsize=(11.8,3.2)',1)[0]
prefix=prefix.replace('读者复核_v010','读者复核_v011')
start=source.index('fig=plt.figure(figsize=(12.5,6.2)')
end=source.index('\ndef chain(',start)
overlap=source[start:end].replace("ax3.text(.5,.68,'实测空间相关'","ax3.text(.73,.68,'实测空间相关'").replace("ax3.text(.5,.28,'实测空间相关'","ax3.text(.73,.28,'实测空间相关'")
oldgen=(ROOT/'谱图文本提取'/'prepare_continuation_figures_v008.py').read_text(encoding='utf-8')
start2=oldgen.index('fig,axes=plt.subplots(1,2,figsize=(11.8,4.6)')
end2=oldgen.index('fig=plt.figure(figsize=(12.5,6.2)',start2)
noe=oldgen[start2:end2].replace('H1 对 H5、H9 区域的 NOESY','H1 峰组对 H5、H9 区域的 NOESY').replace('H15 对 H7 及 H14 的 NOESY','H15 对 2.03 与 1.04 区域的 NOESY')
exec(compile(prefix+overlap+noe,'reader_figures_v011','exec'),{'__file__':str(figure_file)})
NEW=ROOT/'谱图文本提取'/'读者复核_v011'/'新增配图'

OUT.mkdir();(OUT/'配图').mkdir()
for p in (PREVIOUS/'配图').glob('*.png'):
    number=int(p.name[1:3])
    if number in [25,26]:
        source_name='图20_H1与H15的NOESY.png' if number==25 else '图21_含氧氢空间相关与构型.png'
        shutil.copy2(NEW/source_name,OUT/'配图'/p.name)
    else:shutil.copy2(p,OUT/'配图'/p.name)
text=(PREVIOUS/'解谱作业_读者复核修订稿_v010.md').read_text(encoding='utf-8')
text=text.replace((PREVIOUS/'配图').as_posix(),(OUT/'配图').as_posix())
text=text.replace('同样，S 已经在含氧链末端承担两个骨架连接并带两个氢，C14–C20 桥接也会改变它的 CH2 类型。','同样，S 在这些基本框架中连接含氧链末端与另一桥头，并带两个氢，C14–C20 桥接也会改变它的 CH2 类型。')
text=text.replace('；重叠含氧区的整体构型配对保留了第六部分所说明的依据层次。','。')
with (OUT/'解谱作业_读者复核修订稿_v011.md').open('x',encoding='utf-8') as file:file.write(text)

writer=(ROOT/'谱图文本提取'/'revise_homework_v010.py').read_text(encoding='utf-8')
begin=writer.index("writer=(ROOT/'谱图文本提取'/'save_homework_v008.py')")
end=writer.index("exec(compile(converter,'typeset_v010','exec'))")
setup=writer[begin:end].replace("/'v010'","/'v011'").replace('修订稿_v010.md','修订稿_v011.md').replace('修订稿_v010.pdf','修订稿_v011.pdf').replace('图文稿_v010.zip','图文稿_v011.zip')
exec(compile(setup,'converter_setup_v011','exec'))
exec(compile(converter,'typeset_v011','exec'))
after={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before==after
with (OUT/'版本记录.json').open('x',encoding='utf-8') as file:
    json.dump({'version':'v011','reader_revision':'v010','previous_version':'v010','previous_files_unchanged':True,'changes':['Moved the NOESY diagram labels away from the arrows.','Kept the H15 diagram title at the observed overlap-region level.','Clarified that the C14 connection count is evaluated within the compared basic frameworks.','Removed a repeated qualification in the closing paragraph.'],'previous_version_sha256':before},file,ensure_ascii=False,indent=2)
shutil.copy2(PREVIOUS/'读者复核与修改记录.json',OUT/'读者复核与修改记录_v010.json')
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8')
render=render.replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v011'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_读者复核修订稿_v011.pdf')
exec(compile(render,'render_v011','exec'))
print('v010 preserved. v011 rendered for final review.')
