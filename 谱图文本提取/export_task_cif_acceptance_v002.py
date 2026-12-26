from pathlib import Path
import sys,json,hashlib,collections,math

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'谱图文本提取'
OUT=ROOT/'解谱作业_正推稿'/'CIF验收_v002'
assert not OUT.exists()
for p in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:
    sys.path.insert(0,str(DATA/p))
import numpy as np
import gemmi
from rdkit import Chem
from rdkit.Chem import Descriptors,rdMolDescriptors
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

source=DATA/'CIF骨架适配_v021'/'本题结构_CIF核心适配模型.mol'
source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
mol=Chem.MolFromMolBlock(source.read_text(encoding='utf-8'),removeHs=False)
assert mol is not None and mol.GetNumAtoms()==65
Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
assert rdMolDescriptors.CalcMolFormula(mol)=='C24H35NO5'
original_smiles=Chem.MolToSmiles(Chem.RemoveHs(mol))
ids={a.GetAtomMapNum():a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum()}
ids['N']=next(a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol()=='N')
oxy={}
for name,c in [('O1',1),('O3',11),('O4',13),('O5',15)]:
    oxy[name]=next(a.GetIdx() for a in mol.GetAtomWithIdx(ids[c]).GetNeighbors() if a.GetSymbol()=='O')
oxy['O2']=next(a.GetIdx() for a in mol.GetAtomWithIdx(ids[23]).GetNeighbors() if a.GetSymbol()=='O' and a.GetIdx()!=oxy['O1'])
labels={i:'C'+str(n) for n,i in ids.items() if isinstance(n,int)}
labels[ids['N']]='N1'
labels.update({i:n for n,i in oxy.items()})
for i,label in list(labels.items()):
    hs=[n.GetIdx() for n in mol.GetAtomWithIdx(i).GetNeighbors() if n.GetSymbol()=='H']
    for order,j in enumerate(hs):
        labels[j]='H_'+label if label.startswith('O') else 'H'+label[1:]+('ABC'[order] if len(hs)>1 else '')
assert len(labels)==65 and len(set(labels.values()))==65

coords=np.asarray(mol.GetConformer().GetPositions())
heavy=[a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum()!=1]
center=coords[heavy].mean(axis=0)
_,_,rotation=np.linalg.svd(coords[heavy]-center,full_matrices=False)
rotation=rotation.T
if np.linalg.det(rotation)<0:rotation[:,2]*=-1
xyz=(coords-center)@rotation
cell=20.0
cart=xyz+cell/2
fractional=cart/cell
assert float(fractional.min())>0.1 and float(fractional.max())<0.9
OUT.mkdir()
files=[]

