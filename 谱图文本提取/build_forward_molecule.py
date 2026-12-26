from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'后续正推核验'
sys.path.insert(0,str(OUT/'分子绘图工具'))
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
import networkx as nx

core_edges=[(1,2),(2,3),(3,4),(4,5),(5,10),(10,1),(5,6),(6,7),(7,20),(20,10),(7,8),(8,9),(9,10),(9,11),(11,12),(12,13),(13,14),(14,8),(8,15),(15,16),(16,12),(16,17),(4,18),(4,19),(19,'N'),('N',20),('N',21),(21,22)]
additional=[(1,'OAc'),('OAc',23),(23,'Ocarbonyl'),(23,24),(11,'O11'),(13,'O13'),(15,'O15')]
atom_names=list(range(1,25))+['N','OAc','Ocarbonyl','O11','O13','O15']
rw=Chem.RWMol();ix={}
for name in atom_names:
    symbol='C' if isinstance(name,int) else ('N' if name=='N' else 'O')
    atom=Chem.Atom(symbol)
    if isinstance(name,int):atom.SetAtomMapNum(name)
    ix[name]=rw.AddAtom(atom)
for a,b in core_edges+additional:
    bt=Chem.BondType.DOUBLE if (a,b) in [(16,17),(23,'Ocarbonyl')] else Chem.BondType.SINGLE
    rw.AddBond(ix[a],ix[b],bt)
mol=rw.GetMol();Chem.SanitizeMol(mol)
graph=nx.Graph();graph.add_nodes_from(atom_names);graph.add_edges_from(core_edges+additional)
carbon_H={str(name):mol.GetAtomWithIdx(ix[name]).GetTotalNumHs() for name in range(1,25)}
types={h:sum(value==h for value in carbon_H.values()) for h in [0,1,2,3]}
formula=rdMolDescriptors.CalcMolFormula(mol)
assert formula=='C24H35NO5',formula
assert types=={0:5,1:9,2:7,3:3},types
assert sum(carbon_H.values())==32
assert graph.number_of_edges()-graph.number_of_nodes()+nx.number_connected_components(graph)==6
mapping={'A':23,'B':16,'C':17,'D':15,'E':1,'F':13,'G':11,'H':20,'I':19,'J':8,'K':5,'L':21,'M':10,'N':9,'O':7,'P':12,'Q':3,'R':4,'S':14,'T':2,'U':18,'V':6,'W':24,'X':22}
report={'formula':formula,'carbon_type_counts':types,'carbon_hydrogens':carbon_H,'O_H':{name:mol.GetAtomWithIdx(ix[name]).GetTotalNumHs() for name in ['O11','O13','O15']},'N_degree':mol.GetAtomWithIdx(ix['N']).GetDegree(),'N_H':mol.GetAtomWithIdx(ix['N']).GetTotalNumHs(),'independent_rings':6,'edges':core_edges+additional,'letter_to_structural_number':mapping,'cycle_basis':nx.cycle_basis(graph),'planar_atom_mapped_SMILES':Chem.MolToSmiles(mol),'qualification':'This verifies the proposed connection model for valence, formula, hydrogen counts and cycle rank. Its input bonds are inferred/modelled connections, not a claim that every bond is an individually resolved crosspeak.'}
target=OUT/'完整连接与价态核验.json'
if target.exists():
    assert json.loads(target.read_text(encoding='utf-8'))==json.loads(json.dumps(report))
else:
    with target.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
with (OUT/'完整平面连接模型.mol').open('x',encoding='utf-8') as f:f.write(Chem.MolToMolBlock(mol))
print(json.dumps(report,ensure_ascii=False,indent=2))
