from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json,uuid
ROOT=Path(__file__).resolve().parent.parent/'解谱作业_正推稿'/'v030';SAVED=ROOT/'模型与视角'/'用户保存的视角'
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def log_message(self,*args):pass
    def do_POST(self):
        if self.path!='/api/views':self.send_error(404);return
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<2000000:raise ValueError('Invalid size')
            v=json.loads(self.rfile.read(length))
            if v.get('format')!='nmr-figure-view-v1' or not isinstance(v.get('sceneId'),str):raise ValueError('Invalid view')
            filename='view-'+str(uuid.uuid4())+'.json';p=SAVED/filename
            with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
            data=json.dumps({'filename':filename}).encode('utf-8');self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        except Exception:self.send_error(400)
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
print(json.dumps({'port':server.server_address[1],'url':f'http://127.0.0.1:{server.server_address[1]}/模型与视角/正文立体图视角工作台_v030.html'},ensure_ascii=True),flush=True)
server.serve_forever()