def write_cif(filename,indices,omitted):
    keep=set(indices);ordered=sorted(indices,key=lambda i:(mol.GetAtomWithIdx(i).GetAtomicNum()==1,i))
    connection_id={i:k+1 for k,i in enumerate(ordered)}
    content=[r'#\#CIF_1.1','data_task_molecule_'+('display' if omitted else 'full'),
        "_audit_creation_method 'Computed molecular model; constrained MMFF geometry'",
        "_chemical_name_common 'Task molecule, approximate relative-configuration model'",
        "_chemical_formula_sum 'C24 H35 N O5'",
        f'_chemical_formula_weight {Descriptors.MolWt(mol):.4f}',
        '_chemical_special_details',';',
        'Approximate isolated-molecule coordinates for visualisation and geometric comparison.',
        'The adopted full relative-configuration model is used, including the preferred C13-OH orientation.',
        'Atom coordinates are calculated; the coordinate model does not determine absolute configuration.',
        ('Carbon-bound H coordinates are omitted for a clearer display; their counts remain in _atom_site_attached_hydrogens.' if omitted else 'All 35 H coordinates are retained for selective H display and subsequent NOE illustrations.'),
        ';',
        '_cell_length_a 20.000000','_cell_length_b 20.000000','_cell_length_c 20.000000',
        '_cell_angle_alpha 90.000000','_cell_angle_beta 90.000000','_cell_angle_gamma 90.000000',
        '_cell_volume 8000.000000','_cell_formula_units_Z 1',
        '_cell_special_details',';',
        'The orthogonal P1 cell is an artificial container for one isolated molecule.',
        'These cell dimensions are not experimental lattice parameters and do not predict crystal packing.',
        ';',"_space_group_name_H-M_alt 'P 1'",'_space_group_IT_number 1',
        'loop_','_space_group_symop_id','_space_group_symop_operation_xyz',"1 'x,y,z'",'','loop_',
        '_atom_site_label','_atom_site_type_symbol','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z',
        '_atom_site_Cartn_x','_atom_site_Cartn_y','_atom_site_Cartn_z',
        '_atom_site_occupancy','_atom_site_calc_flag','_atom_site_attached_hydrogens','_atom_site_chemical_conn_number']
    for i in ordered:
        atom=mol.GetAtomWithIdx(i)
        implicit=sum(n.GetAtomicNum()==1 and n.GetIdx() not in keep for n in atom.GetNeighbors())
        content.append(' '.join([labels[i],atom.GetSymbol(),*(f'{v:.9f}' for v in fractional[i]),
            *(f'{v:.7f}' for v in cart[i]),'1.0','calc',str(implicit),str(connection_id[i])]))
    content+=['','loop_','_chemical_conn_atom_number','_chemical_conn_atom_type_symbol','_chemical_conn_atom_display']
    for i in ordered:content.append(f'{connection_id[i]} {mol.GetAtomWithIdx(i).GetSymbol()} {labels[i]}')
    bonds=[b for b in mol.GetBonds() if b.GetBeginAtomIdx() in keep and b.GetEndAtomIdx() in keep]
    content+=['','loop_','_chemical_conn_bond_atom_1','_chemical_conn_bond_atom_2','_chemical_conn_bond_type']
    for b in bonds:
        content.append(f'{connection_id[b.GetBeginAtomIdx()]} {connection_id[b.GetEndAtomIdx()]} '+('doub' if b.GetBondTypeAsDouble()==2 else 'sing'))
    content+=['','loop_','_geom_bond_atom_site_label_1','_geom_bond_atom_site_label_2','_geom_bond_distance',
        '_geom_bond_site_symmetry_1','_geom_bond_site_symmetry_2']
    for b in bonds:
        a,c=b.GetBeginAtomIdx(),b.GetEndAtomIdx()
        content.append(f'{labels[a]} {labels[c]} {np.linalg.norm(cart[a]-cart[c]):.7f} . .')
    content.append('')
    path=OUT/filename
    with path.open('x',encoding='ascii',newline='\n') as f:f.write('\n'.join(content))
    block=gemmi.cif.read_string(path.read_text(encoding='ascii')).sole_block()
    structure=gemmi.make_small_structure_from_block(block)
    assert len(structure.sites)==len(ordered)
    assert structure.spacegroup_hm=='P 1'
    reread=np.array([[site.fract.x,site.fract.y,site.fract.z] for site in structure.sites])*cell
    assert np.max(np.abs(reread-cart[ordered]))<1.1e-8
    sites=list(block.find(['_atom_site_label','_atom_site_type_symbol','_atom_site_attached_hydrogens','_atom_site_chemical_conn_number']))
    counts=collections.Counter(row[1] for row in sites)
    counts['H']+=sum(int(row[2]) for row in sites)
    assert counts=={'C':24,'H':35,'N':1,'O':5},dict(counts)
    # Reconstruct the molecule from CIF connectivity and fractional coordinates, then compare stereochemistry.
    rw=Chem.RWMol();lookup={};new_indices={}
    for k,row in enumerate(sites):
        old=ordered[k];a=Chem.Atom(row[1]);a.SetAtomMapNum(mol.GetAtomWithIdx(old).GetAtomMapNum())
        a.SetNumExplicitHs(int(row[2]));lookup[int(row[3])]=rw.AddAtom(a);new_indices[old]=lookup[int(row[3])]
    for row in block.find(['_chemical_conn_bond_atom_1','_chemical_conn_bond_atom_2','_chemical_conn_bond_type']):
        rw.AddBond(lookup[int(row[0])],lookup[int(row[1])],Chem.BondType.DOUBLE if row[2]=='doub' else Chem.BondType.SINGLE)
    rebuilt=rw.GetMol();Chem.SanitizeMol(rebuilt)
    conf=Chem.Conformer(rebuilt.GetNumAtoms());conf.Set3D(True)
    for old,new in new_indices.items():conf.SetAtomPosition(new,reread[ordered.index(old)].tolist())
    rebuilt.AddConformer(conf)
    Chem.AssignStereochemistryFrom3D(rebuilt,replaceExistingTags=True)
    assert Chem.MolToSmiles(Chem.RemoveHs(rebuilt))==original_smiles
    assert rdMolDescriptors.CalcMolFormula(rebuilt)=='C24H35NO5'
    files.append({'file':filename,'explicit_atom_sites':len(ordered),'omitted_carbon_H':32 if omitted else 0,
        'formula_and_complete_stereochemistry_roundtrip':True,'fractional_cartesian_max_error_A':float(np.max(np.abs(reread-cart[ordered])))})
    return block

all_indices=list(range(mol.GetNumAtoms()))
display_indices=[i for i in all_indices if mol.GetAtomWithIdx(i).GetAtomicNum()!=1 or mol.GetAtomWithIdx(i).GetNeighbors()[0].GetSymbol()=='O']
write_cif('本题分子_近似三维模型_完整坐标_v002.cif',all_indices,False)
write_cif('本题分子_近似三维模型_简洁展示_v002.cif',display_indices,True)

