from pathlib import Path
import ast,re,sys,json,shutil
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OLD=ROOT/'解谱作业_正推稿'/'v027';OUT=OLD.parent/'v028'
assert not OUT.exists();OUT.mkdir()
newnums={27,29,30,31,32}
for folder in ['配图','矢量原图','原有二维图','原有二维矢量图','ChemDraw原稿','三维模型']:
    (OUT/folder).mkdir()
    for p in (OLD/folder).iterdir():
        m=re.match(r'图(\d+)_',p.name)
        if p.is_file() and not(folder in ['配图','矢量原图'] and m and int(m.group(1)) in newnums):shutil.copy2(p,OUT/folder/p.name)

placement='''    placed=[];rects=[];points=np.array([p[:2] for p in pos.values()])
    segments=[(pos[a][:2],pos[b][:2]) for a,b,_ in edges]
    for n in labels:
        origin=pos[n][:2];trials=[]
        half=np.array([.14*len(n)+.055,.20])
        for radius in [.55,.75,1.0,1.3,1.6,1.9]:
            for angle in np.linspace(0,2*np.pi,48,endpoint=False):
                q=origin+radius*np.array([np.cos(angle),np.sin(angle)])
                gap=np.linalg.norm(np.maximum(np.abs(points-q)-half,0),axis=1)
                cost=radius*.055+float(np.sum(np.maximum(0,.19-gap)**2)*1800)
                for start,end in segments:
                    samples=start+np.linspace(0,1,13)[:,None]*(end-start)
                    distance=np.linalg.norm(np.maximum(np.abs(samples-q)-half,0),axis=1)
                    cost+=float(np.sum(np.maximum(0,.10-distance)**2)*650)
                for c,h in rects:
                    gap=np.maximum(np.abs(q-c)-half-h,0)
                    cost+=max(0,.19-np.linalg.norm(gap))**2*2200
                trials.append((cost,q))
        q=min(trials,key=lambda r:r[0])[1];placed.append(q);rects.append((q,half))
        direction=q-origin;length=np.linalg.norm(direction);unit=direction/length
        shrink=min(half[0]/max(abs(unit[0]),1e-6),half[1]/max(abs(unit[1]),1e-6))
        p0=origin+.16*unit;p1=q-(shrink+.04)*unit
        ax.plot([p0[0],p1[0]],[p0[1],p1[1]],lw=.45,color='#97a6b0',zorder=10000)
        ax.text(*q,n,fontsize=9.5,ha='center',va='center',color=color(n),zorder=10001)
'''
def adjust_spatial(source):
    start=source.index('    labels=',source.index('def spatial('));mid=source.index('placed=[];',start)
    # Preserve the label list but replace placement with rectangle-aware avoidance.
    source=source[:mid]+source[mid:]
    end=source.index('    bound=np.array([*pts,*placed])',mid)
    source=source[:mid]+placement.lstrip(' ') if False else source
    # The original label declaration and first placement statements share one line.
    line_start=source.rfind('\n',start,mid)+1
    declaration=source[line_start:mid].rstrip().rstrip(';')+'\n'
    source=source[:line_start]+declaration+placement+source[end:]
    source=source.replace('bound=np.array([*pts,*placed])','bound=np.array([*points,*placed])')
    return source

class RemoveBackground(ast.NodeTransformer):
    def visit_Call(self,node):
        self.generic_visit(node)
        if isinstance(node.func,ast.Attribute) and node.func.attr=='text':node.keywords=[k for k in node.keywords if k.arg!='bbox']
        return node

# Recreate only the four new alternative diagrams, in the manuscript's chosen
# enantiomer. Every stored older figure remains in its previous version folder.
source=(DATA/'draw_skeletal_alternatives_v026.py').read_text(encoding='utf-8')
a=source.index("OLD=ROOT/'解谱作业_正推稿'");b=source.index("for path in ['times.ttf'",a)
source=source[:a]+"OLD=ROOT/'解谱作业_正推稿'/'v027';OUT=OLD.parent/'v028'\n"+source[b:]
needle='    Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)\n'
reflection='''    conf=mol.GetConformer()
    for i in range(mol.GetNumAtoms()):
        p=conf.GetAtomPosition(i);conf.SetAtomPosition(i,(-p.x,p.y,p.z))
    Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
'''
assert source.count(needle)==1;source=source.replace(needle,needle+reflection)
source=source.replace('hpos[12]=(2.48,2.72)',"hpos[12]=(2.48,2.72);hpos[9]=(-.45,.90);offset.update({4:(.31,-.02),5:(-.24,.18),7:(.18,.10),8:(.23,-.06),9:(-.10,.23),10:(.25,-.22),12:(-.20,.17),18:(-.04,-.25),20:(.30,.08)})")
source=source.replace("start=.14/length if a=='N' else 0;end=1-.15/length if b=='N' or isinstance(b,str) and b.startswith('H') else 1", "start=.30/length if a=='N' else 0;end=1-.30/length if b=='N' or isinstance(b,str) and b.startswith('H') else 1")
source=adjust_spatial(source)
source=source.replace("save(fig,'图28_四类骨架相对排列总览')","save(fig,'图29_四类骨架相对排列总览')")
source=source.replace("(candidates[:2],29,'图29_桥笼取向A的两类骨架'),(candidates[2:],30,'图30_桥笼取向B的两类骨架')", "(candidates[:2],30,'图30_桥笼取向A的两类骨架'),(candidates[2:],31,'图31_桥笼取向B的两类骨架')")
source=source.replace("save(fig,'图31_含氮桥闭合与不利骨架排列')", "save(fig,'图32_含氮桥闭合与不利骨架排列')")
source=source.replace('骨架排列配图核验_v026.json','骨架排列配图核验_v028.json')
tree=ast.fix_missing_locations(RemoveBackground().visit(ast.parse(source)));namespace={'__file__':str(DATA/'revise_chiral_reference_labels_v028.py')}
exec(compile(tree,'revised_alternatives_v028','exec'),namespace)
# Independently verify the requested solid wedges before producing the core view.
import matplotlib.pyplot as plt
fig,ax=plt.subplots();styles=namespace['line_drawing'](ax,95);plt.close(fig)
assert styles[frozenset((4,18))]=='solid' and styles[frozenset((5,'H5'))]=='solid'

