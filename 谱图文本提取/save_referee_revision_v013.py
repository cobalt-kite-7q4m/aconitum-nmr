from pathlib import Path
import hashlib,json,re,shutil
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT/'解谱作业_正推稿'
PREVIOUS=BASE/'v012'
OUT=BASE/'v013'
assert not OUT.exists(), 'Save this revision in a new directory.'
oldfiles=sorted(p for p in PREVIOUS.rglob('*') if p.is_file())
before={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in oldfiles}
oldtext=(PREVIOUS/'解谱作业_综合正推修订稿_v012.md').read_text(encoding='utf-8')
text=oldtext
NEW=ROOT/'谱图文本提取'/'评议加固配图_v013'/'配图'
def replace_once(old,new):
    global text
    assert text.count(old)==1,(old[:55],text.count(old))
    text=text.replace(old,new,1)

replace_once('三段氢链建立后，连接工作集中到三个饱和季碳、含氮桥和双键取代端。我们先把较孤立的信号作为起点，再把它们提供的邻域联系放回氢链。每次组装都同时检查相关路径和碳的价态；几项观察能够由同一个连接解释时，我们就将这一连接纳入主结构，继续核对它在其余谱图中的表现。',
'''三段氢链建立后，连接工作集中到三个饱和季碳、含氮桥和双键取代端。季碳本身不带氢，COSY 在这些位置留下了片段之间的空缺；HMBC 则从片段末端的氢出发，追踪它们所联系的碳区。我们先选较孤立的甲基作为起点，再比较不同链端是否汇入同一季碳邻域。连接成立后，随即记录每个碳已经承担的键和余下的连接位置，后续桥接便沿着这些位置继续推进。''')

replace_once('这一安排还受到另外两端的核对。Q 属于 [E]–[T]–[Q] 氢链，I 属于含氮 CH2；它们的氢也关联 R 和约 51 ppm 区域。K 则是 [K]–[V]–[O] 氢链的 CH 端。把这些联系合在一起，R 连接 U、Q、I、K，同时汇合骨架甲基、两段脂肪链和含氮片段，四个单键也恰好满足饱和季碳的价态。',
'''这一安排还受到另外两端的核对。Q 属于 [E]–[T]–[Q] 氢链，I 属于含氮 CH2；它们的氢也关联 R 和约 51 ppm 区域。K 则是 [K]–[V]–[O] 氢链的 CH 端。于是，甲基的四组联系从 U 一端提出 R 的邻域，Q、I 的联系从另外两端核对这一邻域，碳氢类型又给出各位置能够承担的键数。R 连接 U、Q、I、K，使骨架甲基、两段脂肪链和含氮片段在同一季碳上汇合，四个单键恰好满足 R 的价态。''')

replace_once('沿第一段氢链展开，我们已经得到 [E]–[T]–[Q]–[R]–[K]。E 是带 OAc 的 CH，已有 T 和酯氧两个重原子连接，再带一个氢，还留一个碳键位置；K 是 CH，已有 R、V 两个碳键，再带一个氢，也留一个碳键位置。E 上的氢关联约 50–51 ppm 区域，Q 上的氢又关联 R 及这一碳区。K 上的氢也联系约 50–51 ppm 碳区和约 66–67 ppm 含氮 CH 区。E、K 两端由此共同汇入同一个桥头邻域。我们将 E、K 共同接到 M，得到 [E]–[T]–[Q]–[R]–[K]–[M]–[E] 六元环。这样，连续的脂肪链、酯化 CH 与桥头碳区的相关在同一个环中汇合。',
'''从 R 沿两侧展开，已经得到 [E]–[T]–[Q]–[R]–[K] 这一连续片段。E 是带 OAc 的 CH，已有 T 和酯氧两个重原子连接，再带一个氢，还留一个碳键位置；K 是 CH，已有 R、V 两个碳键和一个氢，也留一个碳键位置。两端的剩余价态相同，所以这一步比较的是它们在桥头碳区的共同联系。

E 的氢关联约 50–51 ppm 区域，K 的氢也联系这一碳区；两组氢还分别联系含氮 CH 所在的约 66–67 ppm 区域。Q 的氢对 R 与约 51 ppm 区域的联系则核对前一步 R–K 的邻域。将这些观察合在一起，E、K 两端汇入同一个桥头 M，得到 [E]–[T]–[Q]–[R]–[K]–[M]–[E] 六元环。E 和 K 各自保留的一个碳键位置在这里用满，M 则继续连接含氮 CH 一侧。连续脂肪链、酯化 CH 和含氮邻域因此在同一组连接中贯通。''')

