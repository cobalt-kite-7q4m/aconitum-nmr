from pathlib import Path
import hashlib,json,re,shutil
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿'
PREVIOUS=BASE/'v011'
OUT=BASE/'v012'
assert not OUT.exists(), 'Create a new version; never overwrite an earlier save.'
oldfiles=sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in oldfiles}
original=ROOT/'2D_NMR_Problems_2026_final_ver.docx'
original_hash=hashlib.sha256(original.read_bytes()).hexdigest()
assert original_hash=='413e67779df2d562bf817757276bbda174cd82366d254f76516bb341e38e2e91'

# Make a further figure save while keeping the already inspected figure draft.
gen=ROOT/'谱图文本提取'/'synthesis_figures_v012.py'
newgen=gen.with_name('synthesis_figures_v012b.py')
assert not newgen.exists()
script=gen.read_text(encoding='utf-8').replace('综合正推配图_v012','综合正推配图_v012b')
script=script.replace("'H 接 K：局部价态允许','H 对 V 的联系可沿 H–K–V 传递。'", "'H 接 K：K 在已建片段中满价','K 已接 R、V、M 并带一个氢，\\n再增加 H 桥键会超过四价。'")
script=script.replace("    color='#245278' if attach!=1 else '#b04e36'", """    if attach==0:
        for x,y,label in [(-.42,.56,'R'),(.52,.56,'M')]:
            ax.plot([0,x],[0,y],color='#405869',lw=1.7);node(ax,x,y,label,12)
    color='#245278' if attach==2 else '#b04e36'""")
with newgen.open('x',encoding='utf-8') as f:f.write(script)
exec(compile(script,str(newgen),'exec'),{'__file__':str(newgen)})
NEW=ROOT/'谱图文本提取'/'综合正推配图_v012b'/'配图'

oldtext=(PREVIOUS/'解谱作业_读者复核修订稿_v011.md').read_text(encoding='utf-8')
parts=(ROOT/'谱图文本提取'/'synthesis_sections_v012.md').read_text(encoding='utf-8')
parts=parts.replace('@@SECTION5@@\n','').replace('@@SECTION6@@\n','')
parts=parts.replace('我们将 E、K 共同接到桥头 M，得到', 'K 上的氢也联系约 50–51 ppm 碳区和约 66–67 ppm 含氮 CH 区。E、K 两端由此共同汇入同一个桥头邻域。我们将 E、K 共同接到 M，得到')
parts=parts.replace('因此，我们将 M 的四个碳连接安排为 E、K、N、H。', '长程相关同时补足了这个邻域：E 的氢联系约 44 ppm 和约 66–67 ppm 两个碳区，N 的氢又联系约 75–77 ppm 的含氧 CH 区。把这些联系与已经闭合的六元环合在一起，M 的四个碳连接确定为 E、K、N、H。E 对 N、H 的联系分别沿“氢–[E]–[M]–[N]”和“氢–[E]–[M]–[H]”传递，N 对酯化 CH 一侧的联系则沿反方向核对同一个桥头。')
parts=parts.replace('V 已在 [K]–[V]–[O] 中连接两个碳，并带两个氢，四价完整；含氮 CH 接入这一段时，桥键落在 CH 端 O 上。', 'V 已在 [K]–[V]–[O] 中连接两个碳，并带两个氢，四价完整。K 在刚刚建立的片段中连接 R、V、M 并带一个氢，四价也已用满。因此，这条氢链留给含氮桥的连接端是 O，桥键确定为 [H]–[O]。')
parts=parts.replace('图30保留氢链两端都能传递 H 对 V 长程联系这一局部事实，并显示直接接到 CH2 中间位置会超过 V 的四价。主结构中的 H–O 连接还与 E、K、N、H 共用 M 的桥头安排、另一侧 J 的闭环连接共同核对，因此判断采用整组连接。', '图30把三个接入位置放在同一段氢链上比较。H 对 V 的相关给出桥接邻域，前一步确定的 R–K–M 片段使 K 满价，V 的 CH2 类型使中间位置满价，因而桥接落实到 O 端。这项排除承接前面的桥头组装，随后继续接受 J 一侧闭环与双键连接的核对。')
parts=parts.replace('| 将 H 直接接到 V |', '| 将 H 再接到 K | K 在已经建立的片段中连接 R、V、M，并带一个氢。 | K 已满价；H 对 V 的长程联系由 O 端传递。 |\n| 将 H 直接接到 V |')
parts=parts.replace('另一侧从含氧氢链展开。', '含氮桥落实后，另一侧从含氧氢链展开。')
parts=parts.replace('S 的氢同时关联约 50–52 ppm 桥头区、约 44 ppm 区域和 D 所在的约 77 ppm 区域。我们将 J 连接 S、N、O、D，', 'S 的氢同时关联约 50–52 ppm 桥头区、约 44 ppm 区域和 D 所在的约 77 ppm 区域；N 的氢又关联 S 的约 31.8 ppm 区域。这两端互相核对，将 N 与 S 汇合到同一个桥头 J。S 对 D 的联系随即给出 J 的含氧邻接位置，O 在含氮桥接入后保留的最后一个碳键也在这一侧接到 J。因此，J 的四个碳连接为 S、N、D、O，')
parts=parts.replace('J 的四个单键也全部落实，两个桥头在这一步', '在这个连接中，S 对 N、D 分别沿“氢–[S]–[J]–[N]”和“氢–[S]–[J]–[D]”传递，N 对 S 的联系沿同一桥头反向核对。J 的四个单键全部落实，两个桥头在这一步')

