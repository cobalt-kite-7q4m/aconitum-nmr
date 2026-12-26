from pathlib import Path
import sys,re,json,hashlib,zipfile
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'谱图文本提取'/'分析工具包'))
sys.path.insert(0,str(ROOT/'谱图文本提取'/'后续正推核验'/'分子绘图工具'))
from PIL import Image,ImageChops,ImageDraw
from pypdf import PdfReader
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

OUT=ROOT/'解谱作业_正推稿'/'v021';OLD=OUT.parent/'v020'
qa=OUT/'排版核验'
images=sorted(qa.glob('page-*.png'));older=sorted((OLD/'排版核验').glob('page-*.png'))
identical=[];different=[]
for i,(a,b) in enumerate(zip(images,older),1):
    ia=Image.open(a).convert('RGB');ib=Image.open(b).convert('RGB')
    (identical if ia.size==ib.size and ImageChops.difference(ia,ib).getbbox() is None else different).append(i)
for start in range(21,40,2):
    pages=images[start-1:start+1]
    opened=[Image.open(p).convert('RGB') for p in pages]
    canvas=Image.new('RGB',(sum(im.width for im in opened),max(im.height for im in opened)+28),'#e9edf0')
    d=ImageDraw.Draw(canvas);x=0
    for im,num in zip(opened,range(start,start+len(opened))):
        canvas.paste(im,(x,28));d.text((x+12,6),f'PAGE {num}',fill='black');x+=im.width
    target=qa/f'check-{start:02d}-{start+len(opened)-1:02d}.png'
    if not target.exists():canvas.save(target)
ref=Chem.MolFromMolBlock((OUT/'适配模型'/'本题结构_CIF核心适配模型.mol').read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(ref,replaceExistingTags=True)
ref=Chem.RemoveHs(ref)
for a in ref.GetAtoms():a.SetAtomMapNum(0)
original=ROOT/'谱图文本提取'/'立体构型再核验_v015'/'构象比较_另一桥头取向'/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol'
prior=Chem.MolFromMolBlock(original.read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(prior,replaceExistingTags=True);prior=Chem.RemoveHs(prior)
for a in prior.GetAtoms():a.SetAtomMapNum(0)
assert Chem.MolToSmiles(prior)==Chem.MolToSmiles(ref)
native=[]
for p in sorted((OUT/'ChemDraw原稿').glob('*.cdxml')):
    parsed=Chem.MolsFromCDXML(p.read_text(encoding='utf-8'))[0]
    assert rdMolDescriptors.CalcMolFormula(parsed)=='C24H35NO5'
    assert ref.GetSubstructMatches(parsed,useChirality=True,uniquify=False)
    native.append({'file':p.name,'formula':'C24H35NO5','stereochemical_substructure_matches_model':True})
md=next(OUT.glob('*.md')).read_text(encoding='utf-8')
figures=[int(x) for x in re.findall(r'^图(\d+)',md,re.M)]
assert figures==list(range(1,40))
archive=next(OUT.glob('*.zip'))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    members=z.namelist()
    assert sum(x.endswith('.cdxml') for x in members)==11
    assert sum(x.endswith('.png') for x in members)==39
    assert sum(x.endswith('.svg') for x in members)==15
    assert not any('内部' in x or '核验' in x for x in members)
reader=PdfReader(next(OUT.glob('*.pdf')))
pages=[]
for i,page in enumerate(reader.pages,1):
    text=page.extract_text()
    pages.append({'page':i,'characters':len(text),'figures':re.findall(r'图\s*(\d+)',text)})
record={'identical_previous_page_renders':identical,'changed_page_renders':different,
        'pages':pages,'native_stereochemistry_checks':native,'adapted_full_stereochemistry_matches_previous_model':True,
        'zip_integrity_ok':True,'public_archive_members':len(members),'formula':'C24H35NO5'}
with (OUT/'交付核验记录_v021.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'identical_pages':identical,'changed_pages':different,'native_files_checked':len(native),'archive_members':len(members),'pages':len(pages)},ensure_ascii=True))