replace_once('约 50–52 ppm 区域虽然包含近邻碳，不同氢组的相关分布仍提供了配对方向。E 所在峰组的主要相关分布偏向较低碳位移一侧，S 所在峰组的分布偏向较高位移一侧。将这一对照与一维碳谱中的 M（50.25 ppm）、J（51.53 ppm）联系起来，M 负责酯化 CH 所在的一侧，J 负责含氧链 CH2 端所在的一侧。这里采用峰区分布与一维碳坐标的联合配对，随后再用各自四个邻接位置核对连接。',
'''桥头邻域建立后，我们再把它与具体季碳峰位配对。约 50–52 ppm 区域有多个近邻碳，其中 K、L 已通过 DEPT、HSQC 和乙基自旋系统分配为 CH、CH2；留给两个饱和桥头的是无氢碳 M（50.25 ppm）和 J（51.53 ppm）。E 所在峰组的 HMBC 分布偏向较低碳位移一侧，S 所在峰组的分布偏向较高位移一侧。结合一维碳谱坐标，酯化 CH 这一侧配到 M，含氧链 CH2 端这一侧配到 J。随后，E、S 所联系的其他碳区和两个季碳的四个邻接位置继续核对这一配对。''')

replace_once('空间谱也给出了对这一侧的独立核对。E 所在的约 5.27 ppm 峰组与 K、N 所在的约 1.45、1.65 ppm 氢区相互接近，U 甲基又与 K 氢有 NOESY 联系。这组空间邻域与 E、K、N 聚集在 M 一侧的连接相呼应。长程相关同时补足了这个邻域：E 的氢联系约 44 ppm 和约 66–67 ppm 两个碳区，N 的氢又联系约 75–77 ppm 的含氧 CH 区。把这些联系与已经闭合的六元环合在一起，M 的四个碳连接确定为 E、K、N、H。E 对 N、H 的联系分别沿“氢–[E]–[M]–[N]”和“氢–[E]–[M]–[H]”传递，N 对酯化 CH 一侧的联系则沿反方向核对同一个桥头。此时借助 NOESY 检查的是片段在骨架中的邻近关系，具体取代基的朝向留到下一部分统一表述。',
'''接下来补足 M 的另外两个邻接位置。E 的氢还联系约 44 ppm 和约 66–67 ppm 两个碳区，分别接入 N 所在的脂肪 CH 邻域和 H 所在的含氮 CH 邻域。M 因而连接 E、K、N、H：E 对 N、H 的联系分别沿“氢–[E]–[M]–[N]”和“氢–[E]–[M]–[H]”经过三根键，E 对 M 本身的联系则经过两根键。用同一个季碳汇合这三类相关，既接上已有六元环，也满足 M 的四个单键位置。

空间谱随后核对这一邻域。E 所在的约 5.27 ppm 峰组与 K、N 所在的约 1.45、1.65 ppm 氢区接近，U 甲基又与 K 氢有 NOESY 联系，这些观察与 E、K、N 聚集在同一桥头一侧相呼应。此处共价连接沿 HMBC 与价态建立，NOESY 从空间上核对已经组装的片段；取代基的 α、β 朝向留到下一部分统一讨论。''')

