from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/'refine_cif_display_v003.py').read_text(encoding='utf-8').replace('v003','v004')
start=s.index('    for b in bonds:\n',s.index('def draw_model'))
end=s.index('    for i in heavy:objects.append',start)
old=s[start:end]
new='''    def intervals(index,a,c):
        start,end=p[a],p[c];v=end[:2]-start[:2];length=np.linalg.norm(v)
        cuts=[(0,radii[atoms[a]['element']]/length),(1-radii[atoms[c]['element']]/length,1)]
        for j,(u,w) in enumerate(edges):
            if j==index or len({a,c,u,w})<4:continue
            delta=p[u,:2]-start[:2];other=p[w,:2]-p[u,:2]
            den=v[0]*other[1]-v[1]*other[0]
            if abs(den)<1e-9:continue
            t=(delta[0]*other[1]-delta[1]*other[0])/den
            h=(delta[0]*v[1]-delta[1]*v[0])/den
            if 0<t<1 and 0<h<1:
                z=start[2]+t*(end[2]-start[2]);zo=p[u,2]+h*(p[w,2]-p[u,2])
                if z<zo:cuts.append((t-.055/length,t+.055/length))
        for i in heavy:
            if i in (a,c):continue
            t=((p[i,:2]-start[:2])@v)/(length*length)
            if not 0<t<1:continue
            distance=np.linalg.norm(p[i,:2]-(start[:2]+t*v));r=radii[atoms[i]['element']]*1.04
            if distance<r and p[i,2]>start[2]+t*(end[2]-start[2]):
                half=np.sqrt(r*r-distance*distance)/length;cuts.append((t-half,t+half))
        merged=[]
        for a0,b0 in sorted((max(0,a0),min(1,b0)) for a0,b0 in cuts):
            if merged and a0<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],b0))
            else:merged.append((a0,b0))
        return [(merged[j][1],merged[j+1][0]) for j in range(len(merged)-1) if merged[j][1]<merged[j+1][0]]
    for edgeindex,(a,c) in enumerate(edges):
        b=next(b for b in bonds if {b['a'],b['b']}=={a,c})
        start,end=p[a],p[c];v=end[:2]-start[:2]
        perpendicular=np.array([-v[1],v[0]])/np.linalg.norm(v)
        offsets=[np.zeros(2)] if b['order']==1 else [-.045*perpendicular,.045*perpendicular]
        for offset in offsets:
            for t0,t1 in intervals(edgeindex,a,c):
                count=max(2,int((t1-t0)*32))
                for k in range(count):
                    lo=t0+(t1-t0)*k/count;hi=t0+(t1-t0)*(k+1)/count
                    u=start+(end-start)*lo;v1=start+(end-start)*hi
                    label=atoms[a if (lo+hi)/2<.5 else c]['element']
                    objects.append(((u[2]+v1[2])/2,'bond',(u[:2]+offset,v1[:2]+offset,label)))
'''
s=s[:start]+new+s[end:]
s=s.replace("            ax.plot([a[0],c[0]],[a[1],c[1]],color='white',lw=4.5,solid_capstyle='round',zorder=layer)\n",'')
with (root/'refine_cif_display_v004.py').open('x',encoding='utf-8') as f:f.write(s)
t=(root/'molecular_display_v003_template.html').read_text(encoding='utf-8')
start=t.index('  for(const b of data.bonds){')
end=t.index('  data.atoms.forEach',start)
t=t[:start]+'''  const visibleBonds=data.bonds.filter(b=>keep[b.a]&&keep[b.b]);
  function intervals(b,index){
    const a=projected[b.a],c=projected[b.b],dx=c[0]-a[0],dy=c[1]-a[1],length=Math.hypot(dx,dy),cuts=[[0,radii[data.atoms[b.a].element]*scale*state.atom/length],[1-radii[data.atoms[b.b].element]*scale*state.atom/length,1]];
    visibleBonds.forEach((other,j)=>{
      if(j===index||new Set([b.a,b.b,other.a,other.b]).size<4)return;
      const u=projected[other.a],v=projected[other.b],wx=v[0]-u[0],wy=v[1]-u[1],den=dx*wy-dy*wx;
      if(Math.abs(den)<1e-8)return;
      const ex=u[0]-a[0],ey=u[1]-a[1],t=(ex*wy-ey*wx)/den,h=(ex*dy-ey*dx)/den;
      if(t>0&&t<1&&h>0&&h<1&&a[2]+t*(c[2]-a[2])<u[2]+h*(v[2]-u[2])){const gap=Math.max(2.5,.055*scale)/length;cuts.push([t-gap,t+gap]);}
    });
    projected.forEach((q,i)=>{
      if(!keep[i]||i===b.a||i===b.b)return;
      const t=((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(length*length);if(t<=0||t>=1)return;
      const distance=Math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy),r=radii[data.atoms[i].element]*scale*state.atom*1.04;
      if(distance<r&&q[2]>a[2]+t*(c[2]-a[2])){const half=Math.sqrt(r*r-distance*distance)/length;cuts.push([t-half,t+half]);}
    });
    cuts.sort((x,y)=>x[0]-y[0]);const merged=[];
    for(const cut of cuts){const lo=Math.max(0,cut[0]),hi=Math.min(1,cut[1]);if(merged.length&&lo<=merged[merged.length-1][1])merged[merged.length-1][1]=Math.max(hi,merged[merged.length-1][1]);else merged.push([lo,hi]);}
    return merged.slice(0,-1).map((cut,i)=>[cut[1],merged[i+1][0]]).filter(pair=>pair[0]<pair[1]);
  }
  visibleBonds.forEach((b,index)=>{
    const a=projected[b.a],c=projected[b.b],dx=c[0]-a[0],dy=c[1]-a[1],length=Math.hypot(dx,dy),spacing=.045*scale;
    const offsets=b.order===2?[-spacing,spacing]:[0];
    for(const off of offsets)for(const interval of intervals(b,index)){
      const count=Math.max(2,Math.floor((interval[1]-interval[0])*32));
      for(let k=0;k<count;k++){
        const t0=interval[0]+(interval[1]-interval[0])*k/count,t1=interval[0]+(interval[1]-interval[0])*(k+1)/count,ox=-dy/(length||1)*off,oy=dx/(length||1)*off;
        const u=[a[0]+dx*t0+ox,a[1]+dy*t0+oy],v=[a[0]+dx*t1+ox,a[1]+dy*t1+oy];
        const z=a[2]+(c[2]-a[2])*(t0+t1)/2,element=data.atoms[(t0+t1)/2<.5?b.a:b.b].element;
        scene.push({z,type:'bond',u,v,element});
      }
    }
  });
''' +t[end:]
t=t.replace("ctx.lineCap='round';ctx.beginPath();ctx.moveTo(...obj.u);ctx.lineTo(...obj.v);ctx.strokeStyle='#ffffff';ctx.lineWidth=lineWidth+2.0;ctx.stroke();", "ctx.lineCap='round';ctx.beginPath();ctx.moveTo(...obj.u);ctx.lineTo(...obj.v);")
with (root/'molecular_display_v004_template.html').open('x',encoding='utf-8') as f:f.write(t)
print('Prepared a new rendering revision with geometric occlusion intervals and continuous bonds.')
