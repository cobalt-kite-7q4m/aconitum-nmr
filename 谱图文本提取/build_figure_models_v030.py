from pathlib import Path
import sys,json,shutil,ast,math,copy,re
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OLD=ROOT/'解谱作业_正推稿'/'v029';OUT=OLD.parent/'v030';ATLAS=OLD.parent/'NOE立体配图_v011'
assert not OUT.exists();OUT.mkdir()
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    (OUT/folder).mkdir()
    for p in (OLD/folder).iterdir():
        if p.is_file() and not(folder in ['配图','矢量原图'] and p.name.startswith('图46_')):shutil.copy2(p,OUT/folder/p.name)
for folder in ['分析工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/folder))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,FancyArrowPatch
from matplotlib.colors import to_rgb
from matplotlib import font_manager
from rdkit import Chem
for f in ['times.ttf','timesbd.ttf','simhei.ttf']:font_manager.fontManager.addfont('C:/Windows/Fonts/'+f)
plt.rcParams.update({'font.family':['Times New Roman','SimHei'],'svg.fonttype':'path','axes.unicode_minus':False})
payload=json.loads((ATLAS/'NOE视角与配图设置_v011.json').read_text(encoding='utf-8'));model=json.loads((ATLAS/'模型基准.json').read_text(encoding='utf-8'))
atoms=model['atoms'];bonds=model['bonds'];lookup={a['label']:i for i,a in enumerate(atoms)};heavy=[i for i,a in enumerate(atoms) if a['element']!='H'];xyz=np.array([a['xyz'] for a in atoms])
case=copy.deepcopy(next(c for c in payload['cases'] if c['number']==36))
BLUE='#226d99';GOLD='#c29228';DARKGOLD='#906b13';RED='#ba3a4f';INK='#263847'
base_radius={'C':.095,'N':.105,'O':.115,'H':.075};palette={'C':'#667787','N':'#3182b6','O':'#d5666e','H':GOLD}
def camera(direction):
    d=np.array(direction,float);d/=np.linalg.norm(d);up=np.array([0.,0.,1.]) if abs(d[2])<.9 else np.array([0.,1.,0.]);right=np.cross(up,d);right/=np.linalg.norm(right);return np.column_stack([right,np.cross(d,right),d])
rotations=[]
for k in range(2400):
    z=1-2*(k+.5)/2400;t=k*np.pi*(3-np.sqrt(5));r=np.sqrt(1-z*z);rotations.append(camera([r*np.cos(t),r*np.sin(t),z]))
R=np.array(rotations);q=np.einsum('ij,kjl->kil',xyz,R);pair=np.triu_indices(len(heavy),1)
dist=np.linalg.norm(q[:,heavy,:2][:,pair[0]]-q[:,heavy,:2][:,pair[1]],axis=2);scores=np.sum(np.maximum(0,.43-dist)**2,axis=1)*35
he=[b for b in bonds if b['a'] in heavy and b['b'] in heavy];focus=[lookup[h] for h in case['focus']]
for i,parent in [(lookup['H11'],lookup['C11']),(lookup['H20'],lookup['C20'])]:
    others=[j for j in heavy+focus if j!=i];d=np.linalg.norm(q[:,i,None,:2]-q[:,others,:2],axis=2)
    scores+=np.sum(np.maximum(0,.78-d)**2,axis=1)*140
    scores+=np.sum(np.maximum(0,.85-d)**2*(q[:,others,2]>q[:,i,None,2]),axis=1)*95
    scores+=np.maximum(0,.18-(q[:,i,2]-q[:,parent,2]))**2*90
    for b in he:
        s=q[:,b['a'],:2];v=q[:,b['b'],:2]-s;t=((q[:,i,:2]-s)*v).sum(1)/((v*v).sum(1)+1e-12);distance=np.linalg.norm(q[:,i,:2]-s-t[:,None]*v,axis=1);scores+=np.maximum(0,.42-distance)**2*((t>.07)&(t<.93))*60
for a,b in case['routeEdges']:scores+=np.maximum(0,1.12-np.linalg.norm(q[:,a,:2]-q[:,b,:2],axis=1))**2*45
scores+=np.maximum(0,1.55-np.linalg.norm(q[:,focus[0],:2]-q[:,focus[1],:2],axis=1))**2*55
best=int(scores.argmin());rotation=R[best];v=(xyz[focus[1]]-xyz[focus[0]])@rotation;a=math.atan2(v[1],v[0]);rotation=rotation@np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
assert abs(np.linalg.det(rotation)-1)<1e-9;case['rotationMatrix']=rotation.tolist();case['name']='H11 与 H20';case['caption']='H11/H20 的空间配对与含氧桥、含氮桥的相对位置。'

tree=ast.parse((DATA/'build_noe_atlas_v011.py').read_text(encoding='utf-8'));function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='draw_model');source=ast.unparse(function)
# Transparent text with stronger rectangle/bond avoidance; no white knockouts.
source=source.replace("for radius in [0.4, 0.56, 0.74, 0.96, 1.2]:","for radius in [0.55, 0.75, 1.0, 1.3, 1.6, 1.9]:")
start=source.index('                for b in edges:',source.index('    placed = []'))
end=source.index('                if len(curve_points)',start)
replacement='''                for bond in edges:
                    s=p[bond['a'],:2];e=p[bond['b'],:2]
                    samples=s+np.linspace(0,1,15)[:,None]*(e-s)
                    gap=np.linalg.norm(np.maximum(0,np.abs(samples-target)-[ww/2,hh/2]),axis=1)
                    cost+=float(np.maximum(0,.12-gap).sum())*120
'''
source=source[:start]+replacement+source[end:]
class Transparent(ast.NodeTransformer):
    def visit_Call(self,node):
        self.generic_visit(node)
        if isinstance(node.func,ast.Attribute) and node.func.attr=='text':node.keywords=[k for k in node.keywords if k.arg!='bbox']
        return node
    def visit_Expr(self,node):
        if isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and node.value.func.attr=='set_path_effects':return None
        return self.generic_visit(node)