start=oldtext.index('## 第五部分')
end=oldtext.index('## 第七部分')
text=oldtext[:start]+parts.rstrip()+'\n\n'+oldtext[end:]
intro=text.split('\n\n')[1]
newintro='题目中的未知物来自乌头属植物，分子式为 C24H35NO5。我们从分子式和一维谱入手，将样品碳氢信号与杂质分开，再把 DEPT、HSQC、积分和二维相关联系到同一组标签下。末端亚甲基、乙酸酯与 N-乙基首先给出局部片段，不饱和度和元素计数随后限定六环体系及三个羟基。接着，我们由 COSY 展开氢链，沿 HMBC 追踪甲基邻域与两个桥头，用已建立的连接和碳价态确定含氮桥及双键的接入位置，最后将 NOESY 的空间联系放回完整骨架。下面按这一分析历程逐步展开。'
text=text.replace(intro,newintro,1)
text=text.replace('后面的骨架选择与价态检查正沿着这一顺序进行。', '后面的骨架组装与价态检查正沿着这一顺序进行。少数较长的相关路径在完整连接建立后再逐项核对。')
text=text.replace('标准的 C1、C2 等骨架编号', 'C1、C2 等结构编号')
text=text.replace('两个含氧 CH 在候选链中的位置','两个含氧 CH 在氢链中的位置').replace('它们在候选氢链中的位置','它们在氢链中的位置')
text=text.replace('这三段连接方案一共安排了十一组骨架碳','这三段氢链一共安排了十一组骨架碳')
note='归属表承接的是完整连接模型。F、G 的两组峰位与 C11、C13 的位置配对，M、J 的近邻季碳与 C10、C8 的配对，都与相应重叠区的整组分析一起记录。表中的 OH 朝向采用第六部分说明的相对构型模型；三个交换性 OH 氢只计入总氢数，未填写各自尚未分辨的氢位移。各 CH2 的 a、b 若用于讨论，只是区分同碳的两个氢，具体朝向仍取决于空间归属。'
assert note in text
text=text.replace(note,'表中 F、G 与 C13、C11 的配对采用含氧链及完整连接的整组归属，M、J 与 C10、C8 的配对采用桥头峰区分布与邻接关系的联合归属。C11、C13 的 OH 用波浪键表示取向未定，C1、C15 的相对朝向沿用第六部分的分析。三个交换性 OH 氢只计入总氢数，各自的氢位移暂不列出。同一 CH2 的 a、b 仅用于区分两个氢。')
text=text.replace('| C11（G） | 67.86 | CH | 约 4.00（m，1H，与 H13 重叠） | 连 β 向 OH。 |','| C11（G） | 67.86 | CH | 约 4.00（m，1H，与 H13 重叠） | 连 OH；取向未定。 |')
text=text.replace('| C13（F） | 69.03 | CH | 约 4.00（m，1H，与 H11 重叠） | 连 α 向 OH。 |','| C13（F） | 69.03 | CH | 约 4.00（m，1H，与 H11 重叠） | 连 OH；取向未定。 |')
closing=text.index('整个分析由分子式开始，经碳氢整理确定局部片段')
text=text[:closing]+'''整个分析从分子式与碳氢清单开始，先确定外接片段、三个羟基和六个独立环，再由局部自旋系统、甲基邻域及长程相关逐步构成碳环。两个桥头的连接完成后，含氮桥和末端双键通过剩余价态落实到各自的位置。结构中二十四个碳、五个氧、一个氮和三十五个氢全部对应，六条独立闭合路线也与八个不饱和度一致。最终得到的六环结构带 N-乙基、C1–OAc 及 C11、C13、C15 三个 OH；C1–OAc 归为 α 向，C15–OH 归为 β 向，C11、C13 的 OH 取向以波浪键保留。\n\n## 数据来源与记号说明\n\n本稿采用 2D_NMR_Problems_2026_final_ver.docx 中的题谱和对应 MestReNova 文本导出。谱轴匹配、重叠峰处理、HMBC 一键耦合残留及 NOESY 相位对照结合课堂实录中的整理方法。全部谱区配图均取自题面展示范围内的数据，连接图用于呈现上述组合归属结果。A–X 为本稿采用的碳谱标签，C1–C24 为连接完成后加入的结构编号；s、d、dd、t、m 分别表示单峰、双重峰、双双重峰、三重峰和多重峰，app 表示表观裂分，br 表示宽峰。\n'''
text=text.replace((PREVIOUS/'配图').as_posix(),'@OLD@')
text=text.replace('@OLD@',(PREVIOUS/'配图').as_posix()).replace('@NEW@',NEW.as_posix())
assert not re.search(r'Pendulumine|denudatine|napelline|hetidine|atisine|veatchine|hetisine|RSC|10\.1039|26392|52个解',text,re.I)
assert not any(s in text for s in ['11β–OH','13α–OH','H11 为 α','H13 为 β','@OLD@','@NEW@'])

