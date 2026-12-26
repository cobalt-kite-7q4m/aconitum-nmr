from pathlib import Path
import sys,json,re,hashlib,zipfile
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'v028';OLD=OUT.parent/'v025'
sys.path.insert(0,str(DATA/'分析工具包'))
from PIL import Image,ImageOps,ImageDraw,ImageFont
record=json.loads((OUT/'排版检查记录_v028.json').read_text(encoding='utf-8'))
pages=sorted((OUT/'排版核验').glob('page-*.png'));assert len(pages)==record['pages']==49
font=ImageFont.truetype('C:/Windows/Fonts/times.ttf',18)
contacts=[]
for first in range(0,len(pages),6):
    sheet=Image.new('RGB',(960,3*710),'#e4e8eb');draw=ImageDraw.Draw(sheet)
    for j,path in enumerate(pages[first:first+6]):
        with Image.open(path) as im:
            im=ImageOps.contain(im,(460,665));x=(j%2)*480+(480-im.width)//2;y=(j//2)*710+30;sheet.paste(im,(x,y));draw.text(((j%2)*480+15,(j//2)*710+5),str(first+j+1),font=font,fill='#253d4d')
    name=f'contact_{first+1:02d}_{min(first+6,len(pages)):02d}.png';target=OUT/'排版核验'/name;assert not target.exists();sheet.save(target);contacts.append(str(target))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
preserved=[]
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    for p in (OLD/folder).iterdir():
        if not p.is_file():continue
        name=p.name
        if folder in ['配图','矢量原图','ChemDraw原稿']:
            name=re.sub(r'^图(\d+)_',lambda m:f'图{int(m.group(1))+(5 if int(m.group(1))>=28 else 1 if int(m.group(1))==27 else 0):02d}_',name)
        q=OUT/folder/name;assert q.exists() and sha(p)==sha(q),(folder,p.name);preserved.append(str(q.relative_to(OUT)))
md=OUT/'解谱作业_论文叙述与环系比较稿_v028_定稿.md';text=md.read_text(encoding='utf-8')
assert len(re.findall(r'^!\[',text,re.M))==49
assert [int(n) for n in re.findall(r'^图(\d+)',text,re.M)]==list(range(1,50))
def nums(s):return {line.split('|')[1].strip():[v.strip() for v in line.split('|')[2:5]] for line in s.splitlines() if re.match(r'^\| C\d+（',line)}
assert nums(text)==nums((OLD/'解谱作业_环系与立体约束稿_v025_正式稿.md').read_text(encoding='utf-8'))
assert len(nums(text))==24
with (OUT/'阅读说明_v028.txt').open('x',encoding='utf-8') as f:f.write('''v028 在保留既有二维/三维图的基础上，重写叙述并补充环系比较。

正文中文采用宋体，标题采用黑体，排版文字中的数字、英文与希腊字母采用 Times New Roman。全部49页已导出逐页检查图，字体已在PDF中嵌入。

环系分析集中在第24–32页附近。图25、26说明[2.2.1]与含氮[3.3.1]，图27将共同闭环固定的含氮侧骨架单独画成二维与三个三维视角，图28为[2.2.2]部分。图29–31并列展示四类骨架比较模型，图32说明含氮闭环对不利排列的几何限制。图33重新汇总后续立体分析任务。

新图统一选择与既有模型相同的一种对映体参照，C18与H5均为实心楔形键。五幅新图的编号采用透明背景和细引线，避免白色矩形覆盖键线；重点氢继续使用金色。

骨架比较图暂将OAc和三个OH以H替代，只比较骨架的相对排列；其模型距离和能量用于辅助判断闭环几何。完整分子及其含氧取代基继续见后文NOE分析和最终结构图。原有十二个CIF、十一份ChemDraw稿及全部已接受的二维原图保留。

可编辑正文为同目录内“定稿.md”；所有SVG矢量图保存在“矢量原图”。此前各版本均保留。
''')
with (OUT/'交付核验_v028.json').open('x',encoding='utf-8') as f:json.dump({'pages':49,'figures':49,'tables':8,'numerical_assignments':24,'old_assets_preserved_byte_for_byte':preserved,'embedded_font_counts':record['fonts'],'Latin_digit_wrong_font_count':len(record['Latin_digits_outside_Times']),'contact_sheets':contacts,'public_package_excludes_private_calculation_logs':True},f,ensure_ascii=False,indent=2)
print(json.dumps({'pages':49,'figures':49,'preserved_original_assets':len(preserved),'contacts':contacts,'focus_pages':[p['page'] for p in record['pageText'] if any(key in p['text'] for key in ['图27左上','图29将四类','图30上方','图31上方','图32左侧','先选取图示'])]},ensure_ascii=True))
