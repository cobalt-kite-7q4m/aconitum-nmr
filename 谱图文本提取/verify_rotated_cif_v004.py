from pathlib import Path
import sys,json,zipfile
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
import gemmi,numpy as np
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
OLD=ROOT/'解谱作业_正推稿'/'CIF验收_v002';OUT=OLD.parent/'CIF显示优化_v004'

def molecule(path):
    block=gemmi.cif.read_string(path.read_text(encoding='ascii')).sole_block()
    table=list(block.find(['_atom_site_label','_atom_site_type_symbol','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_chemical_conn_number','_atom_site_attached_hydrogens']))
    rw=Chem.RWMol();ids={};coordinates=[];names=[]
    for row in table:
        a=Chem.Atom(row[1]);a.SetNumExplicitHs(int(row[6]))
        if row[1]=='C':a.SetAtomMapNum(int(row[0][1:]))
        ids[int(row[5])]=rw.AddAtom(a);coordinates.append([float(row[j])*20 for j in (2,3,4)]);names.append(row[0])
    for row in block.find(['_chemical_conn_bond_atom_1','_chemical_conn_bond_atom_2','_chemical_conn_bond_type']):rw.AddBond(ids[int(row[0])],ids[int(row[1])],Chem.BondType.DOUBLE if row[2]=='doub' else Chem.BondType.SINGLE)
    mol=rw.GetMol();Chem.SanitizeMol(mol);conf=Chem.Conformer(mol.GetNumAtoms());conf.Set3D(True)
    for i,p in enumerate(coordinates):conf.SetAtomPosition(i,p)
    mol.AddConformer(conf);Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
    return mol,np.array(coordinates),names

report=[]
for mode in ['完整坐标','简洁展示']:
    old,oldxyz,oldnames=molecule(OLD/f'本题分子_近似三维模型_{mode}_v002.cif')
    new,newxyz,newnames=molecule(OUT/f'本题分子_观察方向优化_{mode}_v004.cif')
    assert oldnames==newnames
    assert rdMolDescriptors.CalcMolFormula(new)=='C24H35NO5'
    assert Chem.MolToSmiles(Chem.RemoveHs(new))==Chem.MolToSmiles(Chem.RemoveHs(old))
    before=np.linalg.norm(oldxyz[:,None,:]-oldxyz[None,:,:],axis=2)
    after=np.linalg.norm(newxyz[:,None,:]-newxyz[None,:,:],axis=2)
    difference=float(np.max(np.abs(after-before)))
    assert difference<7e-8
    report.append({'version':mode,'formula':'C24H35NO5','all_pairwise_distance_max_difference_A':difference,'full_connectivity_and_adopted_stereochemistry_preserved':True})
with (OUT/'几何与构型核验_v004.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
archive=OUT/'本题分子_CIF与显示优化包_v004.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.suffix in ('.cif','.html','.png','.svg','.txt'):z.write(p,p.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print(json.dumps(report,ensure_ascii=True))
