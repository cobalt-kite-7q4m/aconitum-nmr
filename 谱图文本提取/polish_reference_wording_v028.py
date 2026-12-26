from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v028'
source=OUT/'解谱作业_论文叙述与环系比较稿_v028_定稿.md';text=source.read_text(encoding='utf-8')
before='常规非手性核磁保留这一整分子镜像关系，后面的 α、β 归属均在所选参照中讨论相对构型。'
after='这对对映体在常规非手性核磁中具有相同的谱学信息，后面的 α、β 均在所选参照中描述相对构型。'
assert text.count(before)==1;text=text.replace(before,after)
with (OUT/'解谱作业_论文叙述与环系比较稿_v028_正式稿.md').open('x',encoding='utf-8') as f:f.write(text)
typesetter=(DATA/'typeset_research_manuscript_v027.py').read_text(encoding='utf-8').replace('v027','v028')
typesetter=typesetter.replace("md=OUT/'解谱作业_论文叙述与环系比较稿_v028.md';PDF=OUT/'解谱作业_论文叙述与环系比较稿_v028.pdf'", "md=OUT/'解谱作业_论文叙述与环系比较稿_v028_正式稿.md';PDF=OUT/'解谱作业_论文叙述与环系比较稿_v028_正式稿.pdf'")
typesetter=typesetter.replace("qa=OUT/'排版核验'", "qa=OUT/'排版核验_正式稿'").replace('排版检查记录_v028.json','排版检查记录_v028_正式稿.json')
exec(compile(typesetter,'typeset_research_manuscript_v028_final','exec'))
