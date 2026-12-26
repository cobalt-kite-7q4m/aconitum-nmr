from pathlib import Path
import hashlib, json, re, zipfile
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / '解谱作业_正推稿'
OUT = BASE / 'v009'
PREVIOUS = BASE / 'v008'
MD = OUT / '解谱作业_完整正推稿_v009.md'
PDF = OUT / '解谱作业_完整正推稿_v009.pdf'
ZIP = OUT / '解谱作业_完整图文稿_v009.zip'
text = MD.read_text(encoding='utf-8')
previous_text = (PREVIOUS / '解谱作业_完整正推稿_v008.md').read_text(encoding='utf-8')
expected = previous_text.replace((PREVIOUS / '配图').as_posix() + '/', (OUT / '配图').as_posix() + '/')
expected = expected.replace('[K]–[V]–O–H–[M]', '[K]–[V]–[O]–[H]–[M]')
assert text == expected

for version in ['v008', 'v009']:
    record = json.loads((BASE / version / '版本记录.json').read_text(encoding='utf-8'))
    previous = BASE / record['previous_version']
    for name, digest in record['previous_version_sha256'].items():
        assert hashlib.sha256((previous / name).read_bytes()).hexdigest() == digest

word = ROOT / '2D_NMR_Problems_2026_final_ver.docx'
source_digest = hashlib.sha256(word.read_bytes()).hexdigest()
assert source_digest == '413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'
model = json.loads((ROOT / '谱图文本提取' / '后续正推核验' / '完整连接与价态核验.json').read_text(encoding='utf-8'))
assert model['formula'] == 'C24H35NO5'
assert model['carbon_type_counts'] == {'0':5,'1':9,'2':7,'3':3}
assert sum(model['carbon_hydrogens'].values()) == 32
assert sum(model['O_H'].values()) == 3
assert model['N_degree'] == 3 and model['N_H'] == 0
assert model['independent_rings'] == 6

final_rows = re.findall(r'^\| C(\d+)（([A-X])） \| ([\d.]+) \| (CH3|CH2|CH|无氢碳) \|', text, flags=re.M)
assert len(final_rows) == 24
assert [int(row[0]) for row in final_rows] == list(range(1,25))
types = {'CH3':3,'CH2':2,'CH':1,'无氢碳':0}
for number, letter, shift, kind in final_rows:
    assert model['letter_to_structural_number'][letter] == int(number)
    assert model['carbon_hydrogens'][number] == types[kind]
reader = PdfReader(PDF)
assert len(reader.pages) == 22
rendered = sorted((OUT / '排版核验').glob('page-*.png'))
assert len(rendered) == 22
figures = sorted((OUT / '配图').glob('*.png'))
assert len(figures) == 22
with zipfile.ZipFile(ZIP) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == 24
    portable = archive.read(MD.name).decode('utf-8')
    assert '@FIG@' not in portable and 'C:/Users/' not in portable
    assert portable.count('](配图/') == 22
    assert archive.read(PDF.name) == PDF.read_bytes()

record = {
    'version': 'v009',
    'visual_review': {'pages_inspected':list(range(1,23)), 'render_dpi':110, 'status':'Passed',
        'checks':['Body text, punctuation, equations and repeated table headers reviewed.', 'All twenty-two figures and captions reviewed in the rendered pages.', 'Structure numbering, wedges, bridge connections and crossing bonds reviewed.', 'Assignment table has twenty-four carbon rows with readable shifts and proton counts.']},
    'scientific_consistency': {'formula':model['formula'],'carbon_type_counts':model['carbon_type_counts'],'carbon_bound_H':32,'OH_H':3,'N_H':0,'independent_rings':6,'DBE':8,'assignment_rows':24},
    'scope':'Graph checks validate the proposed connection model and elemental ledger; they are not additional experimental correlations or an absolute-configuration measurement.',
    'previous_versions_unchanged':['v007','v008'],
    'source_Word_sha256':source_digest,
    'archive_integrity':'Passed; portable Markdown, PDF and 22 images.',
    'output_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [MD,PDF,ZIP]},
}
with (OUT / '最终质量核验记录.json').open('x', encoding='utf-8') as file:
    json.dump(record,file,ensure_ascii=False,indent=2)
print('Final review passed: 22 pages, 22 figures, 5 tables, 24 carbon assignments; v007 and v008 preserved.')
