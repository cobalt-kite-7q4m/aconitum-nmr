from pathlib import Path
import json,sys,time

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'无模板候选核验_v012b'
assert not OUT.exists()
OUT.mkdir()
source=(ROOT/'enumerate_spectral_connections_v012b.py').read_text(encoding='utf-8')
prefix=source[:source.index('\nrecurse()\n')]
prefix=prefix.replace("OUT=ROOT/'无模板连接复核_v012b'\nassert not OUT.exists()\nOUT.mkdir()","OUT=ROOT/'无模板候选核验_v012b'")
exec(compile(prefix,'search_for_sensitivity','exec'))
fixed_saved=list(fixed);compiled_saved=list(compiled)
def solve(extra=(),relaxed=False,selected=None):
    global adj,rem,compiled,total,visited,counts,samples
    rem=[degree[s] for s in names];adj=[0]*n
    for a,b in fixed_saved+list(extra):
        i=index[a];j=index[b]
        if adj[i]&(1<<j):continue
        adj[i]|=1<<j;adj[j]|=1<<i;rem[i]-=1;rem[j]-=1
    if min(rem)<0:return {'solutions':0,'reason':'degree_overrun','samples':{}}
    compiled=[(a,bs,3 if relaxed else d) for a,bs,d in compiled_saved] if selected is None else selected
    total=0;visited=0;counts={};samples={}
    recurse()
    return {'solutions':total,'search_nodes':visited,'branch_counts':counts.copy(),'samples':samples.copy()}

tests={}
for edge in [('H','K'),('H','O'),('H','V'),('B','D'),('B','E'),('B','N'),('B','O'),('B','P'),('E','J'),('E','M')]:
    tests['-'.join(edge)]=solve([edge])
    print('-'.join(edge),tests['-'.join(edge)]['solutions'],flush=True)
tests['H-K+H-O']=solve([('H','K'),('H','O')])
# A single FOUR-bond interpretation may change the exclusion of B-E.
relaxed_e51=[(a,bs,3 if i==0 else d) for i,(a,bs,d) in enumerate(compiled_saved)]
tests['B-E;E-to-51-allows-4-bonds']=solve([('B','E')],selected=relaxed_e51)
tests['all-main-HMBC-allows-4-bonds']=solve(relaxed=True)

sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
baseline=json.loads((ROOT/'无模板连接复核_v012b'/'有限连接枚举.json').read_text(encoding='utf-8'))
chosen={k:v for k,v in baseline['representatives'].items() if v['girth']>=5}
def molecule(core_edges):
    atoms=list('ABCDEFGHIJKLMNOPQRSTUVWX')+['氮','酯氧','羰氧','OD','OF','OG']
    rw=Chem.RWMol();ix={}
    for label in atoms:
        symbol='N' if label=='氮' else ('O' if label in ['酯氧','羰氧','OD','OF','OG'] else 'C')
        atom=Chem.Atom(symbol);ix[label]=rw.AddAtom(atom)
    external=[('氮','L'),('L','X'),('E','酯氧'),('酯氧','A'),('A','羰氧'),('A','W'),('D','OD'),('F','OF'),('G','OG')]
    for a,b in list(core_edges)+external:
        kind=Chem.BondType.DOUBLE if frozenset((a,b)) in [frozenset(('B','C')),frozenset(('A','羰氧'))] else Chem.BondType.SINGLE
        rw.AddBond(ix[a],ix[b],kind)
    mol=rw.GetMol();Chem.SanitizeMol(mol)
    assert rdMolDescriptors.CalcMolFormula(mol)=='C24H35NO5'
    h={label:mol.GetAtomWithIdx(ix[label]).GetTotalNumHs() for label in 'ABCDEFGHIJKLMNOPQRSTUVWX'}
    assert sum(h.values())==32
    assert len(core_edges)==26
    return mol,{'formula':rdMolDescriptors.CalcMolFormula(mol),'carbon_bound_H':sum(h.values()),'carbon_H_by_label':h,'constitutional_SMILES':Chem.MolToSmiles(mol),'heavy_atoms':mol.GetNumAtoms(),'adjacencies':mol.GetNumBonds(),'independent_rings':mol.GetNumBonds()-mol.GetNumAtoms()+1}

witnesses={}
for key,record in chosen.items():
    mol,check=molecule(record['edges'])
    witnesses[key]={'edges':record['edges'],'girth':record['girth'],**check,'distance_check':record['distances']}
assert len(witnesses)==2
assert len({w['constitutional_SMILES'] for w in witnesses.values()})==2
with (OUT/'候选连接排除与敏感性.json').open('x',encoding='utf-8') as file:
    json.dump({'scope':'Each feasibility test is conditional on the stronger fixed oxygenated chain and methyl neighbourhood. Zero solutions are not unconditional chemical exclusions. Four-bond sensitivity changes a specific stated distance bound.','edge_tests':tests,'two_constitutionally_distinct_witnesses':witnesses,'geometry_note':'Valence/formula/girth are checked. NOESY distances and conformational feasibility have not been used as graph constraints; these are planar witnesses, not established full stereostructures.'},file,ensure_ascii=False,indent=2)
print(json.dumps({'edge_counts':{k:v['solutions'] for k,v in tests.items()},'constitutionally_distinct_witnesses':2},ensure_ascii=False),flush=True)
