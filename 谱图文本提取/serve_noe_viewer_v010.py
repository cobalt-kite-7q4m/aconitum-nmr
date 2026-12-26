from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import quote,urlsplit
from datetime import datetime
import json,re,math,argparse,sys,threading

ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取'
for name in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/name))
import numpy as np,gemmi
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
parser=argparse.ArgumentParser();parser.add_argument('--directory');parser.add_argument('--port',type=int,default=0)
args=parser.parse_args()
OUT=Path(args.directory).resolve() if args.directory else ROOT/'解谱作业_正推稿'/'NOE立体配图_v010a'
assert OUT.is_relative_to(ROOT.resolve())
manifest=json.loads((OUT/'视角模型标识.json').read_text(encoding='utf-8'))
model=json.loads((OUT/'模型基准.json').read_text(encoding='utf-8'))
base=np.array([a['xyz'] for a in model['atoms']],dtype=float)
SAVED=OUT/'用户保存的视角';SAVED.mkdir(exist_ok=True)
legacy=[Path(p).resolve() for p in manifest.get('legacyViewDirectories',[]) if Path(p).resolve().is_relative_to(ROOT.resolve())]
lock=threading.Lock()

def molecule(positions):
    rw=Chem.RWMol()
    for atom in model['atoms']:
        a=Chem.Atom(atom['element'])
        if atom['element']=='C':a.SetAtomMapNum(int(atom['label'][1:]))
        rw.AddAtom(a)
    for b in model['bonds']:rw.AddBond(b['a'],b['b'],Chem.BondType.DOUBLE if b['order']==2 else Chem.BondType.SINGLE)
    mol=rw.GetMol();Chem.SanitizeMol(mol);conf=Chem.Conformer(mol.GetNumAtoms());conf.Set3D(True)
    for i,p in enumerate(positions):conf.SetAtomPosition(i,[float(x) for x in p])
    mol.AddConformer(conf);Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
    return mol
base_stereo=Chem.MolToSmiles(Chem.RemoveHs(molecule(base)))

def product(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def coordinate_check(value):
    if not isinstance(value,list) or len(value)!=len(base):raise ValueError('原子坐标不完整。')
    for row in value:
        if not isinstance(row,list) or len(row)!=3 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in row):raise ValueError('原子坐标无效。')
    positions=np.array(value,dtype=float)
    if np.max(np.linalg.norm(positions-base,axis=1))>2.000001:raise ValueError('已达到微调范围，请减小位移或还原。')
    distances=np.linalg.norm(positions[:,None,:]-positions[None,:,:],axis=2)
    if np.min(distances[np.triu_indices(len(base),1)])<.40:raise ValueError('两个原子过于接近，请减小位移。')
    if np.any(positions+10<=0) or np.any(positions+10>=20):raise ValueError('坐标超出分子容纳范围。')
    mol=molecule(positions)
    if rdMolDescriptors.CalcMolFormula(mol)!='C24H35NO5' or Chem.MolToSmiles(Chem.RemoveHs(mol))!=base_stereo:
        raise ValueError('微调改变了原模型的构型，请减小位移或还原后再保存。')
    return positions.tolist()

def validate(view):
    if not isinstance(view,dict) or not re.fullmatch(r'view-[A-Za-z0-9-]{8,90}',str(view.get('id',''))):raise ValueError('视角编号无效。')
    name=view.get('name');saved_at=view.get('savedAt');settings=view.get('settings')
    if not isinstance(name,str) or not name.strip() or len(name)>100:raise ValueError('视角名称无效。')
    if not isinstance(saved_at,str):raise ValueError('保存时间无效。')
    datetime.fromisoformat(saved_at.replace('Z','+00:00'))
    if view.get('modelFingerprint')!=manifest['fingerprint']:raise ValueError('视角对应的分子模型不一致。')
    if not isinstance(settings,dict):raise ValueError('视角设置不完整。')
    clean={}
    for key,low,high in [('view',0,len(manifest['baseViews'])-1),('rx',-100000,100000),('ry',-100000,100000),('atom',.5,1.8),('bond',.5,2),('zoom',.65,1.45)]:
        value=settings.get(key)
        if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or not low<=value<=high:raise ValueError('视角参数超出范围。')
        clean[key]=value
    if clean['view'] not in range(len(manifest['baseViews'])) or settings.get('labels') not in ('focus','key','none','all') or settings.get('hydrogens') not in ('focus','none','oh','all'):raise ValueError('显示选项无效。')
    clean['labels']=settings['labels'];clean['hydrogens']=settings['hydrogens']
    c,s=math.cos(clean['rx']),math.sin(clean['rx']);d,t=math.cos(clean['ry']),math.sin(clean['ry'])
    rotation=product(product(manifest['baseViews'][int(clean['view'])],[[1,0,0],[0,c,s],[0,-s,c]]),[[d,0,-t],[0,1,0],[t,0,d]])
    supplied=view.get('rotationMatrix')
    if not isinstance(supplied,list) or len(supplied)!=3:raise ValueError('旋转矩阵无效。')
    for i in range(3):
        if not isinstance(supplied[i],list) or len(supplied[i])!=3:raise ValueError('旋转矩阵无效。')
        for j in range(3):
            v=supplied[i][j]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v-rotation[i][j])>1e-9:raise ValueError('旋转矩阵与设置不一致。')
    viewport=view.get('viewport',{})
    if not isinstance(viewport,dict):raise ValueError('画面尺寸无效。')
    dimensions={}
    for key in ('width','height'):
        v=viewport.get(key,0)
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=20000:raise ValueError('画面尺寸无效。')
        dimensions[key]=v
    result={'id':view['id'],'name':name.strip(),'savedAt':saved_at,'modelFingerprint':manifest['fingerprint'],
        'settings':clean,'rotationMatrix':supplied,'viewport':dimensions,'coordinateFrame':manifest['coordinateFrame']}
    if 'atomPositions' in view:
        result['atomPositions']=coordinate_check(view['atomPositions'])
        positions=np.array(result['atomPositions'])
        result['editedAtoms']=[model['atoms'][i]['label'] for i in np.where(np.linalg.norm(positions-base,axis=1)>1e-9)[0]]
        result['geometryKind']='manual_display_adjustment' if result['editedAtoms'] else 'original_approximate_model'
    return result

