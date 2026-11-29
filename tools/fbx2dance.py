"""Converte le animazioni Mixamo (FBX senza skin) in un unico file compatto dances.bin
per lo scheletro dell'alieno: quaternioni locali int16 a 30 fps + spostamento del bacino."""
import sys,json,struct,math,re
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from fbxparse import parse,props70
TICK=46186158000;FPS=30
def qmul(a,b):
    ax,ay,az,aw=a;bx,by,bz,bw=b
    return (aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz)
def qax(i,deg):
    h=math.radians(deg)/2;v=[0.,0.,0.];v[i]=math.sin(h);return (v[0],v[1],v[2],math.cos(h))
def eul(x,y,z):return qmul(qmul(qax(2,z),qax(1,y)),qax(0,x))   # FBX eEulerXYZ = Rz*Ry*Rx
def qrot(q,v):
    x,y,z,w=q;vx,vy,vz=v
    ix=w*vx+y*vz-z*vy;iy=w*vy+z*vx-x*vz;iz=w*vz+x*vy-y*vx;iw=-x*vx-y*vy-z*vz
    return (ix*w+iw*-x+iy*-z-iz*-y,iy*w+iw*-y+iz*-x-ix*-z,iz*w+iw*-z+ix*-y-iy*-x)
def alien_bones(glb):
    d=open(glb,'rb').read();L=struct.unpack_from('<I',d,12)[0];J=json.loads(d[20:20+L])
    out=[]
    for n in J['nodes']:
        nm=n.get('name','')
        if nm.startswith('mixamorig'):
            b=re.sub(r'_\d+$','',re.sub(r'^mixamorig:?','',nm))
            if b not in out:out.append(b)
    return out
