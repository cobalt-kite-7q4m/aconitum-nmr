from pathlib import Path
import shlex,re,json,sys,hashlib
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'CIF骨架适配_v021';assert not OUT.exists();OUT.mkdir()
sys.path.insert(0,str(ROOT/'分析工具包'));sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
import networkx as nx
path=Path('./Downloads/ja7b07706_si_007.cif')
text=path.read_text(encoding='utf-8');lines=text.splitlines()
def loop(header):
    i=next(i for i,line in enumerate(lines) if line.strip()==header)
    while i>0 and lines[i-1].strip().startswith('_'):i-=1
    fields=[]
    while lines[i].strip().startswith('_'):fields.append(lines[i].strip());i+=1
    tokens=[]
    while i<len(lines) and lines[i].strip() and not lines[i].strip().startswith(('_','loop_',';')):
        tokens+=shlex.split(lines[i]);i+=1
    assert len(tokens)%len(fields)==0
    return [dict(zip(fields,tokens[k:k+len(fields)])) for k in range(0,len(tokens),len(fields))]
def num(v):return float(re.sub(r'\([^)]*\)','',v))
def scalar(name):return num(re.search(r'^'+re.escape(name)+r'\s+([^\s]+)',text,re.M).group(1))
atoms=loop('_atom_site_label');bonds=loop('_geom_bond_atom_site_label_1')
a,b,c=[scalar('_cell_length_'+n) for n in 'abc']
alpha,beta,gamma=np.deg2rad([scalar('_cell_angle_'+n) for n in ['alpha','beta','gamma']])
cx=c*np.cos(beta);cy=c*(np.cos(alpha)-np.cos(beta)*np.cos(gamma))/np.sin(gamma)
cell=np.array([[a,0,0],[b*np.cos(gamma),b*np.sin(gamma),0],[cx,cy,np.sqrt(c*c-cx*cx-cy*cy)]])
xyz={r['_atom_site_label']:np.array([num(r['_atom_site_fract_'+axis]) for axis in 'xyz'])@cell for r in atoms}
symbols={r['_atom_site_label']:r['_atom_site_type_symbol'] for r in atoms}
g=nx.Graph();g.add_nodes_from((label,{'element':symbol}) for label,symbol in symbols.items() if symbol in ['C','N'])
for row in bonds:
    x,y=row['_geom_bond_atom_site_label_1'],row['_geom_bond_atom_site_label_2']
    if x in g and y in g:g.add_edge(x,y)
gc=nx.k_core(g,k=2)
model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
t=nx.Graph();t.add_nodes_from((n,{'element':'C' if isinstance(n,int) else 'N'}) for n in list(range(1,23))+['N'])
t.add_edges_from((x,y) for x,y in model['edges'] if x in t and y in t)
tc=nx.k_core(t,k=2)
matcher=nx.algorithms.isomorphism.GraphMatcher(tc,gc,node_match=lambda x,y:x['element']==y['element'])
maps=list(matcher.isomorphisms_iter())
record={'source_path':str(path),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source_formula':'C24H33NO5','source_carbon_nitrogen_bonds':list(g.edges()),'source_core_atoms':list(gc),'target_core_atoms':list(tc),'source_core_cycle_rank':gc.number_of_edges()-gc.number_of_nodes()+1,'target_core_cycle_rank':tc.number_of_edges()-tc.number_of_nodes()+1,'core_isomorphism_count':len(maps),'mappings':[{str(k):v for k,v in mp.items()} for mp in maps],'source_atoms':[{'label':n,'element':symbols[n],'xyz':xyz[n].tolist()} for n in xyz],'bonds':bonds}
with (OUT/'晶体骨架与题目骨架对应.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({k:record[k] for k in ['source_formula','source_core_atoms','target_core_atoms','source_core_cycle_rank','target_core_cycle_rank','core_isomorphism_count','mappings']},ensure_ascii=True))
