from pathlib import Path
import re,json,hashlib,shutil
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿';PREVIOUS=BASE/'v013';OUT=BASE/'v014'
assert not OUT.exists()
files=sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
old=(PREVIOUS/'解谱作业_评议加固修订稿_v013.md').read_text(encoding='utf-8')
text=old
def replace_once(a,b):
    global text
    assert text.count(a)==1,a[:60]
    text=text.replace(a,b,1)
replace_once('这组归属同时完成了峰位配对和片段连接两项判断。仅交换 M、J 的碳峰标签，两个季碳的价态和分子式计数仍相同，但 E 偏低位移、S 偏高位移的相关分布会与所配碳峰错开。因此，50.25 ppm 与 51.53 ppm 的配对依据来自一维坐标和两组 HMBC 的分布对照；E、K、N、H 共用一侧桥头，S、N、D、O 共用另一侧桥头，则由上面的相关路径、链端位置和满价检查共同确定。两项判断合在一起，得到 M 为酯化六元环桥头、J 为含氧链闭环桥头的明确归属。',
'因此，M、J 的归属同时满足峰位与邻接关系两项核对。交换两组碳峰标签虽然保留季碳价态，却会使 E、S 的相关分布与对应位移错开；50.25、51.53 ppm 的配对由一维坐标和 HMBC 分布共同确定。M 连接 E、K、N、H，J 连接 S、N、D、O 的邻接任务，则由相关路径、链端位置和四价检查落实。这两类证据共同确定了酯化六元环与含氧链的两个桥头。')
replace_once('最后接入 [B]=[C] 末端双键。5.13 ppm 的烯氢较孤立，它对 B 的约 154 ppm 区域、D 所在的约 77 ppm 区域及约 44 ppm 区域有 HMBC 联系。我们主要采用这一烯氢检查双键两侧的连接，再与约 5.3 ppm 区域的联系对照。E 已经连接 T、M 和酯氧并带一个氢，价态完整；D 连接 J、羟基氧并带一个氢，还留一个碳键位置。因此，双键取代端 B 在这一侧接到 D，解释烯氢对约 77 ppm 碳区的长程相关。',
'最后接入 [B]=[C] 末端双键。较孤立的 5.13 ppm 烯氢对 B 的约 154 ppm、D 所在的约 77 ppm 及约 44 ppm 碳区有 HMBC 联系，约 5.3 ppm 氢区提供相应对照。E 已连接 T、M、酯氧并带一个氢，价态完整；D 已连接 J、羟基氧并带一个氢，还留一个碳键位置。因此，B 在这一侧接到 D，与烯氢对约 77 ppm 碳区的三键路径吻合。')
replace_once('约 44 ppm 的另一侧结合 N、O、P 的连接区分。N 和 O 已各承担三个碳键并带一个氢，P 则在 G、F 两组含氧 CH 之间，已有两个碳键和一个氢，还能再接一个碳。与此同时，P 上 2.90 ppm 的氢对约 154 ppm 的 B 区域有较弱 HMBC 联系，其相对较低场的氢位移也与靠近双键的 CH 环境相呼应。剩余价态、烯氢的碳区联系和 P 对 B 的相关因此在同一个位置汇合，我们得到 [D]–[B]–[P]，并保留 [B]=[C] 的外亚甲基。',
'另一侧的约 44 ppm 相关结合 N、O、P 已承担的连接区分。N、O 各有三个碳键和一个氢，价态已满；P 位于 G、F 两组含氧 CH 之间，已有两个碳键和一个氢，还能再接一个碳。P 上 2.90 ppm 氢对 B 的约 154 ppm 区域有较弱 HMBC，其较低场位移也与靠近双键的 CH 环境相符。这些联系与剩余价态共同将 B 接到 P，得到 [D]–[B]–[P]，并保留 [B]=[C] 外亚甲基。')
OUT.mkdir();shutil.copytree(PREVIOUS/'配图',OUT/'配图')
text=text.replace((PREVIOUS/'配图').as_posix(),(OUT/'配图').as_posix())
md=OUT/'解谱作业_评议加固定稿_v014.md'
with md.open('x',encoding='utf-8') as f:f.write(text)
writer=(ROOT/'谱图文本提取'/'save_referee_revision_v013.py').read_text(encoding='utf-8')
start=writer.index("previous_writer=(ROOT/'谱图文本提取'/'finish_synthesis_v012.py')")
stop=writer.index("exec(compile(converter,'typeset_v013','exec'))",start)
setup=writer[start:stop].replace("/'v013'","/'v014'").replace('解谱作业_评议加固修订稿_v013.pdf','解谱作业_评议加固定稿_v014.pdf').replace('解谱作业_评议加固图文稿_v013.zip','解谱作业_评议加固定稿图文包_v014.zip')
setup=setup.replace("title='乌头属生物碱的谱图解析 评议加固修订稿'","title='乌头属生物碱的谱图解析 评议加固定稿'")
exec(compile(setup,'converter_setup_v014','exec'))
exec(compile(converter,'typeset_v014','exec'))
assert before=={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
assert [x for x in old.splitlines() if x.startswith('|')]==[x for x in text.splitlines() if x.startswith('|')]
record={'version':'v014','previous_version':'v013','previous_files_unchanged':True,'all_numerical_tables_unchanged':True,'figures':27,'tables':6,'changes':['Shortened three repeated transition paragraphs to keep the bridgehead conclusion and the connection-comparison table together.','Preserved all scientific claims, original shifts, OH direction limits and figures from v013.'],'previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8').replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v014'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_评议加固定稿_v014.pdf')
exec(compile(render,'render_v014','exec'))
print('v013 preserved. v014 rendered for review.')
