from pathlib import Path
import sys,json,subprocess,hashlib,zipfile,math
ROOT=Path(__file__).resolve().parent.parent;DATA=ROOT/'谱图文本提取';OUT=ROOT/'解谱作业_正推稿'/'NOE立体配图_v011'
for name in ['分析工具包','CIF工具包','后续正推核验/分子绘图工具']:sys.path.insert(0,str(DATA/name))
import numpy as np,gemmi
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from PIL import Image,ImageDraw,ImageFont
model=json.loads((OUT/'模型基准.json').read_text(encoding='utf-8'));payload=json.loads((OUT/'NOE视角与配图设置_v011.json').read_text(encoding='utf-8'))
xyz=np.array([a['xyz'] for a in model['atoms']]);labels={a['label']:i for i,a in enumerate(model['atoms'])}
template=(OUT/'原始模型_完整坐标_v009.cif').read_text(encoding='ascii')
folder=OUT/'各视角CIF';folder.mkdir()
def molecule(pos):
    rw=Chem.RWMol()
    for a in model['atoms']:
        atom=Chem.Atom(a['element'])
        if a['element']=='C':atom.SetAtomMapNum(int(a['label'][1:]))
        rw.AddAtom(atom)
    for b in model['bonds']:rw.AddBond(b['a'],b['b'],Chem.BondType.DOUBLE if b['order']==2 else Chem.BondType.SINGLE)
    mol=rw.GetMol();Chem.SanitizeMol(mol);conf=Chem.Conformer(mol.GetNumAtoms());conf.Set3D(True)
    for i,p in enumerate(pos):conf.SetAtomPosition(i,[float(v) for v in p])
    mol.AddConformer(conf);Chem.AssignStereochemistryFrom3D(mol,replaceExistingTags=True)
    return mol
stereo=Chem.MolToSmiles(Chem.RemoveHs(molecule(xyz)));results=[]
entries=[('骨架正面_展示模型',payload['frontUserView']['atomPositions'],payload['views'][2],True),('视角A',xyz,payload['views'][0],False),('视角B',xyz,payload['views'][1],False)]+[(c['id'],xyz,c['rotationMatrix'],False) for c in payload['cases']]
for name,positions,rotation,edited in entries:
    source=np.array(positions);rot=np.array(rotation);position=source@rot+10
    document=gemmi.cif.read_string(template);block=document.sole_block()
    for row in block.find(['_atom_site_label','_atom_site_fract_x','_atom_site_fract_y','_atom_site_fract_z','_atom_site_Cartn_x','_atom_site_Cartn_y','_atom_site_Cartn_z']):
        p=position[labels[row[0]]]
        for j in range(3):row[j+1]=f'{p[j]/20:.9f}';row[j+4]=f'{p[j]:.7f}'
    block.set_pair('_audit_creation_method',gemmi.cif.quote('Approximate display model; manually adjusted front view' if edited else 'Approximate molecular model; rigidly rotated NOE viewing direction'))
    block.set_pair('_chemical_special_details',gemmi.cif.quote('Calculated molecular display coordinates. The C13 relative orientation belongs to the adopted full model and is not independently assigned by the overlapping supplied NMR signals. The front display model preserves aesthetic atom-position edits. These coordinates are not experimental crystal-refinement data.'))
    for row in block.find(['_geom_bond_atom_site_label_1','_geom_bond_atom_site_label_2','_geom_bond_distance']):row[2]=f'{np.linalg.norm(position[labels[row[0]]]-position[labels[row[1]]]):.7f}'
    destination=folder/(name+'_v011.cif')
    with destination.open('x',encoding='ascii') as f:f.write(document.as_string())
    structure=gemmi.make_small_structure_from_block(gemmi.cif.read_string(destination.read_text(encoding='ascii')).sole_block())
    reread={a.label:np.array([a.fract.x,a.fract.y,a.fract.z])*20 for a in structure.sites}
    reread_xyz=np.array([reread[a['label']] for a in model['atoms']]);mol=molecule(reread_xyz)
    assert len(structure.sites)==65 and rdMolDescriptors.CalcMolFormula(mol)=='C24H35NO5'
    assert Chem.MolToSmiles(Chem.RemoveHs(mol))==stereo
    error=max(abs(np.linalg.norm(source[b['a']]-source[b['b']])-np.linalg.norm(reread_xyz[b['a']]-reread_xyz[b['b']])) for b in model['bonds'])
    assert error<5e-8
    results.append({'name':name,'atoms':65,'formula':'C24H35NO5','adoptedStereochemistryPreserved':True,'bondLengthReadbackError':error,'manualDisplayModel':edited})
qa=OUT/'PDF排版检查';qa.mkdir()
pdf=OUT/'NOE逐组二维与三维对照_v011.pdf'
pdftoppm=r'./.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe'
subprocess.run([pdftoppm,'-r','110','-png',str(pdf),str(qa/'page')],check=True,capture_output=True)
pages=sorted(qa.glob('page-*.png'));assert len(pages)==10
sheet=Image.new('RGB',(1740,4*445),'#eef2f5');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for i,page in enumerate(pages):
    im=Image.open(page).convert('RGB');im.thumbnail((560,405));x=(i%3)*580+10;y=(i//3)*445+30
    sheet.paste(im,(x,y));draw.text((x,y-23),f'Page {i+1}',font=font,fill='#334455')
sheet.save(qa/'all-pages.png')
with (OUT/'CIF导出与配图核验_v011.json').open('x',encoding='utf-8') as f:json.dump({'cifCount':len(results),'checks':results,'PDFPages':len(pages),'original2DUnchanged':all(hashlib.sha256((OUT/c['twoDimensionalFile']).read_bytes()).hexdigest()==c['twoDimensionalSHA256'] for c in payload['cases'])},f,ensure_ascii=False,indent=2)
print(json.dumps({'CIFs':len(results),'PDFPages':len(pages),'renderContactSheet':str(qa/'all-pages.png')},ensure_ascii=True))
