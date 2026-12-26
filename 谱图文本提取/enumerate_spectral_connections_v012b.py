from pathlib import Path
from itertools import combinations
from collections import deque
import json, sys, time

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'无模板连接复核_v012b'
assert not OUT.exists()
OUT.mkdir()
names=list('BCDEFGHIJKMNOPQRSTUV')+['氮']
index={s:i for i,s in enumerate(names)}
degree={'B':3,'C':1,'D':2,'E':2,'F':2,'G':2,'H':3,'I':2,'J':4,'K':3,'M':4,'N':3,'O':3,'P':3,'Q':2,'R':4,'S':2,'T':2,'U':1,'V':2,'氮':2}
# This finite audit deliberately retains the original proposed methyl neighbourhood
# and oxygenated-chain order as EXTRA assumptions. No scaffold/name is supplied.
fixed=[('E','T'),('T','Q'),('K','V'),('V','O'),('B','C'),('氮','H'),('氮','I'),('U','R'),('R','Q'),('R','I'),('R','K'),('N','G'),('G','P'),('P','F'),('F','S')]
constraints=[
 ('E',['J','K','M'],2,'5.27 H → 50–52 ppm 区域'),
 ('E',['N','O','P'],2,'5.27 H → 44 ppm 区域'),
 ('E',['F','G','H'],2,'5.27 H → 66–69 ppm 区域'),
 ('H',['V'],2,'3.37 H → 23.5 ppm 区域'),
 ('H',['J','K','M'],2,'3.37 H → 50–52 ppm 区域'),
 ('C',['D','E'],2,'5.13 烯氢 → 75–77 ppm 区域'),
 ('C',['N','O','P'],2,'5.13 烯氢 → 44 ppm 区域'),
 ('N',['D','E'],2,'1.65 H → 75–77 ppm 区域'),
 ('N',['S'],2,'1.65 H → 31.8 ppm 区域'),
 ('N',['J','K','M'],2,'1.65 H → 50–52 ppm 区域'),
 ('S',['D','E'],2,'1.90 H → 75–77 ppm 区域'),
 ('S',['J','K','M'],2,'1.90 H → 50–52 ppm 区域'),
 ('S',['N','O','P'],2,'1.90 H → 44 ppm 区域'),
 ('S',['B'],3,'1.90 H → 154 ppm 区域；允许四键传递'),
]
# The H-to-51 ppm region also contains the external N-ethyl carbon L.
# H-N-L is already a 3-bond path, so this is not a separate bridgehead condition.
constraints=[row for row in constraints if row[0:2]!=('H',['J','K','M'])]
compiled=[(index[a],sum(1<<index[b] for b in bs),distance) for a,bs,distance,description in constraints]
n=len(names);all_mask=(1<<n)-1
adj=[0]*n;rem=[degree[s] for s in names]
for a,b in fixed:
    i=index[a];j=index[b];adj[i]|=1<<j;adj[j]|=1<<i;rem[i]-=1;rem[j]-=1

def reaches(a,targets,limit,graph):
    front=1<<a;seen=front
    for _ in range(limit):
        nxt=0
        while front:
            bit=front & -front;front-=bit;nxt|=graph[bit.bit_length()-1]
        if nxt & targets:return True
        front=nxt & ~seen;seen|=nxt
    return False

def distance(a,b,graph):
    if a==b:return 0
    front=1<<a;seen=front
    for d in range(1,n):
        nxt=0
        while front:
            bit=front & -front;front-=bit;nxt|=graph[bit.bit_length()-1]
        if nxt&(1<<b):return d
        front=nxt & ~seen;seen|=nxt
        if not front:return None

counts={};samples={};total=0;visited=0;start=time.monotonic()
def final():
    global total
    if not all(reaches(a,bs,d,adj) for a,bs,d in compiled):return
    if any(distance(0,i,adj) is None for i in range(n)):return
    total+=1
    h=index['H'];bridge=('K' if adj[h]&(1<<index['K']) else '')+('O' if adj[h]&(1<<index['O']) else '')
    b=index['B'];db='D' if adj[b]&(1<<index['D']) else ('E' if adj[b]&(1<<index['E']) else 'neither')
    key=f'H-{bridge};B-{db}'
    counts[key]=counts.get(key,0)+1
    edges=[(names[i],names[j]) for i in range(n) for j in range(i+1,n) if adj[i]&(1<<j)]
    # Find short cycles by removing each edge and measuring the remaining path.
    girth=n+1
    for i in range(n):
        for j in range(i+1,n):
            if adj[i]&(1<<j):
                adj[i]^=1<<j;adj[j]^=1<<i
                d=distance(i,j,adj)
                if d is not None:girth=min(girth,d+1)
                adj[i]^=1<<j;adj[j]^=1<<i
    sample_key=key+f';girth={girth}'
    if sample_key not in samples:
        samples[sample_key]={'edges':edges,'girth':girth,'branch':key,'distances':[{'H_carbon':a,'C_region':bs,'max_C_graph_distance':d,'shortest':min(distance(index[a],index[b],adj) for b in bs),'description':description} for a,bs,d,description in constraints]}

def recurse():
    global visited
    visited+=1
    active=[i for i,r in enumerate(rem) if r]
    if not active:final();return
    active_mask=sum(1<<i for i in active)
    optimistic=[adj[i] | ((active_mask & ~(1<<i)) if rem[i] else 0) for i in range(n)]
    if not all(reaches(a,bs,d,optimistic) for a,bs,d in compiled):return
    choices={i:[j for j in active if j!=i and not adj[i]&(1<<j)] for i in active}
    if any(len(choices[i])<rem[i] for i in active):return
    # Complete one atom at a time; this produces every simple completion once.
    i=min(active,key=lambda k:(len(choices[k])-rem[k],-rem[k],k))
    r=rem[i];rem[i]=0
    for partners in combinations(choices[i],r):
        for j in partners:adj[i]|=1<<j;adj[j]|=1<<i;rem[j]-=1
        recurse()
        for j in partners:adj[i]^=1<<j;adj[j]^=1<<i;rem[j]+=1
    rem[i]=r

recurse()
elapsed=time.monotonic()-start
report={'scope':'Exhaustive simple graph completions of the explicitly listed fixed fragments and distance bounds; the disputed oxygenated chain and methyl neighbourhood are retained as extra assumptions, not proved from overlapped COSY. No natural-product template, compound name, literature structure, or pre-existing target graph is an input.','node_names':names,'degree':degree,'fixed_edges':fixed,'constraints':constraints,'carbon_graph_distance_note':'HMBC H-C...C traverses one more bond than the distance between the proton-bearing carbon and target carbon. Main-region bounds here use 2/3 bonds; S-to-B explicitly permits 4. These bounds are an interpretation, not universal rules for all HMBC peaks.','completed':True,'elapsed_seconds':round(elapsed,2),'search_nodes':visited,'labeled_connected_solutions':total,'branch_counts':counts,'representatives':samples}
with (OUT/'有限连接枚举.json').open('x',encoding='utf-8') as file:json.dump(report,file,ensure_ascii=False,indent=2)
print(json.dumps({k:report[k] for k in ['completed','elapsed_seconds','search_nodes','labeled_connected_solutions','branch_counts']},ensure_ascii=False),flush=True)
print('Representatives:',list(samples),flush=True)
