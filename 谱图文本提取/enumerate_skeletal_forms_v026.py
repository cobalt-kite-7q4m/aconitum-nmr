from pathlib import Path
import sys,json,itertools,time,concurrent.futures,threading
ROOT=Path(__file__).resolve().parent.parent; DATA=ROOT/'谱图文本提取'
for folder in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import numpy as np
from rdkit import Chem,RDLogger
from rdkit.Chem import AllChem,rdMolDescriptors
RDLogger.DisableLog('rdApp.warning');RDLogger.DisableLog('rdApp.error')
OUT=DATA/'骨架排列核验_v026';OUT.mkdir(exist_ok=False)
graph=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
rw=Chem.RWMol();ids={}
for node in list(range(1,23))+['N']:
    atom=Chem.Atom('N' if node=='N' else 'C');atom.SetAtomMapNum(100 if node=='N' else node);ids[node]=rw.AddAtom(atom)
for a,b in graph['edges']:
    if a in ids and b in ids:rw.AddBond(ids[a],ids[b],Chem.BondType.DOUBLE if {a,b}=={16,17} else Chem.BondType.SINGLE)
parent=rw.GetMol();Chem.SanitizeMol(parent)
sites=[4,5,7,8,9,10,12,20]
found=sorted(parent.GetAtomWithIdx(i).GetAtomMapNum() for i,s in Chem.FindMolChiralCenters(parent,includeUnassigned=True,useLegacyImplementation=False) if parent.GetAtomWithIdx(i).GetSymbol()=='C')
assert found==sites,(found,sites)
assert rdMolDescriptors.CalcMolFormula(parent)=='C22H33N'
tags=[Chem.ChiralType.CHI_TETRAHEDRAL_CCW,Chem.ChiralType.CHI_TETRAHEDRAL_CW]
base={'qualification':'Full fixed-connectivity skeletal parent, with OAc and all three hydroxyl groups replaced by H. This deliberately removes stereochemical and energetic biases of oxygen substituents. C4 is anchored to remove the global mirror duplicate; 2^7=128 labelled relative assignments are attempted. Finite embedding failure is not a mathematical impossibility proof. MMFF94 energies are model relative energies, not measured strain energies.','parent_formula':'C22H33N','parent_mapped_SMILES':Chem.MolToSmiles(parent),'skeletal_carbon_sites':sites,'anchor':{'site':4,'tag':str(tags[0])},'assignment_count':128,'rounds':[]}
with (OUT/'定义与范围.json').open('x',encoding='utf-8') as f:json.dump(base,f,ensure_ascii=False,indent=2)
lock=threading.Lock();start=time.monotonic()

def worker(item):
    number,bits=item;mol=Chem.Mol(parent)
    for site,bit in zip(sites,[0]+list(bits)):mol.GetAtomWithIdx(ids[site]).SetChiralTag(tags[bit])
    Chem.AssignStereochemistry(mol,cleanIt=True,force=True)
    mol=Chem.AddHs(mol)
    p=AllChem.ETKDGv3();p.randomSeed=20261015+number;p.numThreads=1;p.maxIterations=60;p.pruneRmsThresh=.18;p.enforceChirality=True
    cids=AllChem.EmbedMultipleConfs(mol,numConfs=4,params=p)
    records=[]
    if len(cids):
        optimized=AllChem.MMFFOptimizeMoleculeConfs(mol,numThreads=1,maxIters=1000)
        for cid,(status,energy) in zip(cids,optimized):
            check=Chem.Mol(mol);Chem.AssignStereochemistryFrom3D(check,confId=int(cid),replaceExistingTags=True)
            retained=all(check.GetAtomWithIdx(ids[n]).GetChiralTag()==mol.GetAtomWithIdx(ids[n]).GetChiralTag() for n in sites)
            xyz=np.array(mol.GetConformer(int(cid)).GetPositions());lengths=[float(np.linalg.norm(xyz[b.GetBeginAtomIdx()]-xyz[b.GetEndAtomIdx()])) for b in mol.GetBonds() if b.GetBeginAtom().GetSymbol()!='H' and b.GetEndAtom().GetSymbol()!='H']
            records.append({'cid':int(cid),'energy':float(energy),'converged':status==0,'chirality_retained':retained,'heavy_bond_min_A':min(lengths),'heavy_bond_max_A':max(lengths)})
        best=min(records,key=lambda x:x['energy'])
        with (OUT/f'assignment_{number:03d}.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(mol,confId=best['cid']))
    record={'number':number,'bits':[0]+list(bits),'tags':{str(n):str(mol.GetAtomWithIdx(ids[n]).GetChiralTag()) for n in sites},'conformers':records,'elapsed_s':time.monotonic()-start}
    with lock:
        with (OUT/'运行记录.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
    if records:print(json.dumps({'assignment':number,'embedded':len(records),'energy':min(r['energy'] for r in records),'converged':sum(r['converged'] for r in records)},ensure_ascii=True),flush=True)
    return record

tasks=list(enumerate(itertools.product([0,1],repeat=7)))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(worker,tasks))
base['rounds'].append({'name':'all_relative_assignments','ETKDGv3_confs_per_assignment':4,'maxIterations':60,'seeds':'20261015 + assignment number','MMFF94_maxIters':1000,'records':records})
base['elapsed_seconds']=time.monotonic()-start
with (OUT/'骨架排列完整记录.json').open('x',encoding='utf-8') as f:json.dump(base,f,ensure_ascii=False,indent=2)
print(json.dumps({'finished':True,'assignments':len(records),'assignments_with_conformers':sum(bool(r['conformers']) for r in records),'seconds':time.monotonic()-start}),flush=True)
