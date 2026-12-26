"""Local, standard-library-only launcher for the portable figure workbench."""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import socket
import sys
import uuid
import webbrowser
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote, urlparse
from urllib.request import build_opener, ProxyHandler

ROOT = Path(__file__).resolve().parent.parent
SAVED = ROOT / '用户保存的视角'
SUPPORT = ROOT / '_运行支持'
APP = 'nmr-standalone-workbench-v030'
INSTANCE = hashlib.sha256(str(ROOT).casefold().encode('utf-8')).hexdigest()[:20]
ENTRY = '立体图视角工作台.html'
OPENER = build_opener(ProxyHandler({}))
DATA = json.loads((ROOT / '全部图号与模型.json').read_text(encoding='utf-8'))
SCENE_IDS = {s['id'] for s in DATA['scenes']}


def valid_view(view):
    if not isinstance(view, dict) or view.get('format') != 'nmr-figure-view-v1':
        return False
    if view.get('sceneId') not in SCENE_IDS or not isinstance(view.get('name'), str):
        return False
    state = view.get('state')
    if not isinstance(state, dict):
        return False
    matrix = state.get('R')
    return (
        isinstance(matrix, list) and len(matrix) == 3
        and all(isinstance(r, list) and len(r) == 3 for r in matrix)
        and all(isinstance(x, (int, float)) and math.isfinite(x)
                for r in matrix for x in r)
        and all(isinstance(state.get(k), (int, float)) and math.isfinite(state[k])
                for k in ('atom', 'bond', 'zoom', 'font'))
    )


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, *_args):
        pass

    def json_response(self, data, status=200):
        payload = json.dumps(data, ensure_ascii=False, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/_workbench/health':
            return self.json_response({'app': APP, 'instance': INSTANCE})
        if path == '/api/views':
            views = []
            for file in sorted(SAVED.glob('*.json')):
                try:
                    view = json.loads(file.read_text(encoding='utf-8-sig'))
                    if valid_view(view):
                        views.append(view)
                except (OSError, ValueError, TypeError):
                    continue
            views.sort(key=lambda v: str(v.get('savedAt', '')))
            return self.json_response({'views': views})
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != '/api/views':
            return self.json_response({'error': '未知操作。'}, 404)
        origin = self.headers.get('Origin')
        if origin and origin != 'http://' + self.headers.get('Host', ''):
            return self.json_response({'error': '请从本机工作台保存。'}, 403)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 2_000_000:
                raise ValueError('视角文件大小无效。')
            view = json.loads(self.rfile.read(length).decode('utf-8'))
            if not valid_view(view):
                raise ValueError('视角文件格式无效。')
            stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'视角_{stamp}_{uuid.uuid4().hex[:12]}.json'
            with (SAVED / filename).open('x', encoding='utf-8') as f:
                json.dump(view, f, ensure_ascii=False, indent=2, allow_nan=False)
                f.write('\n')
            return self.json_response({'filename': filename})
        except (ValueError, TypeError, OSError) as exc:
            return self.json_response({'error': str(exc)}, 400)


def existing_server(port):
    try:
        with OPENER.open(f'http://127.0.0.1:{port}/_workbench/health', timeout=.4) as r:
            info = json.load(r)
        return info.get('app') == APP and info.get('instance') == INSTANCE
    except (OSError, URLError, ValueError):
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    SAVED.mkdir(exist_ok=True)
    server = None
    for port in range(30759, 30780):
        if existing_server(port):
            url = f'http://127.0.0.1:{port}/' + quote(ENTRY)
            if not args.no_browser:
                webbrowser.open(url)
            if sys.stdout:
                print(json.dumps({'url': url, 'reused': True}), flush=True)
            return
        try:
            server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
            break
        except OSError:
            continue
    if server is None:
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    url = f'http://127.0.0.1:{server.server_port}/' + quote(ENTRY)
    if sys.stdout:
        print(json.dumps({'url': url, 'reused': False}), flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    server.serve_forever()


if __name__ == '__main__':
    try:
        main()
    except Exception:
        logging.basicConfig(filename=str(SUPPORT / '启动记录.log'), level=logging.ERROR)
        logging.exception('Workbench startup failed')
        if '--no-browser' not in sys.argv:
            webbrowser.open((ROOT / ENTRY).as_uri())
        raise
