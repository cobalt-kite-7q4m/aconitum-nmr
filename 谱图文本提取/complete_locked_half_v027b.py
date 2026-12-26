from pathlib import Path
source=Path(__file__).with_name('draw_locked_half_v027.py').read_text(encoding='utf-8')
source=source.replace('assert not OUT.exists();OUT.mkdir()','assert OUT.exists()')
start=source.index("for folder in ['配图','矢量原图','原有二维图'");end=source.index("for name in ['times.ttf'",start);source=source[:start]+source[end:]
source=source.replace("if isinstance(node.iter,ast.Name) and node.iter.id=='hs':", "if isinstance(node.iter,ast.Name) and node.iter.id=='hs' and any('ax.text' in ast.unparse(b) for b in node.body):")
source=source.replace("elif isinstance(node.iter,ast.List) and any(isinstance(x,ast.Constant) and x.value==12 for x in node.iter.elts):", "elif isinstance(node.iter,ast.List) and any(isinstance(x,ast.Constant) and x.value==12 for x in node.iter.elts) and any(isinstance(x,ast.Constant) and x.value==4 for x in node.iter.elts):")
exec(compile(source,'locked_half_completed_v027b','exec'))
