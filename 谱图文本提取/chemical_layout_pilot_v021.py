from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'化学线式图_v021a';assert not OUT.exists();OUT.mkdir()
sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
from rdkit import Chem
from rdkit.Chem import rdDepictor,rdCoordGen
from rdkit.Chem.Draw import rdMolDraw2D
mf=ROOT/'立体构型再核验_v015'/'构象比较_另一桥头取向'/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol'
full=Chem.MolFromMolBlock(mf.read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(full,replaceExistingTags=True)
base=Chem.RemoveHs(full);base.RemoveAllConformers()
record=[]
for method in ['RDKit','CoordGen']:
    m=Chem.Mol(base)
    if method=='CoordGen':rdCoordGen.AddCoords(m)
    else:rdDepictor.Compute2DCoords(m,canonOrient=True)
    for a in m.GetAtoms():
        n=a.GetAtomMapNum();a.SetAtomMapNum(0)
        if n in [1,4,5,7,8,9,10,11,12,13,14,15,16,17,18,19,20]:a.SetProp('atomNote',str(n))
    prepared=rdMolDraw2D.PrepareMolForDrawing(m,addChiralHs=True,wedgeBonds=True)
    for fmt in ['svg','png']:
        drawer=rdMolDraw2D.MolDraw2DSVG(1000,800) if fmt=='svg' else rdMolDraw2D.MolDraw2DCairo(1000,800)
        opts=drawer.drawOptions();opts.useBWAtomPalette();opts.bondLineWidth=1.5;opts.fixedFontSize=24;opts.fontFile='C:/Windows/Fonts/arial.ttf';opts.annotationFontScale=.48;opts.padding=.1;opts.prepareMolsBeforeDrawing=False
        drawer.DrawMolecule(prepared);drawer.FinishDrawing();data=drawer.GetDrawingText()
        path=OUT/(method+'.'+fmt)
        with path.open('x' if isinstance(data,str) else 'xb',encoding='utf-8' if isinstance(data,str) else None) as f:f.write(data)
    with (OUT/(method+'.mol')).open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(prepared))
    record.append({'layout':method,'source_chiral_SMILES':Chem.MolToSmiles(base),'drawn_chiral_SMILES':Chem.MolToSmiles(Chem.RemoveHs(prepared))})
with (OUT/'布局比较记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print('Two standard chemical-renderer layouts saved for visual comparison.')
