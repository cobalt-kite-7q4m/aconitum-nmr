from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parent
base=(ROOT/'enumerate_spectral_connections_v012.py').read_text(encoding='utf-8')
base=base.replace('无模板连接复核_v012','无模板连接复核_v012b')
base=base.replace('compiled=[(index[a]', "# The H-to-51 ppm region also contains the external N-ethyl carbon L.\n# H-N-L is already a 3-bond path, so this is not a separate bridgehead condition.\nconstraints=[row for row in constraints if row[0:2]!=('H',['J','K','M'])]\ncompiled=[(index[a]")
expand=(ROOT/'expand_spectral_connections_v012.py').read_text(encoding='utf-8')
expand=expand.replace('enumerate_spectral_connections_v012.py','enumerate_spectral_connections_v012b.py').replace('无模板连接扩展复核_v012','无模板连接扩展复核_v012b').replace('无模板连接复核_v012','无模板连接复核_v012b')
validate=(ROOT/'validate_spectral_candidates_v012.py').read_text(encoding='utf-8')
validate=validate.replace('enumerate_spectral_connections_v012.py','enumerate_spectral_connections_v012b.py').replace('无模板候选核验_v012','无模板候选核验_v012b').replace('无模板连接复核_v012','无模板连接复核_v012b')
for filename,code in [('enumerate_spectral_connections_v012b.py',base),('expand_spectral_connections_v012b.py',expand),('validate_spectral_candidates_v012b.py',validate)]:
    with (ROOT/filename).open('x',encoding='utf-8') as file:file.write(code)
    subprocess.run([sys.executable,str(ROOT/filename)],check=True)