# Reuse the three-view core composition with the same mirrored model and the
# improved transparent label placement. The partial line drawing still retains
# its full-molecule wedge check before hiding the oxygen-end subgraph.
core=(DATA/'draw_locked_half_v027.py').read_text(encoding='utf-8')
a=core.index("OLD=ROOT/'解谱作业_正推稿'");b=core.index("for name in ['times.ttf'",a)
core=core[:a]+"OLD=ROOT/'解谱作业_正推稿'/'v027';OUT=OLD.parent/'v028'\n"+core[b:]
core=core.replace("tree=ast.parse((DATA/'draw_skeletal_alternatives_v026.py').read_text(encoding='utf-8'))",'tree=alternative_tree')
core=core.replace("hpos[12]=(2.48,2.72)","hpos[12]=(2.48,2.72);hpos[9]=(-.45,.90);offset.update({4:(.31,-.02),5:(-.24,.18),7:(.18,.10),8:(.23,-.06),9:(-.10,.23),10:(.25,-.22),12:(-.20,.17),18:(-.04,-.25),20:(.30,.08)})")
needle='Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)\n'
core=core.replace(needle,"conf=mol.GetConformer()\nfor i in range(mol.GetNumAtoms()):\n    p=conf.GetAtomPosition(i);conf.SetAtomPosition(i,(-p.x,p.y,p.z))\n"+needle,1)
core=core.replace("if isinstance(node.iter,ast.Name) and node.iter.id=='hs':", "if isinstance(node.iter,ast.Name) and node.iter.id=='hs' and any('ax.text' in ast.unparse(b) for b in node.body):")
core=core.replace("elif isinstance(node.iter,ast.List) and any(isinstance(x,ast.Constant) and x.value==12 for x in node.iter.elts):", "elif isinstance(node.iter,ast.List) and any(isinstance(x,ast.Constant) and x.value==12 for x in node.iter.elts) and any(isinstance(x,ast.Constant) and x.value==4 for x in node.iter.elts):")
core=core.replace('已锁定骨架配图核验_v027.json','已锁定骨架配图核验_v028.json')
core_tree=ast.fix_missing_locations(RemoveBackground().visit(ast.parse(core)))
exec(compile(core_tree,'revised_locked_core_v028','exec'),{'__file__':str(DATA/'revise_chiral_reference_labels_v028.py'),'alternative_tree':tree})

text=(OLD/'解谱作业_论文叙述与环系比较稿_v027.md').read_text(encoding='utf-8').replace(OLD.as_posix()+'/',OUT.as_posix()+'/')
needle='以一个共同的手性参照合并整分子镜像后，'
intro='为统一后面所有楔线与空间图，我们先选取图示的一种对映体作为分析参照，使 C18 和 H5 采用朝向观察者的实心楔形键。常规非手性核磁保留这一整分子镜像关系，后面的 α、β 归属均在所选参照中讨论相对构型。\n\n'
assert needle in text;text=text.replace(needle,intro+needle,1)
text=text.replace('以一个共同的手性参照合并整分子镜像后，','在这一共同参照下合并整分子镜像后，',1)
text=text.replace('图27左上将这一侧单独画成楔线骨架，','图27左上将这一侧单独画成楔线骨架，C18 与 H5 均朝向观察者；')
with (OUT/'解谱作业_论文叙述与环系比较稿_v028.md').open('x',encoding='utf-8') as f:f.write(text)
private=DATA/'内部复核记录'/'v028';private.mkdir()
with (private/'对映体参照与标签修正_v028.md').open('x',encoding='utf-8') as f:f.write((DATA/'内部复核记录'/'v027'/'骨架候选与论证范围_v027.md').read_text(encoding='utf-8')+'\n\n本轮新图的整个模型采用镜像，统一到正文既有 C18/H5 实楔线参照，八个骨架碳手性标签全部随镜像共同翻转。距离、键长、键角与能量不变。重新从3D生成2D楔线并独立恢复验证；特设断言C4-C18与C5-H5均为solid。新五图去除所有文本不透明矩形背景，按字宽形成矩形避让区，重新放置三维标签，以细引线定位。旧版所有输出均保留。\n')
with (OUT/'版本记录_v028.json').open('x',encoding='utf-8') as f:json.dump({'previous':'v027','previous_versions_preserved':True,'figures':49,'changed_figure_numbers':[27,29,30,31,32],'C18_H5_solid_wedges_verified':True,'new_figures_opaque_text_backgrounds':0,'CJK_body':'SimSun','CJK_heading':'SimHei','Latin_digits':'Times New Roman','selected_enantiomer_reference_explicit':True},f,ensure_ascii=False,indent=2)
print('Saved v028: solid C18/H5, one enantiomer reference, transparent repositioned labels.')
