from pathlib import Path
import sys,json,hashlib,shutil,math
ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'谱图文本提取'
for p in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/p))
import numpy as np
import gemmi
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.colors import to_rgb

OLD=ROOT/'解谱作业_正推稿'/'CIF验收_v002';OUT=OLD.parent/'CIF显示优化_v005'
assert not OUT.exists()
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.iterdir() if p.is_file()}
path=OLD/'本题分子_近似三维模型_完整坐标_v002.cif'
block=gemmi.cif.read_string(path.read_text(encoding='ascii')).sole_block()
table=list(block.find(['_atom_site_label','_atom_site_type_symbol','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_chemical_conn_number']))
atoms=[{'label':r[0],'element':r[1],'xyz':[float(r[j])*20-10 for j in (2,3,4)],'connection':int(r[5])} for r in table]
byid={a['connection']:i for i,a in enumerate(atoms)}
bonds=[{'a':byid[int(r[0])],'b':byid[int(r[1])],'order':2 if r[2]=='doub' else 1} for r in block.find(['_chemical_conn_bond_atom_1','_chemical_conn_bond_atom_2','_chemical_conn_bond_type'])]
xyz=np.array([a['xyz'] for a in atoms]);heavy=[i for i,a in enumerate(atoms) if a['element']!='H']
edges=[(b['a'],b['b']) for b in bonds if b['a'] in heavy and b['b'] in heavy]
center=xyz[heavy].mean(axis=0);xyz-=center
N=len(heavy);heavyxyz=xyz[heavy];hlut={old:i for i,old in enumerate(heavy)}
ei=np.array([(hlut[a],hlut[b]) for a,b in edges]);pair=np.triu_indices(N,1)

def camera(direction):
    d=np.array(direction,dtype=float);d/=np.linalg.norm(d)
    up=np.array([0.,0.,1.]) if abs(d[2])<.9 else np.array([0.,1.,0.])
    right=np.cross(up,d);right/=np.linalg.norm(right);upper=np.cross(d,right)
    return np.column_stack([right,upper,d])

def score(rotation):
    p=heavyxyz@rotation;q=p[:,:2]
    distances=np.linalg.norm(q[pair[0]]-q[pair[1]],axis=1)
    score=float(np.sum(np.maximum(0,.48-distances)**2)*38)
    v=q[ei[:,1]]-q[ei[:,0]];lengths=np.linalg.norm(v,axis=1)
    score+=float(np.sum(np.maximum(0,.65-lengths)**2)*14)
    # Penalise an unrelated atom hiding behind the interior of a projected bond.
    for k,(a,b) in enumerate(ei):
        vv=v[k];t=((q-q[a])@vv)/(vv@vv)
        dist=np.linalg.norm(q-(q[a]+t[:,None]*vv),axis=1)
        eligible=(t>.13)&(t<.87);eligible[[a,b]]=False
        score+=float(np.sum(np.maximum(0,.20-dist[eligible])**2)*20)
    # Shallow crossings are harder to read than isolated transverse crossings.
    for i,(a,b) in enumerate(ei):
        vv=q[b]-q[a]
        for c,d in ei[i+1:]:
            if len({int(a),int(b),int(c),int(d)})<4:continue
            ww=q[d]-q[c];den=vv[0]*ww[1]-vv[1]*ww[0]
            if abs(den)<1e-8:continue
            delta=q[c]-q[a]
            t=(delta[0]*ww[1]-delta[1]*ww[0])/den;u=(delta[0]*vv[1]-delta[1]*vv[0])/den
            if .08<t<.92 and .08<u<.92:
                sine=abs(den)/np.linalg.norm(vv)/np.linalg.norm(ww)
                score+=.07+.32*(1-sine)**2
    return score

options=[]
for k in range(340):
    z=1-2*(k+.5)/340;theta=k*np.pi*(3-np.sqrt(5));radius=np.sqrt(1-z*z)
    direction=np.array([radius*np.cos(theta),radius*np.sin(theta),z]);rotation=camera(direction)
    options.append((score(rotation),rotation,direction))
options.sort(key=lambda x:x[0]);first=options[0]
second=min((x for x in options if .05<abs(x[2]@first[2])<.55),key=lambda x:x[0])
views=[]
for entry in (first,second):
    rotation=entry[1].copy()
    projected=heavyxyz@rotation
    _,_,principal=np.linalg.svd(projected[:,:2],full_matrices=False)
    # A proper in-plane rotation gives a wider landscape view while retaining handedness.
    angle=math.atan2(principal[0,1],principal[0,0])
    roll=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]])
    rotation=rotation@roll
    if (xyz[next(i for i,a in enumerate(atoms) if a['label']=='C18')]@rotation)[1]<0:
        rotation=rotation@np.diag([-1.,-1.,1.])
    assert np.linalg.det(rotation)>.999999
    views.append(rotation)

