from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
from rdkit import Chem
from rdkit.Chem import AllChem
import numpy as np
out=DATA/'骨架排列核验_v026'
definition=json.loads((out/'定义与范围.json').read_text(encoding='utf-8'))
parent=Chem.MolFromSmiles(definition['parent_mapped_SMILES'])
model=json.loads((ROOT/'解谱作业_正推稿'/'NOE立体配图_v011'/'模型基准.json').read_text(encoding='utf-8'))
xyz={a['label']:a['xyz'] for a in model['atoms']}
conf=Chem.Conformer(parent.GetNumAtoms());conf.Set3D(True)
for atom in parent.GetAtoms():conf.SetAtomPosition(atom.GetIdx(),xyz['N1' if atom.GetSymbol()=='N' else 'C'+str(atom.GetAtomMapNum())])
parent.AddConformer(conf);Chem.AssignStereochemistryFrom3D(parent,replaceExistingTags=True);parent=Chem.AddHs(parent,addCoords=True)
status=AllChem.MMFFOptimizeMolecule(parent,maxIters=3000)
properties=AllChem.MMFFGetMoleculeProperties(parent);ff=AllChem.MMFFGetMoleculeForceField(parent,properties)
energy=ff.CalcEnergy()
row={'energy':energy,'status':status,'mapped_SMILES':Chem.MolToSmiles(Chem.RemoveHs(parent))}
with (out/'采用骨架参考模型.json').open('x',encoding='utf-8') as f:json.dump(row,f,ensure_ascii=False,indent=2)
with (out/'采用骨架参考模型.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(parent))
print(json.dumps(row,ensure_ascii=True))
