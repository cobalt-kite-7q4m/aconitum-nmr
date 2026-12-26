from pathlib import Path
import sys,json,time
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'立体构型再核验_v015'/'构象比较';assert not OUT.exists();OUT.mkdir()
sys.path.insert(0,str(ROOT/'分析工具包'));sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
from rdkit import Chem,RDLogger
from rdkit.Chem import AllChem,rdMolDescriptors
RDLogger.DisableLog('rdApp.warning')
model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
mol=Chem.MolFromSmiles(model['planar_atom_mapped_SMILES'])
ids={a.GetAtomMapNum():a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum()}
oxygen={n:next(a.GetIdx() for a in mol.GetAtomWithIdx(ids[n]).GetNeighbors() if a.GetSymbol()=='O') for n in [1,11,13,15]}
positions={1:(-1.2,.7),2:(-2,.2),3:(-2,-.9),4:(-1.2,-1.4),5:(-.4,-.9),6:(.4,-1.4),7:(1.2,-.9),8:(1.2,.2),9:(.4,.7),10:(-.4,.2),11:(.4,1.8),12:(1.2,2.3),13:(.75,3.4),14:(.75,1),15:(2,.7),16:(2,1.8),17:(2.9,2.3),18:(-.45,-2.1),19:(-1.9,-2.05),20:(-.4,1.3),21:(-2.55,-.4),22:(-3.2,.5),23:(-2,2.3),24:(-2.8,1.85)}
conf=Chem.Conformer(mol.GetNumAtoms());conf.Set3D(False)
for n,idx in ids.items():conf.SetAtomPosition(idx,(*positions[n],0))
for n,xy in [(1,(-1.2,1.9)),(11,(0,2.2)),(13,(1.5,3.9)),(15,(2.7,.2))]:conf.SetAtomPosition(oxygen[n],(*xy,0))
for a in mol.GetAtoms():
    if a.GetSymbol()=='N':conf.SetAtomPosition(a.GetIdx(),(-1.25,-.15,0))
    elif a.GetSymbol()=='O' and a.GetIdx() not in oxygen.values():conf.SetAtomPosition(a.GetIdx(),(-2,3.3,0))
mol.AddConformer(conf)
# These are the v014 relative assignments and the beta-side convention only.
for n,to,kind in [(1,oxygen[1],Chem.BondDir.BEGINDASH),(4,ids[18],Chem.BondDir.BEGINWEDGE),(15,oxygen[15],Chem.BondDir.BEGINWEDGE)]:
    bond=mol.GetBondBetweenAtoms(ids[n],to)
    if bond.GetBeginAtomIdx()!=ids[n]:
        rw=Chem.RWMol(mol);rw.RemoveBond(ids[n],to);rw.AddBond(ids[n],to,Chem.BondType.SINGLE);mol=rw.GetMol();bond=mol.GetBondBetweenAtoms(ids[n],to)
    bond.SetBondDir(kind)
Chem.AssignChiralTypesFromBondDirs(mol)
Chem.AssignStereochemistry(mol,cleanIt=True,force=True)
reference={str(n):str(mol.GetAtomWithIdx(ids[n]).GetChiralTag()) for n in [1,4,15]}
for b in mol.GetBonds():b.SetBondDir(Chem.BondDir.NONE)
mol.RemoveAllConformers();mh=Chem.AddHs(mol)
hydrogens={n:[a.GetIdx() for a in mh.GetAtomWithIdx(ids[n]).GetNeighbors() if a.GetSymbol()=='H'] for n in ids}

def geometry(m,cid):
    xyz=np.asarray(m.GetConformer(cid).GetPositions())
    def d(a,b):return float(np.linalg.norm(xyz[a]-xyz[b]))
    def minimum(a,b):return min(d(x,y) for x in hydrogens[a] for y in hydrogens[b])
    alk=hydrogens[17]
    h15=hydrogens[15][0];h12=hydrogens[12][0]
    # H15→one exomethylene H and H12→the other are resolved positive regions.
    different_alkene=min(max(d(h15,alk[0]),d(h12,alk[1])),max(d(h15,alk[1]),d(h12,alk[0])))
    checks={'H1_H5':minimum(1,5),'H1_H9':minimum(1,9),'H5_H9':minimum(5,9),'Me18_H5':minimum(18,5),'H15_H7_or_H2':min(minimum(15,7),minimum(15,2)),'H15_H14_or_Me22':min(minimum(15,14),minimum(15,22)),'H15_and_H12_to_different_H17':different_alkene}
    target={'H11_H20':minimum(11,20),'H13_H20':minimum(13,20),'H11_H17_min':minimum(11,17),'H13_H17_min':minimum(13,17),'H11_H9':minimum(11,9),'H13_H9':minimum(13,9),'H11_H12':minimum(11,12),'H13_H12':minimum(13,12)}
    sm=Chem.Mol(m);Chem.AssignStereochemistryFrom3D(sm,confId=cid,replaceExistingTags=True);Chem.AssignStereochemistry(sm,force=True)
    signs={str(n):str(sm.GetAtomWithIdx(ids[n]).GetChiralTag()) for n in [1,4,5,7,8,9,10,11,12,13,15,20]}
    return checks,target,signs,sm