replace_once('含氮桥落实后，另一侧从含氧氢链展开。N、两个含氧 CH、P、S 形成的片段，需要在 CH2 端 S 接回骨架。S 的氢同时关联约 50–52 ppm 桥头区、约 44 ppm 区域和 D 所在的约 77 ppm 区域；N 的氢又关联 S 的约 31.8 ppm 区域。这两端互相核对，将 N 与 S 汇合到同一个桥头 J。S 对 D 的联系随即给出 J 的含氧邻接位置，O 在含氮桥接入后保留的最后一个碳键也在这一侧接到 J。因此，J 的四个碳连接为 S、N、D、O，含氧链由此闭合为 [J]–[N]–[G]–[P]–[F]–[S]–[J]。N 连接 M、J、G，O 连接 V、J、H，它们各带一个氢，价态完整。在这个连接中，S 对 N、D 分别沿“氢–[S]–[J]–[N]”和“氢–[S]–[J]–[D]”传递，N 对 S 的联系沿同一桥头反向核对。J 的四个单键全部落实，两个桥头在这一步将脂肪环、含氮桥和含氧链结合为同一个多环结构。',
'''含氮桥落实后，另一侧从含氧氢链展开。N、两个含氧 CH、P、S 形成的片段，需要在 CH2 端 S 接回骨架。S 的氢同时关联桥头碳区、约 44 ppm 区域和 D 所在的约 77 ppm 区域；N 的氢又关联 S 的约 31.8 ppm 区域。S 已接到含氧链末端并带两个氢，余下一个碳键位置用于接回季碳。把 N、S 两端的联系汇合到 J，便得到“氢–[S]–[J]–[N]”与反向的“氢–[N]–[J]–[S]”两条三键路径，含氧链随之沿 [J]–[N]–[G]–[P]–[F]–[S]–[J] 闭合。

S 对约 77 ppm 碳区的联系接着给出 J 的含氧邻接位置 D，路径为“氢–[S]–[J]–[D]”。O 在含氮桥接入后已连接 V、H，再带一个氢，还保留一个碳键位置；这一位置接到 J 后，J 的四个邻接碳成为 S、N、D、O。N 连接 M、J、G，O 连接 V、J、H，它们各带一个氢，价态完整。两个季碳的邻接位置和各链端的剩余价态在这里同时落实，脂肪环、含氮桥与含氧链由此连成同一个多环结构。

N 在这一步同时承担两个桥头之间的连接。它的氢对约 75–77 ppm 含氧 CH 碳区的联系，在完整邻域中分别由“氢–[N]–[M]–[E]”和“氢–[N]–[J]–[D]”解释。这一区域包含 E、D 两个相近的含氧碳位置，配对采用两侧成组相关和已建立的连接；N 对 S 的约 31.8 ppm 联系则单独核对 J 一侧。这样，同一个 N 氢组的联系分别接回酯化六元环和含氧链，两个桥头的分工获得了跨片段的核对。

![桥头两侧的关键 HMBC 碳区联系](@NEW@/图40_桥头两侧的长程联系.png)

图40按 E、N、S 三组氢分别展示含氮 CH、含氧 CH 和 S 所在碳区的 HMBC。含氧 CH 窗口保留区域标注，具体配对结合图17中的桥头分布及下图中的邻接路径完成。''')

replace_once('图19将 M 和 J 的连接分工分别着色。M 连接 E、K、N、H，J 连接 O、N、S、D；字母均为碳谱标签，图中的“氮”另指氮原子。',
'''图19分别画出 M、J 的四个邻接碳，并列出两侧的主要相关路径。线段表示本阶段组装出的单键，下方路径用于解释对应区域的 HMBC。A–X 均为碳标签，CH(OAc)、CH(OH) 和 CH(N) 分别说明酯化、羟基和含氮环境。

这组归属同时完成了峰位配对和片段连接两项判断。仅交换 M、J 的碳峰标签，两个季碳的价态和分子式计数仍相同，但 E 偏低位移、S 偏高位移的相关分布会与所配碳峰错开。因此，50.25 ppm 与 51.53 ppm 的配对依据来自一维坐标和两组 HMBC 的分布对照；E、K、N、H 共用一侧桥头，S、N、D、O 共用另一侧桥头，则由上面的相关路径、链端位置和满价检查共同确定。两项判断合在一起，得到 M 为酯化六元环桥头、J 为含氧链闭环桥头的明确归属。''')

replace_once('图20将烯氢的长程相关与 D–B–P 连接并列展示。P 对 B 的较弱联系已经放入图17，和此图中的烯氢相关从两端共同核对双键位置。',
'''图20将实际烯氢相关与局部 D–B–P 连接并列展示。烯氢分别沿“氢–[C]–[B]–[D]”和“氢–[C]–[B]–[P]”联系两侧碳，B 的一个双键和两个单键合计四价。P 对 B 的较弱联系见图17，与烯氢从另一端共同核对双键位置。''')

