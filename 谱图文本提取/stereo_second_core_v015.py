from pathlib import Path
import sys,json,time
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'立体构型再核验_v015'/'构象比较_另一桥头取向';assert not OUT.exists();OUT.mkdir()
sys.path.insert(0,str(ROOT/'分析工具包'));sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
from rdkit import Chem,RDLogger
from rdkit.Chem import AllChem,rdMolTransforms
RDLogger.DisableLog('rdApp.warning')
old=ROOT/'立体构型再核验_v015'/'构象比较'
base=Chem.MolFromMolBlock((old/'CHI_TETRAHEDRAL_CW_CHI_TETRAHEDRAL_CCW.mol').read_text(encoding='utf-8'),removeHs=True)
ids={a.GetAtomMapNum():a.GetIdx() for a in base.GetAtoms() if a.GetAtomMapNum()}
for n in [8,12]:base.GetAtomWithIdx(ids[n]).InvertChirality()
base.RemoveAllConformers();Chem.AssignStereochemistry(base,force=True,cleanIt=True)
mh=Chem.AddHs(base);hydrogens={n:[a.GetIdx() for a in mh.GetAtomWithIdx(ids[n]).GetNeighbors() if a.GetSymbol()=='H'] for n in ids}
source=(ROOT/'stereo_geometry_v015.py').read_text(encoding='utf-8');start=source.index('def geometry(');end=source.index('\nparams=AllChem.ETKDGv3()',start)
exec(compile(source[start:end],'geometry_helpers','exec'))
allrows={};starttime=time.monotonic()
for sign11 in [Chem.ChiralType.CHI_TETRAHEDRAL_CCW,Chem.ChiralType.CHI_TETRAHEDRAL_CW]:
    for sign13 in [Chem.ChiralType.CHI_TETRAHEDRAL_CCW,Chem.ChiralType.CHI_TETRAHEDRAL_CW]:
        m=Chem.Mol(base);m.GetAtomWithIdx(ids[11]).SetChiralTag(sign11);m.GetAtomWithIdx(ids[13]).SetChiralTag(sign13);Chem.AssignStereochemistry(m,cleanIt=True,force=True)
        label=f'{sign11}_{sign13}';cm=Chem.AddHs(m)
        par=AllChem.ETKDGv3();par.randomSeed=20261016;par.useRandomCoords=True;par.numThreads=4;par.pruneRmsThresh=.12;par.maxIterations=2000
        cids=AllChem.EmbedMultipleConfs(cm,numConfs=36,params=par);opts=AllChem.MMFFOptimizeMoleculeConfs(cm,numThreads=4,maxIters=900)
        rows=[]
        for cid,(status,energy) in zip(cids,opts):
            check,target,signs,sm=geometry(cm,int(cid))
            torsions={f'J_{a}_{b}':float(rdMolTransforms.GetDihedralDeg(cm.GetConformer(int(cid)),hydrogens[a][0],ids[a],ids[b],hydrogens[b][0])) for a,b in [(9,11),(11,12),(12,13)]}
            rows.append({'cid':int(cid),'optimization_status':int(status),'energy_MMFF':float(energy),'primary_NOE_distances_A':check,'oxygenated_H_distances_A':target,'coupled_H_dihedral_deg':torsions,'chiral_tags':signs})
        allrows[label]={'mapped_isomeric_SMILES':Chem.MolToSmiles(m),'conformers':rows}
        if rows:
            best=min(rows,key=lambda r:r['energy_MMFF'])
            with (OUT/f'{label}.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(cm,confId=best['cid']))
            print(label,'best torsions',best['coupled_H_dihedral_deg'],'NOE distances',best['oxygenated_H_distances_A'],flush=True)
with (OUT/'另一桥头取向的四种OH模型.json').open('x',encoding='utf-8') as f:json.dump({'qualification':'The other NOE-compatible core (C8/C12 inverted) is tested because scalar couplings must also check bridgehead geometry. MMFF angles and distances remain model predictions, not measured coordinates.','four_candidates':allrows,'elapsed_seconds':time.monotonic()-starttime},f,ensure_ascii=False,indent=2)