OUT.mkdir()
default=xyz@views[0]
rotated_paths=[]
for name in ['完整坐标','简洁展示']:
    p=OLD/f'本题分子_近似三维模型_{name}_v002.cif'
    document=gemmi.cif.read_string(p.read_text(encoding='ascii'));b=document.sole_block()
    rows=b.find(['_atom_site_label','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_Cartn_x','_atom_site_Cartn_y','_atom_site_Cartn_z'])
    lookup={a['label']:i for i,a in enumerate(atoms)}
    for row in rows:
        pxyz=default[lookup[row[0]]]+10
        for j in range(3):row[j+1]=f'{pxyz[j]/20:.9f}';row[j+4]=f'{pxyz[j]:.7f}'
    b.set_pair('_audit_creation_method',"'Computed molecular model; proper rigid rotation for a clearer view'")
    dest=OUT/f'本题分子_观察方向优化_{name}_v005.cif'
    with dest.open('x',encoding='ascii') as f:f.write(document.as_string())
    rebuilt=gemmi.cif.read_string(dest.read_text(encoding='ascii')).sole_block()
    ss=gemmi.make_small_structure_from_block(rebuilt)
    assert len(ss.sites)==(65 if name=='完整坐标' else 33)
    returned={s.label:np.array([s.fract.x,s.fract.y,s.fract.z])*20-10 for s in ss.sites}
    for a,c in edges:
        assert abs(np.linalg.norm(returned[atoms[a]['label']]-returned[atoms[c]['label']])-np.linalg.norm(xyz[a]-xyz[c]))<5e-8
    rotated_paths.append(dest)

palette={'C':'#536170','N':'#2478b2','O':'#cc4651','H':'#edf1f5'}
radii={'C':.095,'N':.105,'O':.115,'H':.055}
keylabels=['C1','C11','C13','C15','C17','C18','C20']
plt.rcParams.update({'font.family':'Arial','svg.fonttype':'path'})

def draw_model(ax,rotation):
    p=xyz@rotation;objects=[];low,high=p[heavy,2].min(),p[heavy,2].max()
    def intervals(index,a,c):
        start,end=p[a],p[c];v=end[:2]-start[:2];length=np.linalg.norm(v)
        cuts=[(0,radii[atoms[a]['element']]/length),(1-radii[atoms[c]['element']]/length,1)]
        for j,(u,w) in enumerate(edges):
            if j==index or len({a,c,u,w})<4:continue
            delta=p[u,:2]-start[:2];other=p[w,:2]-p[u,:2]
            den=v[0]*other[1]-v[1]*other[0]
            if abs(den)<1e-9:continue
            t=(delta[0]*other[1]-delta[1]*other[0])/den
            h=(delta[0]*v[1]-delta[1]*v[0])/den
            if 0<t<1 and 0<h<1:
                z=start[2]+t*(end[2]-start[2]);zo=p[u,2]+h*(p[w,2]-p[u,2])
                if z<zo:cuts.append((t-.055/length,t+.055/length))
        for i in heavy:
            if i in (a,c):continue
            t=((p[i,:2]-start[:2])@v)/(length*length)
            if not 0<t<1:continue
            distance=np.linalg.norm(p[i,:2]-(start[:2]+t*v));r=radii[atoms[i]['element']]*1.04
            if distance<r and p[i,2]>start[2]+t*(end[2]-start[2]):
                half=np.sqrt(r*r-distance*distance)/length;cuts.append((t-half,t+half))
        merged=[]
        for a0,b0 in sorted((max(0,a0),min(1,b0)) for a0,b0 in cuts):
            if merged and a0<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b0))
            else:merged.append((a0,b0))
        return [(merged[j][1],merged[j+1][0]) for j in range(len(merged)-1) if merged[j][1]<merged[j+1][0]]
    for edgeindex,(a,c) in enumerate(edges):
        b=next(b for b in bonds if {b['a'],b['b']}=={a,c})
        start,end=p[a],p[c];v=end[:2]-start[:2]
        perpendicular=np.array([-v[1],v[0]])/np.linalg.norm(v)
        offsets=[np.zeros(2)] if b['order']==1 else [-.045*perpendicular,.045*perpendicular]
        for offset in offsets:
            for t0,t1 in intervals(edgeindex,a,c):
                count=max(2,int((t1-t0)*32))
                for k in range(count):
                    lo=t0+(t1-t0)*k/count;hi=t0+(t1-t0)*(k+1)/count
                    u=start+(end-start)*lo;v1=start+(end-start)*hi
                    label=atoms[a if (lo+hi)/2<.5 else c]['element']
                    objects.append(((u[2]+v1[2])/2,'bond',(u[:2]+offset,v1[:2]+offset,label)))
    for i in heavy:objects.append((p[i,2],'atom',i))
    for layer,(depth,kind,item) in enumerate(sorted(objects,key=lambda x:x[0]),10):
        shading=.80+.20*(depth-low)/(high-low)
        if kind=='bond':
            a,c,el=item;rgb=np.array(to_rgb(palette[el]))*shading
            ax.plot([a[0],c[0]],[a[1],c[1]],color=rgb,lw=1.6,solid_capstyle='round',zorder=layer+.1)
        else:
            pos=p[item,:2];r=radii[atoms[item]['element']];rgb=np.array(to_rgb(palette[atoms[item]['element']]))*shading
            ax.add_patch(Circle(pos,r,facecolor=rgb,ec='white',lw=.45,zorder=layer))
            ax.add_patch(Circle(pos+np.array([-r*.23,r*.27]),r*.32,color='white',alpha=.24,lw=0,zorder=layer+.1))
    placed=[];visible=p[heavy,:2]
    for label in keylabels:
        i=next(i for i,a in enumerate(atoms) if a['label']==label);origin=p[i,:2]
        candidates=[]
        for radius in [.34,.48,.65,.82]:
            for angle in np.linspace(0,2*np.pi,16,endpoint=False):
                target=origin+radius*np.array([np.cos(angle),np.sin(angle)])
                cost=float(np.sum(np.maximum(0,.36-np.linalg.norm(visible-target,axis=1))**2)*20+radius*.07)
                cost+=sum(max(0,.51-np.linalg.norm(target-other))**2*35 for other in placed)
                for a,c in edges:
                    x,y=p[a,:2],p[c,:2];vv=y-x;t=np.clip(((target-x)@vv)/(vv@vv),0,1)
                    cost+=max(0,.17-np.linalg.norm(target-(x+t*vv)))**2*6
                candidates.append((cost,target))
        target=min(candidates,key=lambda x:x[0])[1];placed.append(target)
        ax.plot([origin[0],target[0]],[origin[1],target[1]],color='#8c98a3',lw=.55,zorder=10000)
        ax.text(*target,label,fontsize=10,ha='center',va='center',color='#263442',bbox={'facecolor':'white','edgecolor':'none','pad':.2},zorder=10001)
    bounds=np.array([*visible,*placed]);lo=bounds.min(axis=0)-.38;hi=bounds.max(axis=0)+.38
    ax.set_xlim(lo[0],hi[0]);ax.set_ylim(lo[1],hi[1]);ax.set_aspect('equal');ax.axis('off')

