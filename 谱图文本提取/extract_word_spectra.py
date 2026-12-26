from pathlib import Path
import struct
import zipfile
import json
import hashlib
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DOC = ROOT.parent / '2D_NMR_Problems_2026_final_ver.docx'
OUT = ROOT / 'Word内嵌原生数据副本'
OUT.mkdir(exist_ok=True)
NAMES = ['01_1H','02_13C','03_DEPT135','04_HSQC','05_COSY','06_NOESY','07_HMBC']

class CFB:
    def __init__(self, data):
        self.data = data
        assert data[:8] == bytes.fromhex('d0cf11e0a1b11ae1')
        self.ss = 1 << struct.unpack_from('<H', data, 30)[0]
        self.ms = 1 << struct.unpack_from('<H', data, 32)[0]
        self.cutoff = struct.unpack_from('<I', data, 56)[0]
        self.first_dir = struct.unpack_from('<I', data, 48)[0]
        difat = list(struct.unpack_from('<109I', data, 76))
        next_difat, n_difat = struct.unpack_from('<II', data, 68)
        for _ in range(n_difat):
            sec = self.sector(next_difat)
            vals = struct.unpack('<' + 'I' * (self.ss // 4), sec)
            difat += vals[:-1]
            next_difat = vals[-1]
        self.fat = []
        for sid in difat:
            if sid < 0xfffffffa:
                self.fat += struct.unpack('<' + 'I' * (self.ss // 4), self.sector(sid))
        dirs = self.big(self.first_dir)
        self.entries = []
        for i in range(0, len(dirs), 128):
            e = dirs[i:i+128]
            if len(e)<128 or e[66] == 0:
                continue
            nl = struct.unpack_from('<H', e, 64)[0]
            name = e[:max(0,nl-2)].decode('utf-16le')
            start = struct.unpack_from('<I', e, 116)[0]
            size = struct.unpack_from('<Q', e, 120)[0]
            self.entries.append(dict(name=name, type=e[66], start=start, size=size))
        root = next(e for e in self.entries if e['type']==5)
        self.mini = self.big(root['start'])[:root['size']]
        mini_sid, n_mini = struct.unpack_from('<II', data, 60)
        raw_mf = self.big(mini_sid)[:n_mini*self.ss]
        self.mfat = struct.unpack('<' + 'I' * (len(raw_mf)//4), raw_mf) if raw_mf else []

    def sector(self, sid):
        off = (sid+1)*self.ss
        return self.data[off:off+self.ss]

    def chain(self, sid, fat):
        seen = set()
        while sid < 0xfffffffa:
            if sid in seen or sid >= len(fat):
                raise ValueError('Bad compound-file sector chain')
            seen.add(sid)
            yield sid
            sid = fat[sid]

    def big(self, sid):
        return b''.join(self.sector(s) for s in self.chain(sid, self.fat))

    def stream(self, e):
        if e['size'] >= self.cutoff:
            return self.big(e['start'])[:e['size']]
        return b''.join(self.mini[s*self.ms:(s+1)*self.ms] for s in self.chain(e['start'], self.mfat))[:e['size']]

manifest = {'source':DOC.name,'source_sha256':hashlib.sha256(DOC.read_bytes()).hexdigest(),'objects':[]}
with zipfile.ZipFile(DOC) as z:
    body = ET.fromstring(z.read('word/document.xml'))
    ns = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    paragraphs = [''.join(p.itertext()) for p in []]
    paragraphs = [''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in body.findall('.//w:body/w:p',ns)]
    (ROOT/'Word正文.txt').write_text('\n'.join(p for p in paragraphs if p), encoding='utf-8')
    for i, name in enumerate(NAMES,1):
        member = f'word/embeddings/oleObject{i}.bin'
        raw = z.read(member)
        cfb = CFB(raw)
        info = {'spectrum':name,'word_member':member,'streams':[]}
        for e in cfb.entries:
            if e['type']!=2:
                continue
            stream = cfb.stream(e)
            info['streams'].append({'name':e['name'],'size':len(stream),'prefix':stream[:48].hex()})
            safe = ''.join(c if c.isalnum() or c in '_-' else '_' for c in e['name'])
            (OUT/f'{name}_{safe}.bin').write_bytes(stream)
        manifest['objects'].append(info)
(ROOT/'Word内嵌数据清单.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest['objects'],ensure_ascii=False,indent=2))