# Read the exported CIF itself for the preview; only non-H atoms are shown.
preview_block=gemmi.cif.read_string((OUT/'本题分子_近似三维模型_完整坐标_v002.cif').read_text(encoding='ascii')).sole_block()
site_table=list(preview_block.find(['_atom_site_label','_atom_site_type_symbol','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z']))
point={row[0]:np.array([float(x)*cell for x in list(row)[2:5]])-cell/2 for row in site_table if row[1]!='H'}
elements={row[0]:row[1] for row in site_table if row[1]!='H'}
edges=[(row[0],row[1]) for row in preview_block.find(['_geom_bond_atom_site_label_1','_geom_bond_atom_site_label_2']) if row[0] in point and row[1] in point]
plt.rcParams.update({'font.family':'Arial','svg.fonttype':'path'})
fig=plt.figure(figsize=(12,5.5),facecolor='white')
colors={'C':'#485566','N':'#287bb9','O':'#d14952'}
for index,(elev,azim) in enumerate([(22,-63),(15,25)],1):
    ax=fig.add_subplot(1,2,index,projection='3d')
    for a,b in edges:
        x,y=point[a],point[b];mid=(x+y)/2
        ax.plot(*np.array([x,mid]).T,color=colors[elements[a]],lw=3.4,solid_capstyle='round')
        ax.plot(*np.array([mid,y]).T,color=colors[elements[b]],lw=3.4,solid_capstyle='round')
    for element in ('C','N','O'):
        pts=np.array([p for label,p in point.items() if elements[label]==element])
        ax.scatter(*pts.T,c=colors[element],s=100 if element=='C' else 130,edgecolors='white',linewidths=.45,depthshade=True)
    for label in ('C1','C11','C13','C15','C17','C18','C20'):
        p=point[label]
        ax.text(*p,label,fontsize=9,color='#111827',bbox={'facecolor':'white','alpha':.8,'edgecolor':'none','pad':.8})
    maximum=max(float(np.ptp(np.array(list(point.values()))[:,i])) for i in range(3))/2+0.7
    for setter in (ax.set_xlim,ax.set_ylim,ax.set_zlim):setter(-maximum,maximum)
    ax.set_box_aspect((1,1,1));ax.view_init(elev=elev,azim=azim);ax.set_axis_off()
    ax.set_title('View A' if index==1 else 'View B',pad=0,fontsize=13)
fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=.94,wspace=.02)
fig.savefig(OUT/'CIF模型双视角预览_v002.png',dpi=230,facecolor='white')
fig.savefig(OUT/'CIF模型双视角预览_v002.svg',facecolor='white')
plt.close(fig)
readme='''CIF验收 v002

完整坐标版包含65个原子：C24、H35、N1、O5，用于保留各个氢的三维坐标，后续逐组绘制NOE立体分图。
简洁展示版包含30个非氢原子和3个羟基氢，省略32个碳上氢的坐标，完整氢数保留在CIF的附着氢字段中。适合先检查六环骨架和取代基。

碳标号与作业C1-C24一致。O1为C1酯氧，O2为乙酸酯羰基氧；O3、O4、O5分别为C11、C13、C15羟基氧。

此文件为近似分子模型。共同六环几何经逐原子对应、取代基修改及约束优化得到；完整相对构型采用此前图39的优先模型。C13-OH的朝向按该模型保留，独立题谱的证据层次仍见原稿。

CIF使用20埃正交P1容纳盒表示一个孤立分子，方便结构软件读取；该容纳盒不表示实测晶胞或晶体堆积。原子坐标标记为calc，不附加实验精修指标、各向异性热参数或绝对构型证据。

两份CIF均通过Gemmi读取，并从导出坐标和化学键表重建分子：分子式C24H35NO5、完整连接及所采用相对构型与输入模型一致。预览图直接读取导出的CIF生成，隐藏所有氢以便观察。
'''
with (OUT/'验收说明_v002.txt').open('x',encoding='utf-8') as f:f.write(readme)
prior=json.loads((DATA/'CIF骨架适配_v021'/'晶体骨架与题目骨架对应.json').read_text(encoding='utf-8'))
original_cif=Path(prior['source_path'])
assert hashlib.sha256(original_cif.read_bytes()).hexdigest()==prior['source_sha256']
assert hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
private=DATA/'内部复核记录'/'CIF验收_v002';private.mkdir()
report={'version':'CIF验收_v002','input_adapted_model':str(source),'source_model_unchanged':True,
    'original_reference_CIF_unchanged':True,'full_molecule_formula':'C24H35NO5','CIF_checks':files,
    'coordinate_transform_proper_rotation_determinant':float(np.linalg.det(rotation)),
    'CIF_container':'20 A orthogonal P1 computational isolation box, not measured crystal cell',
    'C13_configuration':'Preferred full-model configuration retained; independent original-spectrum assignment remains unresolved',
    'provenance':{'reference_CIF':str(original_cif),'reference_sha256':prior['source_sha256'],
        'common_core_mapping':json.loads((DATA/'CIF骨架适配_v021'/'CIF适配与构型核对.json').read_text(encoding='utf-8'))['mapping']}}
with (private/'CIF导出与往返核验_v002.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({'files':files,'preview_read_from_exported_CIF':True,'previous_files_unchanged':True},ensure_ascii=True))
