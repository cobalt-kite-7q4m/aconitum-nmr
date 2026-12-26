from pathlib import Path

root=Path(__file__).resolve().parent
s=(root/'draw_chemical_schemes_v021e.py').read_text(encoding='utf-8').replace('化学线式图_v021e','化学线式图_v021f')
old="""        if bond.GetBeginAtomIdx()!=a:
            rw=Chem.RWMol(m);rw.RemoveBond(a,b);rw.AddBond(a,b,Chem.BondType.SINGLE);m=rw.GetMol()
    Chem.AssignStereochemistryFrom3D(m,replaceExistingTags=True)
"""
new="""        if bond.GetBeginAtomIdx()!=a:
            orders={i:[n.GetIdx() for n in m.GetAtomWithIdx(i).GetNeighbors()] for i in (a,b)}
            rw=Chem.RWMol(m);rw.RemoveBond(a,b);rw.AddBond(a,b,Chem.BondType.SINGLE);m=rw.GetMol()
            for i,oldorder in orders.items():
                atom=m.GetAtomWithIdx(i)
                now=[n.GetIdx() for n in atom.GetNeighbors()]
                perm=[oldorder.index(n) for n in now]
                parity=sum(perm[j]>perm[k] for j in range(len(perm)) for k in range(j+1,len(perm)))%2
                if parity:atom.InvertChirality()
"""
assert old in s
s=s.replace(old,new)
old="""    assert Chem.MolToSmiles(Chem.RemoveHs(parsed[0]),isomericSmiles=False)==Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=False),name
    return path
"""
new="""    assert Chem.MolToSmiles(Chem.RemoveHs(parsed[0]),isomericSmiles=False)==Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=False),name
    reference=Chem.RemoveHs(full)
    for atom in reference.GetAtoms():atom.SetAtomMapNum(0)
    matches=reference.GetSubstructMatches(parsed[0],useChirality=True,uniquify=False)
    assert matches, 'Native stereochemistry mismatch: '+name
    return path
"""
assert old in s
s=s.replace(old,new)
target=root/'draw_chemical_schemes_v021f.py'
with target.open('x',encoding='utf-8') as f:f.write(s)
print('Prepared a separate drawing revision with native stereochemistry checks.')
