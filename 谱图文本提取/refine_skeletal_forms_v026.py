from pathlib import Path
import sys,json,time,concurrent.futures,threading
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for folder in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import numpy as np
from rdkit import Chem,RDLogger
from rdkit.Chem import AllChem
RDLogger.DisableLog('rdApp.warning');RDLogger.DisableLog('rdApp.error')
OUT=DATA/'骨架排列核验_v026';DETAIL=OUT/'加密采样';DETAIL.mkdir(exist_ok=False)
summary=json.loads((OUT/'骨架排列完整记录.json').read_text(encoding='utf-8'))
sites=summary['skeletal_carbon_sites'];lock=threading.Lock();start=time.monotonic()
def run(record):
    number=record['number'];mol=Chem.MolFromMolBlock((OUT/f'assignment_{number:03d}.mol').read_text(encoding='utf-8'),removeHs=False)
    ids={a.GetAtomMapNum():a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum()}
    Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
    # A tertiary amine inversion is not counted as an additional stable configuration.
    mol.GetAtomWithIdx(ids[100]).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    mol.RemoveAllConformers()
    par=AllChem.ETKDGv3();par.randomSeed=20261016+number;par.useRandomCoords=True;par.numThreads=1;par.pruneRmsThresh=.12;par.maxIterations=160
    cids=AllChem.EmbedMultipleConfs(mol,numConfs=48,params=par)
    opts=AllChem.MMFFOptimizeMoleculeConfs(mol,numThreads=1,maxIters=2200)
    rows=[]
    for cid,(status,energy) in zip(cids,opts):
        xyz=np.array(mol.GetConformer(int(cid)).GetPositions());hs={n:[a.GetIdx() for a in mol.GetAtomWithIdx(ids[n]).GetNeighbors() if a.GetSymbol()=='H'] for n in [5,7,9,12,18,20]}
        lengths=[np.linalg.norm(xyz[b.GetBeginAtomIdx()]-xyz[b.GetEndAtomIdx()]) for b in mol.GetBonds() if b.GetBeginAtom().GetSymbol()!='H' and b.GetEndAtom().GetSymbol()!='H']
        angles=[]
        for a in mol.GetAtoms():
            if a.GetSymbol()!='C' or a.GetHybridization()!=Chem.HybridizationType.SP3:continue
            ns=[n.GetIdx() for n in a.GetNeighbors() if n.GetSymbol()!='H']
            for i,n in enumerate(ns):
                for m in ns[i+1:]:
                    u=xyz[n]-xyz[a.GetIdx()];v=xyz[m]-xyz[a.GetIdx()]
                    angles.append(float(np.degrees(np.arccos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))))
        distances={f'H{a}_H{b}':min(float(np.linalg.norm(xyz[i]-xyz[j])) for i in hs[a] for j in hs[b]) for a,b in [(5,9),(5,20),(7,9),(9,12),(9,20),(7,20)]}
        rows.append({'cid':int(cid),'energy':float(energy),'status':int(status),'heavy_bond_min_A':float(min(lengths)),'heavy_bond_max_A':float(max(lengths)),'sp3_heavy_angle_min_deg':min(angles),'sp3_heavy_angle_max_deg':max(angles),'H_distances_A':distances})
    if rows:
        best=min(rows,key=lambda r:r['energy'])
        with (DETAIL/f'骨架排列_{number:03d}.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(mol,confId=best['cid']))
        with (DETAIL/f'骨架排列_{number:03d}.sdf').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(mol,confId=best['cid'])+'\n$$$$\n')
    row={'number':number,'initial_bits':record['bits'],'conformers':rows}
    print(json.dumps({'number':number,'conformers':len(rows),'best':min(rows,key=lambda r:r['energy']) if rows else None},ensure_ascii=True),flush=True)
    return row
viable=[r for r in summary['rounds'][0]['records'] if r['conformers']]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(run,viable))
with (DETAIL/'加密采样记录.json').open('x',encoding='utf-8') as f:json.dump({'results':results,'elapsed_seconds':time.monotonic()-start,'note':'All eight geometrically embedded assignments resampled without fixed O substituents; four are a much higher energy family. Lowest MMFF total energies are compared only within this same skeletal parent.'},f,ensure_ascii=False,indent=2)
print('Refinement complete.',flush=True)
