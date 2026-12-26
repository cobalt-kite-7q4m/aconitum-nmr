from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿'
PREVIOUS=BASE/'v002'
OUT=BASE/'v003'
assert not OUT.exists(),'Create a new version instead of overwriting.'
previous_files=sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
OUT.mkdir();shutil.copytree(PREVIOUS/'配图',OUT/'配图')
text=(PREVIOUS/'解谱作业第一部分和第二部分_v002.md').read_text(encoding='utf-8')
edits={
    '可以识别正负碳类型，但三组氢的分配仍需检查。':'该区可区分正相位与负相位碳，三组氢的分配仍需核对。',
    '多组信号重叠，暂不整数化。':'记录重叠区的总面积，分项氢数待归属。',
    '含丙酮信号，暂不整数化。':'含丙酮信号，先保留区域总面积。',
    '含多个主信号及乙酸，不能作为单个信号的氢数。':'面积来自多个主信号及乙酸，分别归属后再分配。',
    '重叠区，暂不整数化。':'记录区域总面积，分项氢数待归属。',
    '含水信号，暂不整数化。':'含水信号，先保留区域总面积。',
    '含油和已标注杂质，不能直接写成 2H。':'含油和已标注杂质，先保留区域总面积。',
}
for old,new in edits.items():
    assert old in text,old
    text=text.replace(old,new)
text=text.replace((PREVIOUS/'配图').as_posix()+'/',(OUT/'配图').as_posix()+'/')
with (OUT/'解谱作业第一部分和第二部分_v003.md').open('x',encoding='utf-8') as f:f.write(text)

converter=(ROOT/'谱图文本提取'/'build_homework_pdf.py').read_text(encoding='utf-8')
converter=converter.replace("OUT=ROOT/'解谱作业_正推稿'", "OUT=ROOT/'解谱作业_正推稿'/'v003'")
converter=converter.replace('解谱作业第一部分和第二部分.md','解谱作业第一部分和第二部分_v003.md').replace('解谱作业第一部分和第二部分.pdf','解谱作业第一部分和第二部分_v003.pdf').replace('解谱作业前两部分_图文稿.zip','解谱作业前两部分_图文稿_v003.zip')
converter=converter.replace("shutil.copy2(ROOT/'谱图文本提取'/'原Word内嵌谱图'/'image1.png',FIG/'图01_原题IR.png')",'')
converter=converter.replace("MD.write_text(text,encoding='utf-8')",'')
converter=converter.replace('    return value\n','    value=value.replace("<sub>","<font size=8><sub>").replace("</sub>","</sub></font>")\n    return value\n')
exec(compile(converter,'typeset_v003','exec'))
after={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in previous_files}
assert before==after
(OUT/'版本记录.json').write_text(json.dumps({'version':'v003','previous_version':'v002','previous_files_unchanged':True,'changes':edits,'previous_version_sha256':before},ensure_ascii=False,indent=2),encoding='utf-8')

render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8')
render=render.replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v003'").replace('解谱作业第一部分和第二部分.pdf','解谱作业第一部分和第二部分_v003.pdf')
exec(compile(render,'render_v003','exec'))
print('v001 and v002 preserved; v003 generated and rendered for review.')
