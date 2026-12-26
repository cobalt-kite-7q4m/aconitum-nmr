from pathlib import Path
import re,sys
from pypdf import PdfReader
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'解谱作业_正推稿'/'v015';md=OUT/'解谱作业_立体核验与作图优化稿_v015.md'
s=(ROOT/'谱图文本提取'/'finish_stereo_revision_v015.py').read_text(encoding='utf-8')
a=s.index('writer=(ROOT');b=s.index("exec(compile(converter,'typeset_v015','exec'))",a)
exec(compile(s[a:b],'converter_diagnostic','exec'))
print('\n'.join(str(i+1)+': '+line for i,line in enumerate(converter.splitlines()) if 122<=i<=137))
r=PdfReader(OUT/'解谱作业_立体核验与作图优化稿_v015.pdf');t=''.join(p.extract_text() or '' for p in r.pages)
print('pages',len(r.pages),'unresolved', '取向未定' in t,'missingfigs',[n for n in range(1,31) if ('图'+str(n)) not in t])
print('markdown_images',len(re.findall(r'^!\[',md.read_text(encoding='utf-8'),re.M)))
