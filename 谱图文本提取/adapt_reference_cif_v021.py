from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'CIF骨架适配_v021'
sys.path.insert(0,str(ROOT/'分析工具包'));sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem,rdMolDescriptors
r=json.loads((OUT/'晶体骨架与题目骨架对应.json').read_text(encoding='utf-8'))
source={a['label']:np.array(a['xyz']) for a in r['source_atoms']}
file=ROOT/'立体构型再核验_v015'/'构象比较_另一桥头取向'/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol'
m=Chem.MolFromMolBlock(file.read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(m,replaceExistingTags=True)
ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()}
ids['N']=next(a.GetIdx() for a in m.GetAtoms() if a.GetSymbol()=='N')
original=np.array(m.GetConformer().GetPositions())
core=[int(k) if k.isdigit() else k for k in r['mappings'][0]]
checks=[]
centres={5:[4,6,10],7:[6,8,20],8:[7,9,14,15],9:[8,10,11],10:[1,5,9,20],12:[11,13,16],20:[7,10,'N']}
def signed_volume(x,n,near):
    if len(near)==3:return np.linalg.det(np.array([x[v]-x[n] for v in near]))
    return np.linalg.det(np.array([x[v]-x[near[-1]] for v in near[:-1]]))
target={n:original[ids[n]] for n in core}
for index,mp in enumerate(r['mappings']):
    x=np.array([source[mp[str(n)]] for n in core]);y=np.array([target[n] for n in core])
    cx=x.mean(axis=0);cy=y.mean(axis=0);u,_,vh=np.linalg.svd((x-cx).T@(y-cy))
    transform=u@vh
    aligned=(x-cx)@transform+cy
    xyz={n:aligned[i] for i,n in enumerate(core)}
    signs={str(n):bool(signed_volume(xyz,n,near)*signed_volume(target,n,near)>0) for n,near in centres.items()}
    checks.append({'mapping_index':index,'RMSD_A':float(np.sqrt(np.mean(np.sum((aligned-y)**2,axis=1)))),'global_inversion_used':bool(np.linalg.det(transform)<0),'common_bridgehead_orientation_matches':signs,'aligned':aligned.tolist()})
chosen=min(checks,key=lambda q:(sum(not v for v in q['common_bridgehead_orientation_matches'].values()),q['RMSD_A']))
assert all(chosen['common_bridgehead_orientation_matches'].values()),checks
# Start from the correctly configured task model and substitute the matched crystal core coordinates.
xyz=original.copy()
for n,p in zip(core,chosen['aligned']):xyz[ids[n]]=p
conf=m.GetConformer()
for i,p in enumerate(xyz):conf.SetAtomPosition(i,p.tolist())
props=AllChem.MMFFGetMoleculeProperties(m)
ff=AllChem.MMFFGetMoleculeForceField(m,props)
for n in core:
    # A soft restraint retains the crystal-derived layout while allowing changed hybridisation and substituents to relax.
    ff.MMFFAddPositionConstraint(ids[n],.25,80.)
ff.Initialize();status=ff.Minimize(maxIts=1800)
Chem.AssignStereochemistryFrom3D(m,replaceExistingTags=True)
expected=Chem.RemoveHs(Chem.MolFromMolBlock(file.read_text(encoding='utf-8'),removeHs=False))
Chem.AssignStereochemistryFrom3D(expected,replaceExistingTags=True)
assert Chem.MolToSmiles(Chem.RemoveHs(m))==Chem.MolToSmiles(expected)
assert rdMolDescriptors.CalcMolFormula(m)=='C24H35NO5'
with (OUT/'本题结构_CIF核心适配模型.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(m))
with (OUT/'本题结构_CIF核心适配模型.sdf').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(m)+'\n> <MODEL_PROVENANCE>\nCrystal-derived core adapted to task connectivity and substituents; restrained MMFF model, not an experimental crystal structure of the task compound.\n\n$$$$\n')
record={'candidate_core_mappings':checks,'selected_mapping_index':chosen['mapping_index'],'mapping':r['mappings'][chosen['mapping_index']],'reference_file':str(file),'minimisation_status':status,'adapted_formula':'C24H35NO5','full_connectivity_and_stereochemistry_match_previous_task_model':True,'qualification':'The CIF is endo-108, a different substituted compound. The common six-ring graph is matched explicitly; a P-1-related global inversion is allowed. Task substituents and previously adopted stereochemistry are retained. Soft-restraint MMFF adaptation is a model rather than new experimental proof.'}
with (OUT/'CIF适配与构型核对.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({k:record[k] for k in ['selected_mapping_index','mapping','minimisation_status','adapted_formula','full_connectivity_and_stereochemistry_match_previous_task_model']},ensure_ascii=True))
