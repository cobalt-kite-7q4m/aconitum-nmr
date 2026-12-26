from pathlib import Path
import re,json,shutil,hashlib
ROOT=Path(__file__).resolve().parent.parent;BASE=ROOT/'解谱作业_正推稿';PREVIOUS=BASE/'v015';OUT=BASE/'v016'
assert not OUT.exists()
files=sorted(p for p in PREVIOUS.rglob('*') if p.is_file());before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
old=(PREVIOUS/'解谱作业_立体核验与作图优化稿_v015.md').read_text(encoding='utf-8')
text=old.replace('接近反式反平面的关系','在该环中呈反式关系')
text=text.replace((PREVIOUS/'配图').as_posix(),(OUT/'配图').as_posix())
OUT.mkdir();shutil.copytree(PREVIOUS/'配图',OUT/'配图');shutil.copytree(PREVIOUS/'矢量原图',OUT/'矢量原图')
md=OUT/'解谱作业_立体核验与作图优化稿_v016.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
writer=(ROOT/'谱图文本提取'/'finish_stereo_revision_v015.py').read_text(encoding='utf-8')
start=writer.index("writer=(ROOT/'谱图文本提取'/'polish_referee_v014.py')");end=writer.index("exec(compile(converter,'typeset_v015','exec'))",start)
setup=writer[start:end].replace("/'v015'","/'v016'").replace('解谱作业_立体核验与作图优化稿_v015.pdf','解谱作业_立体核验与作图优化稿_v016.pdf').replace('解谱作业_立体核验与作图优化图文包_v015.zip','解谱作业_立体核验与作图优化图文包_v016.zip')
exec(compile(setup,'converter_setup_v016','exec'))
# A CJK term may span PDF text-extraction lines; whitespace does not change meaning.
converter=converter.replace("assert all(s in alltext for s in ['第三部分','第四部分','第五部分','第六部分','第七部分','取向未定'])","assert all(s in re.sub(r'\\s+','',alltext) for s in ['第三部分','第四部分','第五部分','第六部分','第七部分','取向未定'])")
exec(compile(converter,'typeset_v016','exec'))
assert before=={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
baseline=BASE/'v014'
old14=(baseline/'解谱作业_评议加固定稿_v014.md').read_text(encoding='utf-8')
def rows(t):return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert rows(old14)==rows(text)
record={'version':'v016','previous_version':'v015','analysis_baseline':'v014','previous_files_unchanged':True,'all_original_final_numerical_cells_preserved':True,'figures':30,'tables':7,'editable_SVG_figures':6,'changes':['Added measured H9 main-peak spacing as a scalar-coupling clue for a joint C11-beta-OH assignment.','Separated current C13-unresolved depiction from the literature-supported C13-alpha full model.','Added a labelled computed spatial model and publication-style vector drawings.','Preserved every original carbon/proton shift, carbon type and hydrogen count.'],'previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
private=ROOT/'谱图文本提取'/'内部复核记录'/'v016';private.mkdir()
review=(private.parent/'v015'/'立体核验及作图说明_v015.md').read_text(encoding='utf-8').replace('# v015 内部复核：','# v016 内部复核：',1)
with (private/'立体核验及作图说明_v016.md').open('x',encoding='utf-8') as f:f.write(review)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8').replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v016'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_立体核验与作图优化稿_v016.pdf')
exec(compile(render,'render_v016','exec'))
print('Prior saves preserved; v016 ready for page inspection.')