def cif_text(view):
    if 'atomPositions' not in view:return None
    positions=np.array(view['atomPositions'])@np.array(view['rotationMatrix'])+10
    if np.any(positions<=0) or np.any(positions>=20):raise ValueError('当前视角超出容纳盒范围，请调整视角后保存。')
    document=gemmi.cif.read_string((OUT/'原始模型_完整坐标_v009.cif').read_text(encoding='ascii'));block=document.sole_block()
    labels={a['label']:i for i,a in enumerate(model['atoms'])}
    for row in block.find(['_atom_site_label','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_Cartn_x','_atom_site_Cartn_y','_atom_site_Cartn_z']):
        p=positions[labels[row[0]]]
        for j in range(3):row[j+1]=f'{p[j]/20:.9f}';row[j+4]=f'{p[j]:.7f}'
    block.set_pair('_audit_creation_method',"'Approximate molecular display model; manual coordinates and saved rigid view'")
    block.set_pair('_chemical_special_details',gemmi.cif.quote('Calculated molecular display coordinates. Manual atom-position adjustments are preserved. Connectivity, formula and adopted configuration are checked against the original model. These coordinates are not an experimental crystal refinement.'))
    for row in block.find(['_geom_bond_atom_site_label_1','_geom_bond_atom_site_label_2','_geom_bond_distance']):
        row[2]=f'{np.linalg.norm(positions[labels[row[0]]]-positions[labels[row[1]]]):.7f}'
    text=document.as_string()
    readback=gemmi.make_small_structure_from_block(gemmi.cif.read_string(text).sole_block())
    reread={s.label:np.array([s.fract.x,s.fract.y,s.fract.z])*20 for s in readback.sites}
    mol=molecule([reread[a['label']] for a in model['atoms']])
    if len(readback.sites)!=65 or rdMolDescriptors.CalcMolFormula(mol)!='C24H35NO5' or Chem.MolToSmiles(Chem.RemoveHs(mol))!=base_stereo:raise ValueError('导出坐标核对未通过，请还原后重试。')
    return text

def existing_view(view_id):
    for directory in [SAVED,*legacy]:
        p=directory/(view_id+'.json')
        if p.is_file():return p
    return None

class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(OUT),**kwargs)
    def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
    def json_reply(self,status,payload):
        data=json.dumps(payload,ensure_ascii=False,allow_nan=False).encode('utf-8')
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if urlsplit(self.path).path=='/api/views':
            views={}
            for directory in [SAVED,*legacy]:
                for p in sorted(directory.glob('view-*.json')):
                    try:
                        view=validate(json.loads(p.read_text(encoding='utf-8')));views.setdefault(view['id'],view)
                    except (ValueError,OSError,TypeError):continue
            self.json_reply(200,{'views':sorted(views.values(),key=lambda v:v['savedAt'])});return
        if self.path=='/':self.path='/'+quote('骨架三视角与NOE分组预览_v010.html')
        super().do_GET()
    def do_POST(self):
        if urlsplit(self.path).path!='/api/views':self.json_reply(404,{'error':'未找到此操作。'});return
        origin=self.headers.get('Origin')
        if origin and origin not in (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
            self.json_reply(403,{'error':'请从本机预览页面保存。'});return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=128*1024:raise ValueError('保存数据大小无效。')
            view=validate(json.loads(self.rfile.read(size).decode('utf-8')));cif=cif_text(view)
            dest=SAVED/(view['id']+'.json');cif_dest=SAVED/(view['id']+'.cif')
            assert dest.resolve().parent==SAVED.resolve() and cif_dest.resolve().parent==SAVED.resolve()
            with lock:
                previous=existing_view(view['id'])
                if previous:
                    if validate(json.loads(previous.read_text(encoding='utf-8')))!=view:self.json_reply(409,{'error':'该记录已保存，请另存一条新记录。'});return
                    created=False
                else:
                    if cif:
                        with cif_dest.open('x',encoding='ascii') as f:f.write(cif)
                    with dest.open('x',encoding='utf-8') as f:json.dump(view,f,ensure_ascii=False,allow_nan=False,indent=2)
                    created=True
            self.json_reply(201 if created else 200,{'saved':True,'file':dest.name,'created':created,'cifFile':'/用户保存的视角/'+cif_dest.name if cif_dest.is_file() else None})
        except (ValueError,TypeError,KeyError,IndexError,UnicodeError) as error:self.json_reply(400,{'error':str(error)})
        except OSError:self.json_reply(500,{'error':'本机文件暂时无法写入，可以先导出设置。'})
    def log_message(self,*args):pass

server=ThreadingHTTPServer(('127.0.0.1',args.port),PreviewHandler)
print(json.dumps({'preview_url':f'http://127.0.0.1:{server.server_port}/','saved_directory':str(SAVED)},ensure_ascii=True),flush=True)
server.serve_forever()
