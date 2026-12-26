from pathlib import Path
source=Path(__file__).with_name('build_figure_models_v030.py').read_text(encoding='utf-8')
source=source.replace('assert not OUT.exists();OUT.mkdir()','assert OUT.exists()')
a=source.index("for folder in ['配图','矢量原图'");b=source.index("for folder in ['分析工具包'",a);source=source[:a]+source[b:]
a=source.index("fig.savefig(OUT/'配图'");b=source.index("\nWORK=",a);source=source[:a]+"plt.close(fig)\n"+source[b:]
source=source.replace('WORK.mkdir();','WORK.mkdir(exist_ok=True);').replace("(WORK/'各图模型').mkdir()","(WORK/'各图模型').mkdir(exist_ok=True)").replace("(WORK/'原始模型').mkdir()","(WORK/'原始模型').mkdir(exist_ok=True)").replace("(WORK/'用户保存的视角').mkdir()","(WORK/'用户保存的视角').mkdir(exist_ok=True)")
source=source.replace('next(atom.GetNeighbors()).GetAtomMapNum()','atom.GetNeighbors()[0].GetAtomMapNum()')
exec(compile(source,'complete_figure_models_v030','exec'))
