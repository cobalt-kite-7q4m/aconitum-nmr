from pathlib import Path
import sys,json,xml.etree.ElementTree as ET,itertools
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'化学线式图_v021i';assert not OUT.exists()
FIG=OUT/'配图';NATIVE=OUT/'ChemDraw原稿';FIG.mkdir(parents=True);NATIVE.mkdir()
sys.path.insert(0,str(ROOT/'分析工具包'));sys.path.insert(0,str(ROOT/'后续正推核验'/'分子绘图工具'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,FancyArrowPatch
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
plt.rcParams.update({'font.family':'Arial','font.size':13,'svg.fonttype':'path','axes.unicode_minus':False})
model=json.loads((ROOT/'后续正推核验'/'完整连接与价态核验.json').read_text(encoding='utf-8'))
letters={v:k for k,v in model['letter_to_structural_number'].items()}
mf=ROOT/'CIF骨架适配_v021'/'本题结构_CIF核心适配模型.mol'
full=Chem.MolFromMolBlock(mf.read_text(encoding='utf-8'),removeHs=False)
Chem.AssignStereochemistryFrom3D(full,replaceExistingTags=True)
corepos={1:(-.866,.5),2:(-1.732,0),3:(-1.732,-1),4:(-.866,-1.5),5:(0,-1),6:(.866,-1.5),7:(1.732,-1),8:(1.732,0),9:(.866,.5),10:(0,0),11:(.866,1.5),12:(1.732,2),13:(1.24,2.866),14:(1.24,.88),15:(2.598,.5),16:(2.598,1.5),17:(3.464,2.0),18:(-.18,-2.23),19:(-1.732,-2.30),20:(0,1.0),21:(-2.15,-.50),22:(-2.65,.366),23:(-1.732,1.86),24:(-2.598,1.36),'N':(-.866,-.5),'OAc':(-.866,1.36),'Ocarbonyl':(-1.732,2.86),'O11':(.05,2.12),'O13':(1.76,3.65),'O15':(3.29,-.18)}
hpos={1:(-1.59,1.03),5:(.50,-1.85),7:(2.49,-1.43),9:(.16,.67),11:(.60,2.40),13:(.35,3.12),14:(2.04,1.12),15:(3.50,.57),17:(3.74,2.83),20:(-.25,1.80)}
offset={1:(-.15,-.18),2:(-.20,.08),3:(-.20,.00),4:(-.16,-.15),5:(-.18,.12),6:(.04,-.22),7:(.16,-.17),8:(.17,-.16),9:(.13,.08),10:(.18,-.08),11:(-.18,-.13),12:(.12,.18),13:(-.19,.13),14:(-.19,-.03),15:(.13,.14),16:(-.16,-.12),17:(.05,-.23),18:(-.28,-.10),19:(-.15,-.17),20:(-.18,.05),21:(-.13,-.19),22:(-.08,.18),23:(-.18,.10),24:(-.17,-.15)}
rear={frozenset(x) for x in [(4,19),(19,'N'),('N',20),(20,10),(20,7),('N',21),(12,13),(13,14),(14,8)]}
blue='#216e96';red='#b33442';records=[]

def build(active=(),wave=False):
    m=Chem.Mol(full)
    ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()}
    H={n:[a.GetIdx() for a in m.GetAtomWithIdx(i).GetNeighbors() if a.GetSymbol()=='H'] for n,i in ids.items()}
    xyz=np.array(m.GetConformer().GetPositions())
    selected={}
    for n in active:
        if n==18:continue
        parent_other=13 if n==17 else 15 if n==14 else None
        idx=min(H[n],key=lambda i:np.linalg.norm(xyz[i]-xyz[ids[parent_other]])) if parent_other else H[n][0]
        m.GetAtomWithIdx(idx).SetAtomMapNum(700+n);selected[n]=idx
    for a in m.GetAtoms():
        if a.GetSymbol()=='H' and a.GetAtomMapNum()<700:a.SetAtomMapNum(0)
    params=Chem.RemoveHsParameters();params.removeMapped=False
    m=Chem.RemoveHs(m,params)
    ids={a.GetAtomMapNum():a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum() and a.GetAtomMapNum()<700}
    H={a.GetAtomMapNum()-700:a.GetIdx() for a in m.GetAtoms() if a.GetAtomMapNum()>=700}
    extra={'N':next(a.GetIdx() for a in m.GetAtoms() if a.GetSymbol()=='N')}
    for name,c in [('OAc',1),('O11',11),('O13',13),('O15',15)]:extra[name]=next(a.GetIdx() for a in m.GetAtomWithIdx(ids[c]).GetNeighbors() if a.GetSymbol()=='O')
    extra['Ocarbonyl']=next(a.GetIdx() for a in m.GetAtomWithIdx(ids[23]).GetNeighbors() if a.GetSymbol()=='O' and a.GetIdx()!=extra['OAc'])
    preferred=[(1,'OAc'),(4,18),(11,'O11'),(13,'O13'),(15,'O15')]
    for c,leaf in preferred:
        a=ids[c];b=ids[leaf] if isinstance(leaf,int) else extra[leaf]
        bond=m.GetBondBetweenAtoms(a,b)
        if bond.GetBeginAtomIdx()!=a:
            orders={i:[n.GetIdx() for n in m.GetAtomWithIdx(i).GetNeighbors()] for i in (a,b)}
            rw=Chem.RWMol(m);rw.RemoveBond(a,b);rw.AddBond(a,b,Chem.BondType.SINGLE);m=rw.GetMol()
            for i,oldorder in orders.items():
                atom=m.GetAtomWithIdx(i)
                now=[n.GetIdx() for n in atom.GetNeighbors()]
                perm=[oldorder.index(n) for n in now]
                parity=sum(perm[j]>perm[k] for j in range(len(perm)) for k in range(j+1,len(perm)))%2
                if parity:atom.InvertChirality()
    expected={c:str(m.GetAtomWithIdx(ids[c]).GetChiralTag()) for c,_ in preferred}
    names={**ids,**extra};pos=dict(corepos)
    for n,i in H.items():names['H'+str(n)]=i;pos['H'+str(n)]=hpos[n]
    conf=Chem.Conformer(m.GetNumAtoms());conf.Set3D(False)
    for name,i in names.items():conf.SetAtomPosition(i,(*pos[name],0))
    m.RemoveAllConformers();m.AddConformer(conf);conf=m.GetConformer()
    for b in m.GetBonds():b.SetBondDir(Chem.BondDir.NONE)
    styles={}
    for c,leaf in preferred:
        a=ids[c];b=ids[leaf] if isinstance(leaf,int) else extra[leaf]
        bd=m.GetBondBetweenAtoms(a,b);Chem.WedgeBond(bd,a,conf)
        styles[frozenset((c,leaf))]='wave' if wave and c==13 else 'solid' if bd.GetBondDir()==Chem.BondDir.BEGINWEDGE else 'hash'
        if wave and c==13:bd.SetBondDir(Chem.BondDir.UNKNOWN)
    for n,i in H.items():
        if n in [14,17]:continue
        bd=m.GetBondBetweenAtoms(ids[n],i);Chem.WedgeBond(bd,ids[n],conf)
        styles[frozenset((n,'H'+str(n)))]= 'solid' if bd.GetBondDir()==Chem.BondDir.BEGINWEDGE else 'hash'
    assert rdMolDescriptors.CalcMolFormula(m)=='C24H35NO5'
    for atom in m.GetAtoms():atom.SetAtomMapNum(0)
    return m,names,pos,styles,expected

def cross(p,q,r,s):
    v=q-p;w=s-r;d=r-p;den=v[0]*w[1]-v[1]*w[0]
    if abs(den)<1e-8:return None
    t=(d[0]*w[1]-d[1]*w[0])/den;u=(d[0]*v[1]-d[1]*v[0])/den
    return t if .04<t<.96 and .04<u<.96 else None

def diagram(ax,active=(),route=(),wave=False,numbered=False,edges=None,mode='numbers',planar=False):
    m,names,pos,styles,expected=build(active,wave)
    drawn=list(model['edges']) if edges is None else list(edges)
    drawn+= [(n,'H'+str(n)) for n in active if n!=18]
    touched={n for e in drawn for n in e}
    bright={frozenset((a,b)) for a,b in zip(route,route[1:])}|{frozenset((n,'H'+str(n))) for n in active if n!=18}
    for a,b in sorted(drawn,key=lambda e:0 if frozenset(e) in rear else 1):
        p=np.array(pos[a]);q=np.array(pos[b]);v=q-p;normal=np.array([-v[1],v[0]])/np.linalg.norm(v)
        colour=blue if frozenset((a,b)) in bright else '#111111';width=1.9 if colour==blue else 1.15
        start=.0;end=1.0
        if a in ['N','OAc','Ocarbonyl','O11','O13','O15'] or str(a).startswith('H'):start=.14/np.linalg.norm(v)
        if b in ['N','OAc','Ocarbonyl','O11','O13','O15'] or str(b).startswith('H'):end=1-.15/np.linalg.norm(v)
        style=None if planar else styles.get(frozenset((a,b)))
        if style=='solid':
            ax.add_patch(Polygon([p+start*v,p+end*v+.075*normal,p+end*v-.075*normal],closed=True,color=colour));continue
        if style=='hash':
            for t in np.linspace(.12,end,8):
                point=p+t*v;w=.077*t/end
                ax.plot([point[0]-w*normal[0],point[0]+w*normal[0]],[point[1]-w*normal[1],point[1]+w*normal[1]],color=colour,lw=.85)
            continue
        if style=='wave':
            t=np.linspace(start,end,100);line=p+t[:,None]*v+.025*np.sin(np.linspace(0,10*np.pi,100))[:,None]*normal
            ax.plot(line[:,0],line[:,1],color=colour,lw=1);continue
        if frozenset((a,b)) in [frozenset((16,17)),frozenset((23,'Ocarbonyl'))]:
            for d in [-.034,.034]:ax.plot([p[0]+start*v[0]+d*normal[0],p[0]+end*v[0]+d*normal[0]],[p[1]+start*v[1]+d*normal[1],p[1]+end*v[1]+d*normal[1]],color=colour,lw=width)
            continue
        cuts=[]
        if frozenset((a,b)) in rear:
            for c,d in drawn:
                if len({a,b,c,d})<4 or frozenset((c,d)) in rear:continue
                t=cross(p,q,np.array(pos[c]),np.array(pos[d]))
                if t is not None:cuts.extend([t-.038,t+.038])
        bounds=[start]+sorted(cuts)+[end]
        for i in range(0,len(bounds)-1,2):
            pp=p+bounds[i]*v;qq=p+bounds[i+1]*v
            ax.plot([pp[0],qq[0]],[pp[1],qq[1]],color=colour,lw=width,ls=(0,(3.3,2.3)) if frozenset((a,b)) in rear else '-',solid_capstyle='butt')
    for name in touched:
        x,y=pos[name]
        if name=='N':ax.text(x,y,'N',ha='center',va='center',fontsize=15,bbox={'facecolor':'white','edgecolor':'none','pad':1.1})
        elif name in ['OAc','Ocarbonyl','O11','O13','O15']:
            word='O' if name in ['OAc','Ocarbonyl'] else 'HO' if name=='O11' else 'OH'
            ax.text(x,y,word,ha='center',va='center',fontsize=15,bbox={'facecolor':'white','edgecolor':'none','pad':.7})
        elif str(name).startswith('H'):
            ax.text(x,y,'H'+str(name)[1:],ha='center',va='center',fontsize=13,color=blue,bbox={'facecolor':'white','edgecolor':'none','pad':.4})
        elif name==18 and 18 in active:
            ax.text(x,y,'CH$_3$',ha='center',va='center',fontsize=14,color=blue,bbox={'facecolor':'white','edgecolor':'none','pad':.5})
        if isinstance(name,int) and (numbered or name in route):
            dx,dy=offset[name];label=letters[name] if mode=='letters' else str(name)
            ax.text(x+dx,y+dy,label,fontsize=9.5,color='#4b4b4b',ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':.1})
    ax.set_xlim(-3.25,4.02);ax.set_ylim(-2.95,4.05);ax.set_aspect('equal');ax.axis('off')
    for atom in m.GetAtoms():atom.SetAtomMapNum(0)
    return m,names,pos,styles,expected

def arc(ax,pos,a,b,kind='NOE'):
    p=np.array(pos[a]);q=np.array(pos[b]);v=q-p
    allpts=np.array(list(pos.values()))
    def curve(rad):
        t=np.linspace(.1,.9,50)[:,None];control=(p+q)/2+rad*np.array([v[1],-v[0]])
        return (1-t)**2*p+2*(1-t)*t*control+t*t*q
    def cost(rad):
        line=curve(rad)
        return sum(np.sum(np.maximum(0,.23-np.linalg.norm(line-r,axis=1))) for r in allpts)+abs(rad)*.15
    rad=1.7 if a==18 else -.65 if {a,b}=={'H15','H7'} else min([-.30,.30,-.65,.65,-1.20,1.20],key=cost)
    ax.add_patch(FancyArrowPatch(p,q,connectionstyle=f'arc3,rad={rad}',arrowstyle='<->',mutation_scale=13,lw=1.2,color=red,linestyle=(0,(4,3)) if kind=='NOE' else '-',shrinkA=13,shrinkB=13,zorder=15))
    middle=np.array([0,1.48]) if kind=='J' else curve(rad)[25]
    ax.text(*middle,'NOE' if kind=='NOE' else 'J ≈ 9.8 Hz',color=red,fontsize=11,ha='center',va='center',bbox={'facecolor':'white','edgecolor':'none','pad':1.5},zorder=20)
    cp=(p+q)/2+rad*np.array([v[1],-v[0]])
    cubic=[p,p+2/3*(cp-p),q+2/3*(cp-q),q]
    return cubic,middle,kind

def native(name,m,names,pos,styles,route=(),arcdata=None):
    cd=ET.Element('CDXML',{'BondLength':'18','LineWidth':'0.6','BoldWidth':'2','HashSpacing':'2','MarginWidth':'1.6','LabelFont':'3','LabelSize':'10','CaptionFont':'3','CaptionSize':'10','color':'0'})
    fonts=ET.SubElement(cd,'fonttable');ET.SubElement(fonts,'font',{'id':'3','charset':'utf-8','name':'Arial'})
    colours=ET.SubElement(cd,'colortable')
    for c in [(1,1,1),(0,0,0),(.129,.431,.588),(.702,.204,.259)]:ET.SubElement(colours,'color',dict(zip(['r','g','b'],[str(x) for x in c])))
    page=ET.SubElement(cd,'page',{'id':'1','BoundingBox':'0 0 190 175','WidthPages':'1','HeightPages':'1'})
    fragment=ET.SubElement(page,'fragment',{'id':'2'})
    coords=lambda p:((p[0]+3.3)*18,(4.1-p[1])*18)
    inv={i:n for n,i in names.items()}
    for i in range(m.GetNumAtoms()):
        atom=m.GetAtomWithIdx(i);n=inv[i]
        if n=='H17':continue
        x,y=coords(pos[n]);attrs={'id':str(10+i),'p':f'{x:.4f} {y:.4f}','Element':str(atom.GetAtomicNum()),'NodeType':'Element'}
        node=ET.SubElement(fragment,'n',attrs)
        if atom.GetSymbol() in ['O','N','H'] or n==18 and route and route[0]==18:
            label=atom.GetSymbol() if atom.GetSymbol()!='H' else 'H'+str(n)[1:]
            if n in ('O11','O13','O15'):label='HO' if n=='O11' else 'OH'
            if n==18:label='CH3'
            t=ET.SubElement(node,'t',{'p':f'{x:.4f} {y+3:.4f}','Justification':'Center'})
            ET.SubElement(t,'s',{'font':'3','size':'10','face':'0'}).text=label
    bright={frozenset(e) for e in zip(route,route[1:])}
    for b in m.GetBonds():
        a,c=inv[b.GetBeginAtomIdx()],inv[b.GetEndAtomIdx()]
        if 'H17' in (a,c):continue
        key=frozenset((a,c))
        attrs={'id':str(100+b.GetIdx()),'B':str(10+b.GetBeginAtomIdx()),'E':str(10+b.GetEndAtomIdx()),'Order':str(int(b.GetBondTypeAsDouble())),'Z':'10' if key in rear else '20'}
        if key in bright or str(a).startswith('H') or str(c).startswith('H'):attrs['color']='4'
        style=styles.get(key)
        if style:attrs['Display']={'solid':'WedgeBegin','hash':'WedgedHashBegin','wave':'Wavy'}[style]
        elif key in rear:attrs['Display']='Dash'
        ET.SubElement(fragment,'b',attrs)
    for n in (route if route else range(1,25)):
        x,y=coords(np.array(pos[n])+np.array(offset[n]))
        t=ET.SubElement(page,'t',{'id':str(600+n),'p':f'{x:.4f} {y+2:.4f}','Justification':'Center'})
        ET.SubElement(t,'s',{'font':'3','size':'6.5'}).text=str(n)
    if 'H17' in names:
        # H17 is a drawing annotation so the terminal CH2 retains two equivalent H atoms.
        x,y=coords(pos['H17']);x0,y0=coords(pos[17])
        ET.SubElement(page,'graphic',{'id':'480','GraphicType':'Line','BoundingBox':f'{x0:.4f} {y0:.4f} {x:.4f} {y:.4f}','color':'4'})
        t=ET.SubElement(page,'t',{'id':'481','p':f'{x:.4f} {y+3:.4f}','Justification':'Center'})
        ET.SubElement(t,'s',{'font':'3','size':'10','color':'4'}).text='H17'
    if arcdata:
        points,mid,kind=arcdata
        ET.SubElement(page,'curve',{'id':'500','CurvePoints':' '.join(f'{v:.4f}' for p in points for v in coords(p)),'CurveType':'26' if kind=='NOE' else '24','color':'5','HeadSize':'800','Z':'50'})
        x,y=coords(mid);t=ET.SubElement(page,'t',{'id':'501','p':f'{x:.4f} {y:.4f}'})
        ET.SubElement(t,'s',{'font':'3','size':'8','color':'5'}).text='NOE' if kind=='NOE' else 'J ~ 9.8 Hz'
    data=ET.tostring(cd,encoding='utf-8',xml_declaration=True)
    path=NATIVE/Path(name).with_suffix('.cdxml')
    with path.open('xb') as f:f.write(data)
    parsed=Chem.MolsFromCDXML(data.decode('utf-8'))
    assert len(parsed)==1 and rdMolDescriptors.CalcMolFormula(parsed[0])=='C24H35NO5',name
    assert Chem.MolToSmiles(Chem.RemoveHs(parsed[0]),isomericSmiles=False)==Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=False),name
    reference=Chem.RemoveHs(full)
    for atom in reference.GetAtoms():atom.SetAtomMapNum(0)
    matches=reference.GetSubstructMatches(parsed[0],useChirality=True,uniquify=False)
    assert matches, 'Native stereochemistry mismatch: '+name
    return path

def save(fig,name):
    fig.savefig(FIG/name,dpi=240,bbox_inches='tight',facecolor='white')
    fig.savefig(FIG/Path(name).with_suffix('.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)

specs=[('图27_C18甲基与H5的空间参照.png',[18,5],[18,4,5],'NOE'),('图28_H5与H9的同侧联系.png',[5,9],[5,10,9],'NOE'),('图29_H1与H5的空间联系.png',[1,5],[1,10,5],'NOE'),('图30_H1与H9的空间联系.png',[1,9],[1,10,9],'NOE'),('图31_H15与H7的空间联系.png',[15,7],[15,8,7],'NOE'),('图32_H15与H14的空间联系.png',[15,14],[15,8,14],'NOE'),('图34_H9与H11的邻位耦合.png',[9,11],[9,11],'J'),('图36_H11与H20的模型配对.png',[11,20],[11,9,10,20],'NOE'),('图37_H13与烯氢的模型配对.png',[13,17],[13,12,16,17],'NOE')]
for name,active,route,kind in specs:
    fig,ax=plt.subplots(figsize=(8.6,6.8));m,names,pos,styles,expected=diagram(ax,active,route)
    a,b=[n if n==18 else 'H'+str(n) for n in active]
    arrow=arc(ax,pos,a,b,kind)
    save(fig,name);native(name,m,names,pos,styles,route,arrow)
    records.append({'file':name,'visible_carbon_bound_H':active,'colour_route':route,'kind':kind,'native_connectivity_and_formula_parsed_successfully':True})
for name,wave in [('图38_最终结构与当前相对归属.png',True),('图39_文献支持的完整构型模型.png',False)]:
    fig,ax=plt.subplots(figsize=(8.6,6.8));m,names,pos,styles,expected=diagram(ax,wave=wave,numbered=True)
    save(fig,name);native(name,m,names,pos,styles)
fig,axes=plt.subplots(1,2,figsize=(12.2,6.3))
diagram(axes[0],numbered=True);diagram(axes[1],active=[1,5],route=[1,10,5]);arc(axes[1],corepos|{'H1':hpos[1],'H5':hpos[5]},'H1','H5')
axes[0].set_title('Structure numbering',fontsize=13);axes[1].set_title('Only the relevant H atoms are shown',fontsize=13)
save(fig,'图25_结构编号与选择性显示氢.png')
fig,axes=plt.subplots(1,2,figsize=(12.2,6.3))
diagram(axes[0],numbered=True,mode='letters',planar=True);diagram(axes[1],numbered=True,planar=True)
axes[0].set_title('A–X labels',fontsize=13);axes[1].set_title('Carbon numbering',fontsize=13)
save(fig,'图23_字母标签与结构编号.png')
base_edges=[(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(9,11),(11,12),(12,13),(13,14),(4,18),(4,19),(19,'N'),('N',20),('N',21),(21,22),(16,17)]
stages=[[],[(1,10),(5,10),(9,10),(20,10)],[(7,20),(7,8),(8,9),(8,14),(8,15)],[(12,16),(15,16)]]
fig,axes=plt.subplots(2,2,figsize=(12.2,10));edges=list(base_edges)
for index,(ax,new) in enumerate(zip(axes.flat,stages),1):
    edges+=new;diagram(ax,edges=edges,numbered=True,mode='letters',planar=True);ax.set_title(f'({index})',fontsize=14)
save(fig,'图22_骨架连接逐步合并.png')
with (OUT/'化学线式图核验.json').open('x',encoding='utf-8') as f:json.dump({'reference_model':str(mf),'layout':'Regular fused-ring skeleton and explicit rear bridges in a two-dimensional chemical drawing. Conventional stereobonds are computed from the adopted task model.','figures':records,'qualification':'The CDXML files were generated from chemical graph data and parsed for formula/connectivity. ChemDraw desktop UI could not be connected; these are native-format editable drafts, not claimed ChemDraw-rendered exports.'},f,ensure_ascii=False,indent=2)
print('Saved fourteen chemical line drawings and eleven native CDXML drafts.')