params=AllChem.ETKDGv3();params.randomSeed=20261014;params.numThreads=4;params.useRandomCoords=True;params.pruneRmsThresh=.18
params.maxIterations=2000
start=time.monotonic();cids=AllChem.EmbedMultipleConfs(mh,numConfs=160,params=params)
print('Embedded',len(cids),'initial conformers.',flush=True)
opts=AllChem.MMFFOptimizeMoleculeConfs(mh,numThreads=4,maxIters=700)
records=[];groups={};example_mols={}
core_sites=[1,4,5,7,8,9,10,12,15,20]
for cid,(status,energy) in zip(cids,opts):
    check,target,signs,sm=geometry(mh,int(cid))
    key=';'.join(f'{n}:{signs[str(n)]}' for n in core_sites)
    item={'cid':int(cid),'energy_MMFF':float(energy),'optimization_status':int(status),'primary_NOE_distances_A':check,'oxygenated_H_distances_A':target,'chiral_tags':signs,'core_group':key}
    records.append(item);groups.setdefault(key,[]).append(item)
    if key not in example_mols:example_mols[key]=sm
eligible=[r for r in records if max(r['primary_NOE_distances_A'].values())<3.8 and r['optimization_status']==0]
chosen=min(eligible,key=lambda r:r['energy_MMFF']) if eligible else min(records,key=lambda r:(max(r['primary_NOE_distances_A'].values()),r['energy_MMFF']))
chosenmol=Chem.RemoveHs(example_mols[chosen['core_group']]);chosenmol.RemoveAllConformers()
for n in [11,13]:chosenmol.GetAtomWithIdx(ids[n]).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
candidate_records={}
for sign11 in [Chem.ChiralType.CHI_TETRAHEDRAL_CCW,Chem.ChiralType.CHI_TETRAHEDRAL_CW]:
    for sign13 in [Chem.ChiralType.CHI_TETRAHEDRAL_CCW,Chem.ChiralType.CHI_TETRAHEDRAL_CW]:
        candidate=Chem.Mol(chosenmol);candidate.GetAtomWithIdx(ids[11]).SetChiralTag(sign11);candidate.GetAtomWithIdx(ids[13]).SetChiralTag(sign13)
        Chem.AssignStereochemistry(candidate,cleanIt=True,force=True)
        label=f'{sign11}_{sign13}';cm=Chem.AddHs(candidate)
        par=AllChem.ETKDGv3();par.randomSeed=20261015;par.useRandomCoords=True;par.numThreads=4;par.pruneRmsThresh=.12;par.maxIterations=2000
        ccids=AllChem.EmbedMultipleConfs(cm,numConfs=36,params=par)
        opt=AllChem.MMFFOptimizeMoleculeConfs(cm,numThreads=4,maxIters=900)
        rows=[]
        for cid,(status,energy) in zip(ccids,opt):
            check,target,signs,sm=geometry(cm,int(cid));rows.append({'cid':int(cid),'energy_MMFF':float(energy),'optimization_status':int(status),'primary_NOE_distances_A':check,'oxygenated_H_distances_A':target,'chiral_tags':signs})
        candidate_records[label]={'mapped_isomeric_SMILES':Chem.MolToSmiles(candidate),'conformers':rows}
        if rows:
            best=min(rows,key=lambda r:r['energy_MMFF']);block=Chem.MolToMolBlock(cm,confId=best['cid'])
            with (OUT/f'{label}.mol').open('x',encoding='utf-8') as f:f.write(block)
        print('Candidate',label,'conformers',len(rows),'best distances',min(rows,key=lambda r:r['energy_MMFF'])['oxygenated_H_distances_A'] if rows else None,flush=True)
report={'qualification':'Exploratory MMFF conformers from the spectrum-derived planar graph. Only v014 C1/C15 relative faces and C18 reference are fixed initially. Primary resolved/region-level positive NOEs select a core before the four C11/C13 combinations. NOE intensities, spin diffusion, solvent and experimental conformations are not fitted. A chosen core and distance threshold remain assumptions; this is not a new experimental stereochemical determination.','reference_chiral_tags_from_v014_faces':reference,'initial_conformers':records,'core_groups_count':len(groups),'primary_NOE_eligible_count':len(eligible),'chosen_core':chosen,'four_candidates':candidate_records,'elapsed_seconds':time.monotonic()-start}
with (OUT/'四种含氧位点构型的构象比较.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('Finished geometry comparison in',round(time.monotonic()-start,1),'s.',flush=True)
