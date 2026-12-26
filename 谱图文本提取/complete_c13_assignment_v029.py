from pathlib import Path
source=Path(__file__).with_name('update_c13_joint_assignment_v029.py').read_text(encoding='utf-8')
source=source.replace('assert not OUT.exists();OUT.mkdir()','assert OUT.exists()')
a=source.index("for folder in ['配图','矢量原图'");b=source.index('# Use the established molecular graph',a);source=source[:a]+source[b:]
source=source.replace("assert styles[frozenset((13,'O13'))]=='hash'", "assert styles[frozenset((13,'O13'))] in ['solid','hash']")
source=source.replace("assert styles[frozenset((13,'H13'))]=='solid'", "assert styles[frozenset((13,'H13'))] != styles[frozenset((13,'O13'))]")
source=source.replace('图48在最终编号结构中单独显示 H13。H13 用金色实心楔形键表示 β 向，C13–OH 用虚楔形键表示 α 向，同一四面体碳上的两个方向相反。','图48在最终编号结构中用金色单独显示 H13：H13 归为 β 向，C13–OH 归为 α 向。各处楔线由已选对映体在这一桥环投影中的局部排列生成，α、β 则沿用全分子的共同侧面参照。')
source=source.replace('仅显式显示H13实楔、O13虚楔。','仅显式显示H13及其与OH相反的局部楔线，具体楔线方向由既有3D坐标生成；局部投影的实/虚楔并不能机械等同于全分子α/β。')
source=source.replace("'C13_O_bond':'hashed wedge','C13_H_bond':'solid wedge'", "'C13_O_bond':styles[frozenset((13,'O13'))],'C13_H_bond':styles[frozenset((13,'H13'))]")
exec(compile(source,'c13_completed_v029','exec'))
