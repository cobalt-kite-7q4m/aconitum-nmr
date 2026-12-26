from pathlib import Path
import hashlib
DATA=Path(__file__).resolve().parent;ROOT=DATA.parent;OUT=ROOT/'解谱作业_正推稿'/'v023'
before={str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.rglob('*') if p.is_file()}
assert len(before)==6 and all(p.startswith(('配图/图','配图\\图','矢量原图/图','矢量原图\\图')) for p in before)
source=(DATA/'ring_stereo_bridge_v023.py').read_text(encoding='utf-8')
source=source.replace('from rdkit import Chem','from rdkit import Chem\nfrom rdkit.Chem import rdMolDescriptors',1)
source=source.replace('assert not OUT.exists();OUT.mkdir()','OUT.mkdir(exist_ok=True)',1)
source=source.replace('(OUT/folder).mkdir()','(OUT/folder).mkdir(exist_ok=True)',1)
line="    fig.savefig(OUT/'配图'/(unit['stem']+'.png'),dpi=320,facecolor='white');fig.savefig(OUT/'矢量原图'/(unit['stem']+'.svg'),facecolor='white');plt.close(fig)"
replacement="""    if not (OUT/'配图'/(unit['stem']+'.png')).exists():fig.savefig(OUT/'配图'/(unit['stem']+'.png'),dpi=320,facecolor='white')
    if not (OUT/'矢量原图'/(unit['stem']+'.svg')).exists():fig.savefig(OUT/'矢量原图'/(unit['stem']+'.svg'),facecolor='white')
    plt.close(fig)"""
assert line in source;source=source.replace(line,replacement,1)
exec(compile(source,'complete_ring_stereo_v023','exec'))
assert all(hashlib.sha256((OUT/p).read_bytes()).hexdigest()==digest for p,digest in before.items())
print('Completed the additional diagrams and manuscript; preceding saved images were retained.')
