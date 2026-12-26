from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import quote,urlsplit
from datetime import datetime
import json,re,math,argparse

ROOT=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser();parser.add_argument('--directory');parser.add_argument('--port',type=int,default=0)
args=parser.parse_args()
OUT=Path(args.directory).resolve() if args.directory else ROOT/'解谱作业_正推稿'/'CIF视角保存_v006'
assert OUT.is_relative_to(ROOT.resolve())
manifest=json.loads((OUT/'视角模型标识.json').read_text(encoding='utf-8'))
SAVED=OUT/'用户保存的视角';SAVED.mkdir(exist_ok=True)

def product(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def validate(view):
    if not isinstance(view,dict) or not re.fullmatch(r'view-[A-Za-z0-9-]{8,90}',str(view.get('id',''))):raise ValueError('视角编号无效。')
    name=view.get('name');saved_at=view.get('savedAt');settings=view.get('settings')
    if not isinstance(name,str) or not name.strip() or len(name)>100:raise ValueError('视角名称无效。')
    if not isinstance(saved_at,str):raise ValueError('保存时间无效。')
    datetime.fromisoformat(saved_at.replace('Z','+00:00'))
    if view.get('modelFingerprint')!=manifest['fingerprint']:raise ValueError('视角对应的分子模型不一致。')
    if not isinstance(settings,dict):raise ValueError('视角设置不完整。')
    clean={}
    for key,low,high in [('view',0,1),('rx',-100000,100000),('ry',-100000,100000),('atom',.5,1.8),('bond',.5,2),('zoom',.65,1.45)]:
        value=settings.get(key)
        if isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or not low<=value<=high:raise ValueError('视角参数超出范围。')
        clean[key]=value
    if clean['view'] not in (0,1) or settings.get('labels') not in ('key','none','all') or settings.get('hydrogens') not in ('none','oh','all'):raise ValueError('显示选项无效。')
    clean['labels']=settings['labels'];clean['hydrogens']=settings['hydrogens']
    c,s=math.cos(clean['rx']),math.sin(clean['rx']);d,t=math.cos(clean['ry']),math.sin(clean['ry'])
    rotation=product(product(manifest['baseViews'][int(clean['view'])],[[1,0,0],[0,c,s],[0,-s,c]]),[[d,0,-t],[0,1,0],[t,0,d]])
    supplied=view.get('rotationMatrix')
    if not isinstance(supplied,list) or len(supplied)!=3:raise ValueError('旋转矩阵无效。')
    for i in range(3):
        if not isinstance(supplied[i],list) or len(supplied[i])!=3:raise ValueError('旋转矩阵无效。')
        for j in range(3):
            v=supplied[i][j]
            if isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) or abs(v-rotation[i][j])>1e-9:raise ValueError('旋转矩阵与设置不一致。')
    viewport=view.get('viewport',{})
    if not isinstance(viewport,dict):raise ValueError('画面尺寸无效。')
    dimensions={}
    for key in ('width','height'):
        v=viewport.get(key,0)
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=20000:raise ValueError('画面尺寸无效。')
        dimensions[key]=v
    return {'id':view['id'],'name':name.strip(),'savedAt':saved_at,'modelFingerprint':manifest['fingerprint'],
        'settings':clean,'rotationMatrix':supplied,'viewport':dimensions,'coordinateFrame':manifest['coordinateFrame']}

class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(OUT),**kwargs)
    def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
    def json_reply(self,status,payload):
        data=json.dumps(payload,ensure_ascii=False,allow_nan=False).encode('utf-8')
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if urlsplit(self.path).path=='/api/views':
            views=[]
            for p in sorted(SAVED.glob('view-*.json')):
                try:views.append(validate(json.loads(p.read_text(encoding='utf-8'))))
                except (ValueError,OSError,TypeError):continue
            self.json_reply(200,{'views':sorted(views,key=lambda v:v['savedAt'])});return
        if self.path=='/':self.path='/'+quote('本题分子_可保存视角预览_v006.html')
        super().do_GET()
    def do_POST(self):
        if urlsplit(self.path).path!='/api/views':self.json_reply(404,{'error':'未找到此操作。'});return
        origin=self.headers.get('Origin')
        if origin and origin not in (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
            self.json_reply(403,{'error':'请从本机预览页面保存视角。'});return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=128*1024:raise ValueError('视角数据大小无效。')
            incoming=json.loads(self.rfile.read(size).decode('utf-8'))
            view=validate(incoming);dest=SAVED/(view['id']+'.json')
            assert dest.resolve().parent==SAVED.resolve()
            try:
                with dest.open('x',encoding='utf-8') as f:json.dump(view,f,ensure_ascii=False,allow_nan=False,indent=2)
                created=True
            except FileExistsError:
                if json.loads(dest.read_text(encoding='utf-8'))!=view:self.json_reply(409,{'error':'这个视角编号已经保存，请另存一条新记录。'});return
                created=False
            self.json_reply(201 if created else 200,{'saved':True,'file':dest.name,'created':created})
        except (ValueError,TypeError,KeyError,IndexError,UnicodeError) as error:self.json_reply(400,{'error':str(error)})
        except OSError:self.json_reply(500,{'error':'本机文件暂时无法写入，可以先导出视角设置。'})
    def log_message(self,*args):pass

server=ThreadingHTTPServer(('127.0.0.1',args.port),PreviewHandler)
print(json.dumps({'preview_url':f'http://127.0.0.1:{server.server_port}/','saved_views_directory':str(SAVED)},ensure_ascii=True),flush=True)
server.serve_forever()
