from pathlib import Path
import sys,json,time,concurrent.futures,threading
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
from rdkit import Chem,RDLogger
from rdkit.Chem import AllChem
RDLogger.DisableLog('rdApp.warning');RDLogger.DisableLog('rdApp.error')
OUT=DATA/'骨架排列核验_v026';source=json.loads((OUT/'骨架排列完整记录.json').read_text(encoding='utf-8'))
parent=Chem.MolFromSmiles(source['parent_mapped_SMILES']);ids={a.GetAtomMapNum():a.GetIdx() for a in parent.GetAtoms() if a.GetAtomMapNum()}
# Reapply tags in the original node order, avoiding order-dependent tag transfer.
original_order=list(range(1,23))+[100]
parent=Chem.RenumberAtoms(parent,[ids[n] for n in original_order]);ids={a.GetAtomMapNum():a.GetIdx() for a in parent.GetAtoms()}
tags=[Chem.ChiralType.CHI_TETRAHEDRAL_CCW,Chem.ChiralType.CHI_TETRAHEDRAL_CW]
missing=[r for r in source['rounds'][0]['records'] if not r['conformers']]
start=time.monotonic();lock=threading.Lock()
def run(r):
    m=Chem.Mol(parent)
    # RenumberAtoms retains original bond ordering. Assign via tagged template SMILES
    # generated in the original graph, rather than assuming neighbor order matches.
    rw=Chem.RWMol()
    graph=json.loads((DATA/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
    local={}
    for node in list(range(1,23))+['N']:
        a=Chem.Atom('N' if node=='N' else 'C');a.SetAtomMapNum(100 if node=='N' else node);local[node]=rw.AddAtom(a)
    for a,b in graph['edges']:
        if a in local and b in local:rw.AddBond(local[a],local[b],Chem.BondType.DOUBLE if {a,b}=={16,17} else Chem.BondType.SINGLE)
    m=rw.GetMol();Chem.SanitizeMol(m)
    for n,bit in zip(source['skeletal_carbon_sites'],r['bits']):m.GetAtomWithIdx(local[n]).SetChiralTag(tags[bit])
    m=Chem.AddHs(m);p=AllChem.ETKDGv3();p.randomSeed=829171+r['number'];p.numThreads=1;p.maxIterations=90;p.useRandomCoords=True;p.pruneRmsThresh=.18
    cids=AllChem.EmbedMultipleConfs(m,numConfs=2,params=p);opts=AllChem.MMFFOptimizeMoleculeConfs(m,numThreads=1,maxIters=1500) if len(cids) else []
    row={'number':r['number'],'conformer_count':len(cids),'energies':[e for s,e in opts]}
    if len(cids):
        best=min(zip(cids,opts),key=lambda x:x[1][1])[0]
        with (OUT/f'retry_{r["number"]:03d}.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(m,confId=int(best)))
        print(json.dumps(row),flush=True)
    with lock:
        with (OUT/'二次起点记录.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
    return row
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(run,missing))
with (OUT/'二次起点复核.json').open('x',encoding='utf-8') as f:json.dump({'attempts':rows,'elapsed_seconds':time.monotonic()-start,'qualification':'Independent random-coordinate retry; failures remain finite sampling outcomes, never proof of topological impossibility.'},f,ensure_ascii=False,indent=2)
print('Independent-start retry completed.',flush=True)