module=ast.fix_missing_locations(Transparent().visit(ast.parse(source)));exec(compile(module,'transparent_NOE_renderer','exec'))
left=next((OUT/'原有二维图').glob('*H11与H20*.png'))
fig=plt.figure(figsize=(7.08,4.65),facecolor='white');fig.text(.022,.969,'二维连接图',fontsize=8.5,color='#647b8c');fig.text(.524,.969,'三维空间图',fontsize=8.5,color='#647b8c')
ax=fig.add_axes([.006,.025,.482,.91]);ax.imshow(plt.imread(left));ax.axis('off');ax=fig.add_axes([.512,.025,.482,.91]);draw_model(ax,xyz,rotation,case)
stem=next((OLD/'配图').glob('图46_*.png')).stem
fig.savefig(OUT/'配图'/(stem+'.png'),dpi=340,facecolor='white');fig.savefig(OUT/'矢量原图'/(stem+'.svg'),facecolor='white');plt.close(fig)

WORK=OUT/'模型与视角';WORK.mkdir();(WORK/'各图模型').mkdir();(WORK/'原始模型').mkdir();(WORK/'用户保存的视角').mkdir()
models={'full':{'name':'完整相对构型模型','atoms':copy.deepcopy(atoms),'bonds':copy.deepcopy(bonds),'qualification':'Calculated molecular display model; not an experimental crystal refinement.'}}
models['front']=copy.deepcopy(models['full']);models['front']['name']='骨架正面展示坐标';models['front']['qualification']='User-adjusted display geometry with aesthetically lengthened bonds.'
for a,p in zip(models['front']['atoms'],payload['frontUserView']['atomPositions']):a['xyz']=p
# Recover the exact oxygen-free geometries and common orientation used by the
# skeletal comparisons. These are separate molecules, not edited target CIFs.
parents={}
for number in [95,87,77,69,32]:
    m=Chem.MolFromMolBlock((DATA/'骨架排列核验_v026'/'加密采样'/f'骨架排列_{number:03d}.mol').read_text(encoding='utf-8'),removeHs=False)
    ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()};p=np.array(m.GetConformer().GetPositions());p[:,0]*=-1;parents[number]=(m,ids,p)
align=[4,5,6,7,10,19,20,100];ref=parents[95][2][[parents[95][1][n] for n in align]]
for number,(m,ids,p) in parents.items():
    original=p[[ids[n] for n in align]];U,S,Vt=np.linalg.svd((original-original.mean(0)).T@(ref-ref.mean(0)));rot=U@Vt
    if number!=32 and np.linalg.det(rot)<0:U[:,-1]*=-1;rot=U@Vt
    p=(p-original.mean(0))@rot+ref.mean(0);aa=[];hh={}
    for atom in m.GetAtoms():
        i=atom.GetIdx()
        if atom.GetSymbol()=='C':label='C'+str(atom.GetAtomMapNum())
        elif atom.GetSymbol()=='N':label='N1'
        else:
            parent=next(atom.GetNeighbors()).GetAtomMapNum();hh[parent]=hh.get(parent,0)+1
            label='H'+str(parent) if parent in [5,7,9,12,20] else 'H'+str(parent)+chr(64+hh[parent])
        aa.append({'label':label,'element':atom.GetSymbol(),'xyz':p[i].tolist()})
    models['parent'+str(number)]={'name':'去氧骨架比较 '+str(number),'atoms':aa,'bonds':[{'a':b.GetBeginAtomIdx(),'b':b.GetEndAtomIdx(),'order':int(b.GetBondTypeAsDouble())} for b in m.GetBonds()],'qualification':'OAc and three OH replaced by H; oxygen substituent stereochemistry intentionally omitted.'}