replace_once('| 检查的安排 | 已建立的局部事实 | 本次判断 |','| 检查的连接或归属 | 已建立的局部事实 | 本次判断 |')
replace_once('| 将 H 再接到 K |','| 交换 M、J 的碳峰标签 | E、S 的桥头区相关分别偏向较低、较高碳位移，一维碳谱给出 50.25、51.53 ppm 两个无氢碳。 | 保留 M 对应酯化一侧、J 对应含氧链一侧的配对，使两组分布与碳峰同时吻合。 |\n| 将 H 再接到 K |')
replace_once('这张表集中说明几处容易影响连接的判断，并写明每项检查所用的前提。完整结构由上述甲基邻域、连续氢链、桥头分布、双键两端联系和价态共同建立，随后再作全分子核对。',
'''这些比较承接已建立的片段，每一次排除都有具体的相关或价态依据。甲基邻域首先汇合两段脂肪链，M 闭合酯化六元环，随后 K 的满价与 V 的 CH2 类型把含氮桥落实到 O 端；J 再汇合含氧链和 D，最后 D、P 保留的碳键位置接入末端双键。前一步得到的连接成为下一步的限制条件，后一步的闭环、价态和区域相关又回头核对前面的安排。完整结构由这些相互支持的判断逐步建立。''')

replace_once('平面结构完成后，我们统一检查 NOESY 中的空间邻域，并采用同一套 α、β 参照来表述相对朝向。NOESY 首先给出氢之间的空间接近，取代基的朝向则由这些联系在刚性骨架中的位置解释。谱图的红、蓝颜色分别记录相关峰的相位，与结构图中的 α、β 面各自承担不同的信息。',
'''平面结构完成后，各个碳的连接、乙酸酯的位置、含氮桥及三个羟基的位置已经落实。接下来，我们将 NOESY 中的氢区换成相应结构编号，统一比较它们在刚性骨架上的空间邻域。NOESY 给出氢之间的空间接近，取代基的朝向则由这些联系在骨架中的位置解释。后文采用同一套 α、β 参照；谱图的红、蓝颜色继续表示相关峰的相位。''')
replace_once('另外两组含氧氢 F、G 对应 C13、C11，同处约 4.00 ppm 区域。NOESY 给出这一合并区对 H20 和 H17 的空间联系，说明两个 OH 位点所在的片段与含氮桥、末端双键附近的氢发生空间接近。原图仍将两组含氧氢合并显示，因此本稿把这两处羟基的位置确定为 C11、C13，而各自的 α、β 取向保留未定，并在最终结构中使用波浪键。',
'''最后检查 C11、C13 的两个含氧氢。前面的 HSQC、含氧氢链与桥头连接已将两个 OH 安排到这两个 CH 上，因此羟基位置属于已经完成的平面连接归属。F、G 对应的氢同处约 4.00 ppm 区域，NOESY 给出这一合并区对 H20、H17 的空间联系，将含氧片段与含氮桥及末端双键的空间邻域联系起来。原图在这里显示的是两个含氧氢的合并信号，所以各自 OH 的 α、β 取向单列为未定，并在最终结构中以波浪键表示。''')

replace_once('整个分析从分子式与碳氢清单开始，先确定外接片段、三个羟基和六个独立环，再由局部自旋系统、甲基邻域及长程相关逐步构成碳环。两个桥头的连接完成后，含氮桥和末端双键通过剩余价态落实到各自的位置。结构中二十四个碳、五个氧、一个氮和三十五个氢全部对应，六条独立闭合路线也与八个不饱和度一致。最终得到的六环结构带 N-乙基、C1–OAc 及 C11、C13、C15 三个 OH；C1–OAc 归为 α 向，C15–OH 归为 β 向，C11、C13 的 OH 取向以波浪键保留。',
'''分析至此，官能团、各片段的共价连接与元素计数共同确定了完整六环平面结构。它带有 N-乙基、C1–OAc 及 C11、C13、C15 三个 OH；C7–C20 构成含氮桥一侧的碳桥，C16=C17 通过 C15、C12 接入骨架。二十四个碳、五个氧、一个氮和三十五个氢全部对应，六条独立闭合路线与八个不饱和度一致，各组重叠积分也得到相应的碳氢归属。

在这一平面结构上，NOESY 的空间邻域支持 C1–OAc 为 α 向，并结合桥环几何将 C15–OH 归为 β 向。C11、C13 的羟基位置已确定，各自取向以波浪键保留。最终图将完整平面连接与本题获得的相对构型信息同时表达，归属表中的氢数、碳位移和取代位置与之逐项对应。''')

