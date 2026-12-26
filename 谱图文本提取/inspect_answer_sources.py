from pathlib import Path
import hashlib, importlib.util, json, zipfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'谱图文本提取'/'答案核对'
OUT.mkdir(exist_ok=True)
SI=ROOT/'参考SI'/'来自乌头摆根部的两种新二萜类生物碱SI（找到了）.docx'
ORIGINAL=ROOT/'2D_NMR_Problems_2026_final_ver.docx'
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(SI) as z:
    body=ET.fromstring(z.read('word/document.xml')).find('w:body',ns)
    lines=[]
    for item in body:
        texts=[t.text or '' for t in item.findall('.//w:t',ns)]
        if texts: lines.append(''.join(texts))
    si_text='\n'.join(lines)
    (OUT/'最终答案SI正文.txt').write_text(si_text,encoding='utf-8')
    media=[]
    for name in z.namelist():
        if name.startswith('word/media/'):
            data=z.read(name)
            path=OUT/'SI内嵌图'/Path(name).name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
            media.append({'member':name,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    with zipfile.ZipFile(ORIGINAL) as orig:
        matches=[]
        for name in orig.namelist():
            if name.startswith('word/media/'):
                h=hashlib.sha256(orig.read(name)).hexdigest()
                hits=[m for m in media if m['sha256']==h]
                matches.append({'original_member':name,'sha256':h,'SI_identical_members':[m['member'] for m in hits]})
    (OUT/'原题与答案SI图像逐字节比对.json').write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'答案SI内嵌图清单.json').write_text(json.dumps(media,ensure_ascii=False,indent=2),encoding='utf-8')

from pypdf import PdfReader
PDF=ROOT/'参考SI'/'2026来自乌头摆根部的两种新二萜类生物碱.pdf'
reader=PdfReader(PDF)
pages=[{'page':i+1,'text':p.extract_text() or ''} for i,p in enumerate(reader.pages)]
(OUT/'最终答案论文逐页文本.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'最终答案论文文本.txt').write_text('\n\n'.join(f'=== PDF page {p["page"]} ===\n{p["text"]}' for p in pages),encoding='utf-8')
print(json.dumps({'SI_text':si_text,'SI_media_count':len(media),'media_matches':matches,
                  'PDF_pages':len(pages),'PDF_first_page':pages[0]['text'],
                  'render_packages':{n:importlib.util.find_spec(n) is not None for n in ['fitz','pypdfium2','pdf2image','PIL']}},ensure_ascii=False,indent=2))