matches=list(re.finditer(r'^!\[([^\]]*)\]\(([^)]+)\)',text,flags=re.M))
assert len(matches)==26,len(matches)
mapping={}
for i,m in enumerate(matches,1):
    n=int(re.match(r'图(\d+)_',Path(m.group(2)).name).group(1))
    assert n not in mapping
    mapping[n]=i
OUT.mkdir();(OUT/'配图').mkdir()
lines=[]
for line in text.splitlines():
    m=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if m:
        p=Path(m.group(2));assert p.exists(),p
        n=int(re.match(r'图(\d+)_',p.name).group(1))
        target=OUT/'配图'/re.sub(r'^图\d+_',f'图{mapping[n]:02d}_',p.name)
        shutil.copy2(p,target)
        lines.append(f'![{m.group(1)}]({target.as_posix()})')
    else:
        lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(mapping.get(int(m.group(1)),int(m.group(1)))),line))
text='\n'.join(lines)+'\n'
md=OUT/'解谱作业_综合正推修订稿_v012.md'
with md.open('x',encoding='utf-8') as f:f.write(text)

writer=(ROOT/'谱图文本提取'/'save_homework_v008.py').read_text(encoding='utf-8')
setup=writer[writer.index('converter = (ROOT'):writer.index("exec(compile(converter, 'typeset_v008', 'exec'))")]
setup=setup.replace("/'v008'","/'v012'").replace('解谱作业_完整正推稿_v008.md',md.name).replace('解谱作业_完整正推稿_v008.pdf','解谱作业_综合正推修订稿_v012.pdf').replace('解谱作业_完整图文稿_v008.zip','解谱作业_综合正推图文稿_v012.zip')
exec(compile(setup,'converter_setup_v012','exec'))
converter=converter.replace("('C24','C<sub>24</sub>'),('C20','C<sub>20</sub>')","('unused_subscript_marker','unused_subscript_marker')")
converter=converter.replace('widths=[64,49,50,198,WIDTH-361]','widths=[74,68,50,188,WIDTH-380]')
converter=converter.replace("elif rows[0][0]=='核对项目':", "elif rows[0][0]=='检查的安排':\n            widths=[112,216,WIDTH-328]\n        elif rows[0][0]=='核对项目':")
converter=converter.replace("('TOPPADDING',(0,0),(-1,-1),5)","('TOPPADDING',(0,0),(-1,-1),7 if rows[0][0]=='编号与碳标签' else 5)")
converter=converter.replace("('BOTTOMPADDING',(0,0),(-1,-1),5)","('BOTTOMPADDING',(0,0),(-1,-1),7 if rows[0][0]=='编号与碳标签' else 5)")
converter=converter.replace('range(1,23)','range(1,27)').replace('len(image_refs)==22','len(image_refs)==26').replace('table_count==5','table_count==6')
converter=converter.replace("assert all(s in alltext for s in ['第三部分','第四部分','第五部分','第六部分','第七部分','Pendulumine H'])", "assert all(s in alltext for s in ['第三部分','第四部分','第五部分','第六部分','第七部分','取向未定'])\nassert not re.search(r'Pendulumine|denudatine|10\\.1039',alltext,re.I)")
converter=converter.replace("title='乌头属生物碱的谱图解析 完整正推稿'","title='乌头属生物碱的谱图解析 综合正推修订稿'")
converter=converter.replace("'content_sources':'Task spectra and classroom workflow only; published answer assignments are not used as premises.'", "'content_sources':'Task spectra and classroom workflow provide the presented evidence. The already known answer was used privately to check the final assignment; no named scaffold or answer reference is used as a premise in this revision.'")
exec(compile(converter,'typeset_v012','exec'))

after={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in oldfiles}
assert before==after
assert original_hash==hashlib.sha256(original.read_bytes()).hexdigest()
# Preserve every numerical shift and proton-count cell in the final assignment.
def final_rows(t):
    return {re.split(r'\s*\|\s*',line.strip('| '))[0]:re.split(r'\s*\|\s*',line.strip('| '))[1:4] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert final_rows(oldtext)==final_rows(text)
record={'version':'v012','previous_version':'v011','previous_files_unchanged':True,'original_word_unchanged':True,'final_numerical_assignments_preserved':True,'figures':26,'tables':6,'changes':['Replaced named-scaffold selection with anonymous-fragment assembly and a sequential bridge/valence argument.','Added actual bridgehead-region profiles and the weak P-to-B HMBC panel.','Removed compound names and answer-revealing references.','Made C11/C13 OH orientations unassigned in prose, table and final wave-bond drawing.','Kept exhaustive connection testing and methodological limitations in a separate internal document.'],'previous_version_sha256':before,'original_word_sha256':original_hash}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8')
render=render.replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v012'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_综合正推修订稿_v012.pdf')
exec(compile(render,'render_v012','exec'))
print('v011 and original Word preserved; v012 ready for complete page review.')
