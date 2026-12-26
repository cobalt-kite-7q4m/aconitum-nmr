from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import quote
import json

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'解谱作业_正推稿'/'CIF显示优化_v005'
class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(OUT),**kwargs)
    def do_GET(self):
        if self.path=='/':self.path='/'+quote('本题分子_可调球棒预览_v005.html')
        super().do_GET()
    def log_message(self,*args):pass

server=ThreadingHTTPServer(('127.0.0.1',0),PreviewHandler)
print(json.dumps({'preview_url':f'http://127.0.0.1:{server.server_port}/'}),flush=True)
server.serve_forever()
