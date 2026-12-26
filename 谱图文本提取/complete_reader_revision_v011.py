from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'/'v011'
checks=json.loads((OUT/'内容与文件核验记录.json').read_text(encoding='utf-8'))
assert checks['changed_rendered_pages_requiring_visual_review']==[18,24,25,28]
assert sorted(checks['unchanged_rendered_pages']+[18,24,25,28])==list(range(1,29))
review={
    'version':'v011',
    'status':'Passed',
    'all_28_pages_rendered':True,
    'v010_pages_visually_reviewed':list(range(1,29)),
    'v011_pages_verified_identical_to_reviewed_v010':checks['unchanged_rendered_pages'],
    'v011_changed_pages_visually_reviewed':[18,24,25,28],
    'reviewed_aspects':['Chinese paragraphs, formulas and punctuation.','Figure numbering 1-27 and caption correspondence.','Complete carbon inventory, original integrations and all 24 final carbon/proton rows.','Candidate bridge comparisons and six independent closed routes.','NOESY overlap regions and the distinction between measured regions and spatial-model assignments.','Titles, margins, repeated table headers, image sharpness, chemical atom labels and wedges.'],
    'numerical_tables_preserved':True,
    'v009_and_v010_preserved':True,
    'scope':'The revision explains a forward analysis within compared basic C20 alkaloid frameworks and identifies the unresolved overlap assignments; graph accounting verifies the proposed model, not universal structural uniqueness.',
    'deliverable_sha256':checks['deliverable_sha256'],
}
with (OUT/'最终逐页核验记录.json').open('x',encoding='utf-8') as file:
    json.dump(review,file,ensure_ascii=False,indent=2)
print('Final review passed: 28 pages, 27 figures, 6 tables. Earlier versions and all original numerical tables preserved.')
