from pathlib import Path
import sys,json,ast
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
from rdkit import Chem
source=(ROOT/'publication_figures_v015.py').read_text(encoding='utf-8')
tree=ast.parse(source);positions=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='pos' for t in n.targets))
model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
m=Chem.MolFromSmiles(model['planar_atom_mapped_SMILES']);ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()}
extra={}
for name,c in [('OAc',1),('O11',11),('O13',13),('O15',15)]:extra[name]=next(a.GetIdx() for a in m.GetAtomWithIdx(ids[c]).GetNeighbors() if a.GetSymbol()=='O')
extra['N']=next(a.GetIdx() for a in m.GetAtoms() if a.GetSymbol()=='N')
extra['Ocarbonyl']=next(a.GetIdx() for a in m.GetAtomWithIdx(ids[23]).GetNeighbors() if a.GetSymbol()=='O' and a.GetIdx()!=extra['OAc'])
conf=Chem.Conformer(m.GetNumAtoms());conf.Set3D(False)
for name,idx in list(ids.items())+list(extra.items()):conf.SetAtomPosition(idx,(*positions[name],0))
m.AddConformer(conf)
for centre,leaf,bd in [(1,extra['OAc'],Chem.BondDir.BEGINDASH),(4,ids[18],Chem.BondDir.BEGINWEDGE),(11,extra['O11'],Chem.BondDir.BEGINWEDGE),(13,extra['O13'],Chem.BondDir.BEGINDASH),(15,extra['O15'],Chem.BondDir.BEGINWEDGE)]:
    b=m.GetBondBetweenAtoms(ids[centre],leaf)
    if b.GetBeginAtomIdx()!=ids[centre]:
        rw=Chem.RWMol(m);rw.RemoveBond(ids[centre],leaf);rw.AddBond(ids[centre],leaf,Chem.BondType.SINGLE);m=rw.GetMol();b=m.GetBondBetweenAtoms(ids[centre],leaf)
    b.SetBondDir(bd)
Chem.AssignChiralTypesFromBondDirs(m);Chem.AssignStereochemistry(m,force=True,cleanIt=True)
f=ROOT/'立体构型再核验_v015'/'构象比较_另一桥头取向'/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol'
geometry=Chem.MolFromMolBlock(f.read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(geometry,replaceExistingTags=True);gids={a.GetAtomMapNum():a.GetIdx() for a in geometry.GetAtoms() if a.GetAtomMapNum()}
rows={str(n):{'drawn':str(m.GetAtomWithIdx(ids[n]).GetChiralTag()),'computed_model':str(geometry.GetAtomWithIdx(gids[n]).GetChiralTag())} for n in [1,4,11,13,15]}
assert all(row['drawn']==row['computed_model'] for row in rows.values()),rows
with (ROOT/'立体构型再核验_v015'/'二维楔线与三维模型取向核对.json').open('x',encoding='utf-8') as file:json.dump({'matching_leaf_chirality':rows,'qualification':'Checks consistency of the full candidate model drawings and 3D geometry, not independent experimental proof of C13 orientation.'},file,ensure_ascii=False,indent=2)
print(json.dumps(rows))
