from pathlib import Path
from itertools import combinations
import json, time

ROOT=Path(__file__).resolve().parent
source=(ROOT/'enumerate_spectral_connections_v012b.py').read_text(encoding='utf-8')
OUT=ROOT/'无模板连接扩展复核_v012b'
assert not OUT.exists()
OUT.mkdir()
# Import only degree/path/search definitions. The first search and its output are
# not executed; all adjacency arrays are rebuilt from the cases below.
prefix=source[:source.index('\nrecurse()\n')]
prefix=prefix.replace("OUT=ROOT/'无模板连接复核_v012b'\nassert not OUT.exists()\nOUT.mkdir()", "OUT=ROOT/'无模板连接扩展复核_v012b'")
exec(compile(prefix,'spectral_search_definitions','exec'))

base=[('E','T'),('T','Q'),('K','V'),('V','O'),('B','C'),('氮','H'),('氮','I')]
methyl_cases={
 'U-R;R-K':[('U','R'),('R','Q'),('R','I'),('R','K')],
 'U-R;R-J':[('U','R'),('R','Q'),('R','I'),('R','J')],
 'U-R;R-M':[('U','R'),('R','Q'),('R','I'),('R','M')],
 'U-J':[('U','J'),('J','Q'),('J','I'),('J','R')],
 'U-M':[('U','M'),('M','Q'),('M','I'),('M','R')],
}
all_edges=[];case_reports={};global_samples={};grand_total=0;total_nodes=0;oxygen_patterns=0;began=time.monotonic()
for case_number,(case_name,anchor) in enumerate(methyl_cases.items(),1):
    initial=base+anchor
    initial_degree={s:degree[s] for s in names}
    for a,b in initial:initial_degree[a]-=1;initial_degree[b]-=1
    possible=[s for s in names if initial_degree[s]>0 and s not in ['F','G']]
    pairs=list(combinations(possible,2))
    case_total=0;case_nodes=0;patterns=0;girth_witnesses={}
    for left in pairs:
        for right in pairs:
            # F and G are kept as distinct peak labels. No prior chain order.
            if not {'N','P','S'}.issubset(set(left+right)):continue
            rem=[degree[s] for s in names];adj=[0]*n
            edges=initial+[('F',s) for s in left]+[('G',s) for s in right]
            for a,b in edges:
                i=index[a];j=index[b];adj[i]|=1<<j;adj[j]|=1<<i;rem[i]-=1;rem[j]-=1
            if min(rem)<0:continue
            patterns+=1;total=0;visited=0;counts={};samples={}
            recurse()
            case_total+=total;case_nodes+=visited
            for key,record in samples.items():
                grand_key=case_name+';'+key
                if grand_key not in global_samples:
                    record['methyl_case']=case_name
                    record['oxygen_neighbours']={'F':left,'G':right}
                    global_samples[grand_key]=record
                if record['girth']>=5:
                    witness_key=record['branch']
                    if witness_key not in girth_witnesses:
                        girth_witnesses[witness_key]={'oxygen_neighbours':{'F':left,'G':right},'edges':record['edges'],'girth':record['girth']}
    grand_total+=case_total;total_nodes+=case_nodes;oxygen_patterns+=patterns
    case_reports[case_name]={'oxygen_neighbour_patterns_examined':patterns,'labeled_connected_solutions':case_total,'search_nodes':case_nodes,'witnesses_without_3_or_4_membered_rings':girth_witnesses}
    print(json.dumps({'finished_case':case_name,'solutions':case_total,'patterns':patterns,'elapsed_seconds':round(time.monotonic()-began,2)},ensure_ascii=False),flush=True)

report={'scope':'Exhaustive graph completions within the listed degree/fixed-fragment/HMBC-distance model. No natural-product template or prior target graph is read. Oxygenated COSY is imposed only as three region-level OR conditions: N, P and S each contact at least one of F/G. The methyl-to-quaternary-carbon interpretation and the specified 2/3/4-bond HMBC bounds remain explicit assumptions.','completed':True,'degree':degree,'fixed_base_edges':base,'methyl_cases':methyl_cases,'oxygen_region_constraints':{'N':['F','G'],'P':['F','G'],'S':['F','G']},'HMBC_constraints':constraints,'oxygen_neighbour_patterns_examined':oxygen_patterns,'labeled_connected_solutions':grand_total,'search_nodes':total_nodes,'elapsed_seconds':round(time.monotonic()-began,2),'cases':case_reports,'representatives':global_samples,'counts_note':'Labeled adjacency assignments are not a count of chemically distinct structures; peak-label permutations can describe one constitution. Connectedness, formula and geometry are separate checks.'}
with (OUT/'放开含氧链顺序的枚举.json').open('x',encoding='utf-8') as file:json.dump(report,file,ensure_ascii=False,indent=2)
print(json.dumps({k:report[k] for k in ['completed','oxygen_neighbour_patterns_examined','labeled_connected_solutions','search_nodes','elapsed_seconds']},ensure_ascii=False),flush=True)