def convert(path,bones):
    r=parse(path);O=r.one('Objects');C=r.one('Connections')
    objs={o.props[0]:o for o in O.kids}
    models={}
    for m in O.find('Model'):models[m.props[0]]=(m.props[1].split('\x00')[0].replace('mixamorig:',''),props70(m))
    cn={}  # curveNode id -> (model name, prop)
    curves={}  # curveNode id -> {'d|X': curve}
    for c in C.find('C'):
        if c.props[0]=='OP':
            ch,pa,pr=c.props[1],c.props[2],c.props[3]
            o=objs.get(ch)
            if o is None:continue
            if o.name=='AnimationCurveNode' and pa in models:cn[ch]=(models[pa][0],pr)
            elif o.name=='AnimationCurve':curves.setdefault(pa,{})[pr]=o
    st=O.one('AnimationStack');stop=props70(st).get('LocalStop',[0])[0]/TICK
    nf=max(2,int(round(stop*FPS))+1)
    def ev(curve,t):
        kt=curve.one('KeyTime').props[0];kv=curve.one('KeyValueFloat').props[0]
        tt=t*TICK
        if tt<=kt[0]:return kv[0]
        if tt>=kt[-1]:return kv[-1]
        lo,hi=0,len(kt)-1
        while hi-lo>1:
            m=(lo+hi)//2
            if kt[m]<=tt:lo=m
            else:hi=m
        a=(tt-kt[lo])/(kt[hi]-kt[lo]);return kv[lo]+(kv[hi]-kv[lo])*a
    chan={}  # (bone,prop) -> [fx,fy,fz] funzioni
    for nid,(b,pr) in cn.items():
        cv=curves.get(nid,{});node=objs[nid];P=props70(node)
        fs=[]
        for ax in 'XYZ':
            k='d|'+ax
            if k in cv:fs.append((lambda c:lambda t:ev(c,t))(cv[k]))
            else:
                v=P.get(k,[0])[0];fs.append((lambda v:lambda t:v)(v))
        chan[(b,pr)]=fs
    mp={v[0]:v[1] for v in models.values()}
    rest=mp['Hips'].get('Lcl Translation',[0,0,0])
    Q=[];H=[]
    for f in range(nf):
        t=f/FPS;row=[]
        for b in bones:
            P=mp.get(b,{});pre=P.get('PreRotation',[0,0,0])
            if (b,'Lcl Rotation') in chan:rx,ry,rz=[fn(t) for fn in chan[(b,'Lcl Rotation')]]
            else:rx,ry,rz=P.get('Lcl Rotation',[0,0,0])
            row.append(qmul(eul(*pre),eul(rx,ry,rz)))
        Q.append(row)
        if ('Hips','Lcl Translation') in chan:H.append([fn(t) for fn in chan[('Hips','Lcl Translation')]])
        else:H.append(list(rest))
    # bacino: niente spostamenti nella stanza, solo il molleggio
    n=len(H);x0,z0=H[0][0],H[0][2];x1,z1=H[-1][0],H[-1][2]
    for i,h in enumerate(H):
        a=i/(n-1);h[0]-=x0+(x1-x0)*a;h[2]-=z0+(z1-z0)*a
    mx=sum(h[0] for h in H)/n;mz=sum(h[2] for h in H)/n
    for h in H:h[0]=max(-18,min(18,h[0]-mx));h[2]=max(-18,min(18,h[2]-mz));h[1]-=rest[1]
    # orientamento medio verso il palco: tolgo l'imbardata media del bacino
    hi=bones.index('Hips');sx=sy=0
    for row in Q:
        fx,fy,fz=qrot(row[hi],(0,0,1));sx+=math.sin(math.atan2(fx,fz));sy+=math.cos(math.atan2(fx,fz))
    yaw=math.atan2(sx,sy);fix=qax(1,-math.degrees(yaw))
    for row in Q:row[hi]=qmul(fix,row[hi])
    for h in H:
        c,s=math.cos(-yaw),math.sin(-yaw);x,z=h[0],h[2];h[0]=c*x+s*z;h[2]=-s*x+c*z
    # continuità dei quaternioni
    for bi in range(len(bones)):
        for f in range(1,nf):
            p=Q[f-1][bi];q=Q[f][bi]
            if p[0]*q[0]+p[1]*q[1]+p[2]*q[2]+p[3]*q[3]<0:Q[f][bi]=tuple(-v for v in q)
    # tempo naturale del ballo: periodicità del molleggio del bacino
    ys=[h[1] for h in H];m=sum(ys)/n;ys=[y-m for y in ys];best=(0,0)
    for lag in range(int(.3*FPS),int(.95*FPS)+1):
        if lag>=n-5:break
        c=sum(ys[i]*ys[i+lag] for i in range(n-lag))/(n-lag)
        if c>best[0]:best=(c,lag)
    bpm=60*FPS/best[1] if best[1] else 0
    while bpm and bpm<85:bpm*=2
    while bpm>170:bpm/=2
    return dict(frames=nf,dur=stop,bpm=round(bpm,1),rest=rest,yaw=round(math.degrees(yaw),1)),Q,H
if __name__=='__main__':
    import glob,os
    bones=alien_bones('/home/claude/area51/assets/idle.glb')
    files=sys.argv[2:];outp=sys.argv[1]
    meta=[];blob=bytearray()
    for f in files:
        name=os.path.basename(f)[:-4]
        try:info,Q,H=convert(f,bones)
        except Exception as e:print('SALTO',name,e);continue
        off=len(blob)
        for f2 in range(info['frames']):
            for q in Q[f2]:blob+=struct.pack('<4h',*[max(-32767,min(32767,int(round(v*32767)))) for v in q])
            blob+=struct.pack('<3h',*[max(-32767,min(32767,int(round(v*40)))) for v in H[f2]])
        info.update(name=name,off=off);meta.append(info)
        print(f"{name:28s} {info['dur']:6.2f}s frames {info['frames']:4d} bpm {info['bpm']:6.1f} yaw {info['yaw']:6.1f}")
    head=json.dumps(dict(bones=bones,fps=FPS,hipsRestY=meta[0]['rest'][1] if meta else 100,posScale=40,clips=meta)).encode()
    head+=b' '*((4-len(head)%4)%4)
    open(outp,'wb').write(struct.pack('<4sI',b'A51D',len(head))+head+blob)
    print('bones',len(bones),'bytes',8+len(head)+len(blob))
