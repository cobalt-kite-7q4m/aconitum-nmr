from pathlib import Path
import subprocess
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'
QA=OUT/'排版核验';QA.mkdir(exist_ok=True)
for old in QA.glob('page-*.png'):
    assert old.resolve().parent==QA.resolve()
    old.unlink()
renderer=Path('./.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
result=subprocess.run([str(renderer),'-png','-r','110',str(OUT/'解谱作业第一部分和第二部分.pdf'),str(QA/'page')],capture_output=True,text=True)
if result.returncode:
    print(result.stderr)
    raise RuntimeError('PDF page rendering failed')
pages=sorted(QA.glob('page-*.png'))
expected=len(PdfReader(OUT/'解谱作业第一部分和第二部分.pdf').pages)
assert len(pages)==expected,(len(pages),expected)
print(f'Rendered all {expected} pages for visual inspection.')