fig,axes=plt.subplots(1,2,figsize=(12.4,5.4),facecolor='white')
for ax,rot,caption in zip(axes,views,['View A','View B']):
    draw_model(ax,rot);ax.set_title(caption,fontsize=13,pad=10)
fig.tight_layout(pad=.5,w_pad=1)
fig.savefig(OUT/'CIF显示优化_双视角_v005.png',dpi=250,facecolor='white',bbox_inches='tight')
fig.savefig(OUT/'CIF显示优化_双视角_v005.svg',facecolor='white',bbox_inches='tight')
plt.close(fig)
payload={'atoms':atoms,'bonds':bonds,'views':[r.tolist() for r in views],'keyLabels':keylabels}
template=(DATA/'molecular_display_v005_template.html').read_text(encoding='utf-8')
assert template.count('__MOLECULE_DATA__')==1
with (OUT/'本题分子_可调球棒预览_v005.html').open('x',encoding='utf-8') as f:f.write(template.replace('__MOLECULE_DATA__',json.dumps(payload,ensure_ascii=False,separators=(',',':'))))
note='''CIF显示优化 v005

原子球缩小、键杆细化，采用更清楚的两组观察方向。模型的分子式、连接、所有原子间距离和采用的相对构型保留。

新版CIF只对整体坐标作刚性旋转，方便从更清楚的方向观察；完整坐标版65原子，简洁展示版33原子。CIF本身记录坐标与连接，原子球大小和键杆粗细属于查看软件的显示参数。

“本题分子_可调球棒预览_v005.html”可在浏览器中打开：拖动模型旋转，调整原子大小、键杆粗细与画面大小，也可显示关键碳编号或全部碳编号。显示调节不写回CIF，也不改变真实键长。

推荐默认球半径：碳0.095埃，氮0.105埃，氧0.115埃，氢0.055埃。采用细键杆，并在前后交叉处区分遮挡。静态双视角PNG与SVG可用于图文稿。

这是此前验收的近似分子模型；C13采用完整优先模型的相对朝向，后续论述继续沿用题谱的证据层次。P1正交容纳盒仅服务于分子模型交换。
'''
with (OUT/'显示优化说明_v005.txt').open('x',encoding='utf-8') as f:f.write(note)
assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OLD.iterdir() if p.is_file()}
private=DATA/'内部复核记录'/'CIF显示优化_v005';private.mkdir()
record={'previous_version_preserved':True,'changes':'Display radii, bond thickness, viewing direction and depth-order rendering. No molecular geometry deformation.',
    'views':[r.tolist() for r in views],'view_overlap_scores':[first[0],second[0]],'display_radii_A':radii,
    'rigid_rotation_determinants':[float(np.linalg.det(r)) for r in views],
    'CIF_bond_length_max_allowed_difference_A':5e-8,'molecule_atoms':65,'chemical_bonds':len(bonds),'previous_sha256':before}
with (private/'显示优化与几何保留核验_v005.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'heavy_atoms':len(heavy),'bonds':len(bonds),'view_scores':[first[0],second[0]],'rotated_CIFs':len(rotated_paths),'previous_files_preserved':True},ensure_ascii=True))
