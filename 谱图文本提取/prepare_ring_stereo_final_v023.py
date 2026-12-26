from pathlib import Path
import json,re
DATA=Path(__file__).resolve().parent;ROOT=DATA.parent;OUT=ROOT/'解谱作业_正推稿'/'v023'
draft=OUT/'解谱作业_环系与立体约束稿_v023.md';text=draft.read_text(encoding='utf-8')
old='两端的三个骨架键共同参与闭合，C10、C7 的排列以及 C20 短桥的位置随之成为成组的几何关系。在通常的四面体键角和键长下，两端都随这组三桥共同安排，桥头的朝向始终牵动三条返回路径。我们据此先把中央核心看成一个受短桥约束的整体。'
new='两端的三个骨架键共同参与闭合，因此在通常的四面体键角和键长下，C10、C7 的桥头排列及其相对于 C20 短桥的关系受到同一组三桥约束。选定一端的骨架排列后，另一端须沿三条返回路径采用匹配的相对排列。我们据此先把中央核心作为一个整体定位，保留这组由闭环限定的内部相对关系。'
assert old in text;text=text.replace(old,new,1)
old='C8、C12 同时承担三条桥的两端，两者在这个单元内部的排列相互联动。我们先保留这组三桥的共同几何关系，再继续判断它相对于中央桥笼怎样排布。'
new='C8、C12 同时承担三条桥的两端，两者在这个单元内部须采用相互匹配的桥头排列。这里先由环约束限定它们的内部相对关系；接下来需要定位的是整组含氧桥笼相对于中央桥笼的配合。两个桥头因此成组处理，后面的空间相关和耦合线索共同核对这组框架的位置。'
assert old in text;text=text.replace(old,new,1)
old='橙色节点用于继续定位含氧桥笼与中央框架的相对配合；紫色位点标出四个含氧取代基的朝向任务。'
new='橙色节点用于继续定位含氧桥笼与中央框架的相对配合，其中 C8、C12 在含氧单元内部已按成组约束处理；紫色位点标出四个含氧取代基的朝向任务。'
assert old in text;text=text.replace(old,new,1)
old='我们以 C18 甲基所在的一侧作为 β 侧，随之将 H5 纳入 β 侧的空间邻域。'
new=old+'这一实际观察为前面由中央短桥和含氮闭环组织起来的骨架组合建立了共同的同侧参照。'
assert old in text;text=text.replace(old,new,1)
assert len(re.findall(r'^!\[',text,re.M))==44
with (OUT/'解谱作业_环系与立体约束稿_v023_正式稿.md').open('x',encoding='utf-8') as f:f.write(text)
source=(DATA/'typeset_manuscript_v022_formal.py').read_text(encoding='utf-8')
source=source.replace("/'v022'","/'v023'")
source=source.replace('解谱作业_二维三维融合稿_v022.md','解谱作业_环系与立体约束稿_v023_正式稿.md')
source=source.replace('解谱作业_二维三维融合稿_v022_正式稿.pdf','解谱作业_环系与立体约束稿_v023_正式稿.pdf')
source=source.replace("paired={28,29,30,31,32,33,35,37,38}","paired={32,33,34,35,36,37,39,41,42}")
source=source.replace('(n in paired or n==26)','(n in paired or n in {25,26,27,28,30})')
needle="        if n in paired|{36} and story and isinstance(story[-1],Paragraph) and story[-1].style.name=='body':block.insert(0,story.pop())"
replacement="""        if n in paired|{25,26,27,28,40}:
            paragraphs=[]
            for _ in range(2 if n in {26,27} else 1):
                if story and isinstance(story[-1],Paragraph) and story[-1].style.name=='body':paragraphs.insert(0,story.pop())
            block=paragraphs+block"""
assert needle in source;source=source.replace(needle,replacement,1)
source=source.replace('len(images)==40','len(images)==44').replace('range(1,41)','range(1,45)').replace("'figures':40","'figures':44")
source=source.replace('二维三维融合稿','环系与立体约束稿').replace('排版检查记录_v022_正式稿.json','排版检查记录_v023_正式稿.json')
with (DATA/'typeset_manuscript_v023_formal.py').open('x',encoding='utf-8') as f:f.write(source)
print('Prepared the strengthened transition and a separately saved manuscript PDF.')
