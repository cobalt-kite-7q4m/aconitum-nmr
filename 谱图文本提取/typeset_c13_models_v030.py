from pathlib import Path
DATA=Path(__file__).resolve().parent
source=(DATA/'typeset_research_manuscript_v027.py').read_text(encoding='utf-8').replace('v027','v030')
source=source.replace('解谱作业_论文叙述与环系比较稿_v030.md','解谱作业_C13与立体图修订稿_v030.md').replace('解谱作业_论文叙述与环系比较稿_v030.pdf','解谱作业_C13与立体图修订稿_v030.pdf')
exec(compile(source,'typeset_C13_models_v030','exec'))