text=text.replace('@NEW@',NEW.as_posix())
assert oldtext[:oldtext.index('## 第五部分')]==text[:text.index('## 第五部分')], 'Keep parts 1–4 and their numerical data unchanged.'
assert not re.search(r'Pendulumine|denudatine|napelline|hetidine|10\.1039|26392',text,re.I)
assert '11β–OH' not in text and '13α–OH' not in text
matches=list(re.finditer(r'^!\[([^\]]*)\]\(([^)]+)\)',text,flags=re.M))
assert len(matches)==27,len(matches)
mapping={}
for i,m in enumerate(matches,1):
    n=int(re.match(r'图(\d+)_',Path(m.group(2)).name).group(1));assert n not in mapping;mapping[n]=i
OUT.mkdir();(OUT/'配图').mkdir()
lines=[]
for line in text.splitlines():
    m=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',line)
    if m:
        p=Path(m.group(2));n=int(re.match(r'图(\d+)_',p.name).group(1))
        if n in [19,20]:p=NEW/p.name
        assert p.exists(),p
        dest=OUT/'配图'/re.sub(r'^图\d+_',f'图{mapping[n]:02d}_',p.name)
        shutil.copy2(p,dest);lines.append(f'![{m.group(1)}]({dest.as_posix()})')
    else:lines.append(re.sub(r'图(\d+)',lambda m:'图'+str(mapping.get(int(m.group(1)),int(m.group(1)))),line))
text='\n'.join(lines)+'\n'
md=OUT/'解谱作业_评议加固修订稿_v013.md'
with md.open('x',encoding='utf-8') as f:f.write(text)

# Reuse the reviewed PDF typography while changing only the version and counts.
previous_writer=(ROOT/'谱图文本提取'/'finish_synthesis_v012.py').read_text(encoding='utf-8')
start=previous_writer.index("writer=(ROOT/'谱图文本提取'/'save_homework_v008.py')")
stop=previous_writer.index("exec(compile(converter,'typeset_v012','exec'))",start)
setup=previous_writer[start:stop]
setup=setup.replace("/'v012'","/'v013'").replace('解谱作业_综合正推修订稿_v012.pdf','解谱作业_评议加固修订稿_v013.pdf').replace('解谱作业_综合正推图文稿_v012.zip','解谱作业_评议加固图文稿_v013.zip')
setup=setup.replace("rows[0][0]=='检查的安排'","rows[0][0]=='检查的连接或归属'").replace("'range(1,27)'","'range(1,28)'").replace("'len(image_refs)==26'","'len(image_refs)==27'")
setup=setup.replace("title='乌头属生物碱的谱图解析 综合正推修订稿'","title='乌头属生物碱的谱图解析 评议加固修订稿'")
exec(compile(setup,'converter_setup_v013','exec'))
exec(compile(converter,'typeset_v013','exec'))
def numerical_rows(t):
    return {line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:5]] for line in t.splitlines() if re.match(r'^\| C\d+（',line)}
assert numerical_rows(oldtext)==numerical_rows(text)
after={str(p.relative_to(PREVIOUS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in oldfiles}
assert before==after
record={'version':'v013','previous_version':'v012','previous_files_unchanged':True,'parts_1_to_4_unchanged':True,'all_final_numerical_assignments_unchanged':True,'figures':27,'tables':6,'changes':['Expanded both bridgehead assignments into observed carbon regions, inferred paths, local spin chains and remaining valence.','Explained why swapping carbon-peak labels is a profile/shift mismatch rather than a valence contradiction.','Added four actual HMBC windows and replaced premature full-scaffold sketches with local bridge/alkene diagrams.','Kept C11/C13 OH directions unassigned and separated complete planar connectivity from relative stereochemical conclusions.','Kept the original carbon/formula/OH-count reasoning and all original numerical assignments.'],'previous_version_sha256':before}
with (OUT/'版本记录.json').open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
render=(ROOT/'谱图文本提取'/'render_homework_pdf.py').read_text(encoding='utf-8')
render=render.replace("OUT=ROOT/'解谱作业_正推稿'","OUT=ROOT/'解谱作业_正推稿'/'v013'").replace('解谱作业第一部分和第二部分.pdf','解谱作业_评议加固修订稿_v013.pdf')
exec(compile(render,'render_v013','exec'))
print('v012 preserved; v013 ready for visual review.')