scenes=[]
def add(id,name,papers,modelid,R,focus=(),route=(),visible=None,ends=(),kind=None,labels=None,paths=None):
    model=models[modelid];allnames={a['label'] for a in model['atoms']};assert set(focus)|set(route)|set(ends)<=allnames
    if visible is None:visible=[a['label'] for a in model['atoms'] if a['element']!='H']+list(focus)
    assert set(visible)<=allnames
    s={'id':id,'name':name,'papers':papers,'model':modelid,'rotationMatrix':np.asarray(R).tolist(),'focus':list(focus),'route':list(route),'visible':list(dict.fromkeys(visible)),'ends':list(ends),'kind':kind,'labels':list(labels if labels is not None else list(ends)+list(route)),'atomScale':1.4,'bondScale':1.4,'paths':paths or []}
    if papers:
        pic=next((OUT/'配图').glob('图'+str(papers[0]).zfill(2)+'_*.png'));s['paperImage']='../配图/'+pic.name
    scenes.append(s);return s
ring=json.loads((OUT.parent/'v025'/'桥笼路径与手性位置核验_v025.json').read_text(encoding='utf-8'))
def lab(n):return 'N1' if n=='N' else 'C'+str(n)
for unit,paper in zip(ring['units'],[25,26,28]):
    paths=[[lab(n) for n in path] for path in unit['paths']];visible=list(dict.fromkeys(n for p in paths for n in p));add('fig'+str(paper),'图'+str(paper)+'｜三条桥的空间关系',[paper],'full',unit['rotationMatrix'],visible=visible,labels=visible,paths=paths)
core=json.loads((OUT.parent/'v028'/'已锁定骨架配图核验_v028.json').read_text(encoding='utf-8'))
corevisible=['C'+str(n) for n in list(range(1,11))+[18,19,20]]+['N1','H5','H7','H20']
for i,R0 in enumerate(core['rotations']):add('fig27'+chr(65+i),'图27｜含氮侧骨架 '+chr(65+i),[27],'parent95',R0,focus=['H5','H7','H20'],route=['C5','C10','C20'],visible=corevisible,labels=['H5','H7','H20','C4','C5','C7','C8','C9','C10','C18','C20','N1'])
alternatives=json.loads((OUT.parent/'v028'/'骨架排列配图核验_v028.json').read_text(encoding='utf-8'));altR=alternatives['camera'];parentvisible=['C'+str(n) for n in range(1,21)]+['N1','H5','H9','H12']
for number,name,paper in [(95,'I',30),(87,'II',30),(77,'III',31),(69,'IV',31)]:add('skeleton'+name,'图29/'+str(paper)+'｜骨架 '+name,[29,paper],'parent'+str(number),altR,focus=['H5','H9','H12'],visible=parentvisible,labels=['H5','H9','H12','C4','C5','C7','C8','C9','C10','C12','C18','C20','N1'])
for number,name in [(95,'正常闭合'),(32,'C4相对关系反转')]:add('fig32_'+str(number),'图32｜'+name,[32],'parent'+str(number),altR,focus=['H5','H9','H12'],visible=parentvisible,labels=['H5','H9','H12','C4','C5','C7','C8','C9','C10','C12','C18','C20','N1'])
for i,name in [(2,'骨架正面'),(0,'视角 A'),(1,'视角 B')]:add('overview'+str(i),'图35｜'+name,[35],'front' if i==2 else 'full',payload['views'][i],labels=[])
numbermap={27:37,28:38,29:39,30:40,31:41,32:42,34:44,36:46,37:47}
for c in payload['cases']:
    paper=numbermap[c['number']];cc=case if paper==46 else c
    s=add('fig'+str(paper),'图'+str(paper)+'｜'+cc['name'].replace('的模型配对','').replace('模型配对','空间配对'),[paper],'full',cc['rotationMatrix'],focus=c['focus'],route=c['route'],ends=c['ends'],kind=c['kind'])
    s['hydrogenLabels']=c['hydrogenLabels'];oldpic=next((OUT/'原有二维图').glob('图'+str(c['number']).zfill(2)+'_*.png'));s['paperImage']='../原有二维图/'+oldpic.name
for paper in [48,49]:add('fig'+str(paper),'图'+str(paper)+'｜最终相对构型',[paper],'full',payload['views'][0],focus=['H13'],route=['C13','C12','C16','C17'],labels=['H13','C13','C12','C16','C17'])

def cif_text(model,positions,details,scene=None):
    aa=model['atoms'];pos=np.asarray(positions);pos=pos-pos.mean(0)+10;out=['data_calculated_display','_audit_creation_method \'Calculated molecular display coordinates; not experimental crystallography\'','_chemical_name_common \'Molecular model for NMR discussion\'','_cell_length_a 20','_cell_length_b 20','_cell_length_c 20','_cell_angle_alpha 90','_cell_angle_beta 90','_cell_angle_gamma 90',"_space_group_name_H-M_alt 'P 1'",'_chemical_special_details',";\n"+details.replace(';','')+'\n;','loop_','_atom_site_label','_atom_site_type_symbol','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_Cartn_x','_atom_site_Cartn_y','_atom_site_Cartn_z']
    for a,p in zip(aa,pos):out.append(a['label']+' '+a['element']+' '+' '.join(f'{v:.9f}' for v in p/20)+' '+' '.join(f'{v:.7f}' for v in p))
    out+=['loop_','_geom_bond_atom_site_label_1','_geom_bond_atom_site_label_2','_geom_bond_distance','_geom_bond_type']
    for b in model['bonds']:out.append(f"{aa[b['a']]['label']} {aa[b['b']]['label']} {np.linalg.norm(pos[b['a']]-pos[b['b']]):.7f} {'D' if b['order']==2 else 'S'}")
    if scene:
        marked=list(dict.fromkeys(scene['focus']+scene['route']));out+=['loop_','_discussion_atom_label','_discussion_atom_role','_discussion_atom_colour']
        for n in marked:out.append(f"{n} {'hydrogen' if n in scene['focus'] else 'route'} {'gold' if n in scene['focus'] else 'blue'}")
    return '\n'.join(out)+'\n'
for id,m in models.items():
    with (WORK/'原始模型'/(id+'.cif')).open('x',encoding='ascii') as f:f.write(cif_text(m,[a['xyz'] for a in m['atoms']],m['qualification']))
for s in scenes:
    m=models[s['model']];pos=np.array([a['xyz'] for a in m['atoms']])@np.array(s['rotationMatrix']);cif=WORK/'各图模型'/(s['id']+'.cif');setting=WORK/'各图模型'/(s['id']+'.json')
    s['cifFile']='各图模型/'+cif.name;s['settingsFile']='各图模型/'+setting.name
    with cif.open('x',encoding='ascii') as f:f.write(cif_text(m,pos,m['qualification']+' Focused atoms are listed in the discussion annotation loop.',s))
    with setting.open('x',encoding='utf-8') as f:json.dump({'scene':s,'model':m,'coordinateConvention':'Original xyz multiplied by rotationMatrix; no scaling or bond-length changes.'},f,ensure_ascii=False,indent=2)
package={'version':1,'name':'正文立体图视角工作台','models':models,'scenes':scenes,'initialScene':'fig46','defaultAtomScale':1.4,'defaultBondScale':1.4}
with (WORK/'全部图号与模型.json').open('x',encoding='utf-8') as f:json.dump(package,f,ensure_ascii=False,indent=2)
text=(OLD/'解谱作业_C13综合归属修订稿_v029.md').read_text(encoding='utf-8').replace(OLD.as_posix()+'/',OUT.as_posix()+'/')
before='图46左侧定位 C11–C9–C10–C20，右侧沿蓝色路径将含氧桥与含氮桥接到一起，金色突出 H11、H20。'
after='图46左侧保留 C11–C9–C10–C20 的二维定位，右侧另选观察方向，将 H11、H20 及蓝色连接路径展开；编号采用透明背景和细引线，保留后方桥键的完整可见性。'
assert text.count(before)==1;text=text.replace(before,after)
with (OUT/'解谱作业_C13与立体图修订稿_v030.md').open('x',encoding='utf-8') as f:f.write(text)
with (OUT/'图46视角与模型保存核验_v030.json').open('x',encoding='utf-8') as f:json.dump({'figure46Rotation':rotation.tolist(),'rotationDeterminant':float(np.linalg.det(rotation)),'score':float(scores[best]),'original2DSource':str(left),'allSceneCount':len(scenes),'rawModelCount':len(models),'focusedHydrogens':case['focus'],'route':case['route'],'new3DlabelsOpaqueBackground':False,'onlyFigure46ChangedAfterC13Revision':True},f,ensure_ascii=False,indent=2)
print(json.dumps({'scenes':len(scenes),'models':len(models),'figure46_rotation_score':float(scores[best])},ensure_ascii=True))
