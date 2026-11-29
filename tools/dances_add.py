"""Aggiunge animazioni Mixamo (FBX senza skin, 30 fps) al contenitore assets/dances.glb.
Uso: python3 tools/dances_add.py file1.fbx file2.fbx ...
Le clip con lo stesso nome vengono sostituite; le altre restano. Il nome della clip è il nome del file senza .fbx."""
import sys,os,json,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from fbx2dance import convert
GLB=os.path.join(HERE,'..','assets','dances.glb')
def read():
    d=open(GLB,'rb').read();L=struct.unpack_from('<I',d,12)[0];J=json.loads(d[20:20+L]);bo=20+L;bl=struct.unpack_from('<I',d,bo)[0]
    return J['extras']['a51dances'],bytearray(d[bo+8:bo+8+bl])
def write(H,data):
    J={'asset':{'version':'2.0','generator':'Area 51 dances'},'buffers':[{'byteLength':len(data)}],'extras':{'a51dances':H}}
    js=json.dumps(J,separators=(',',':')).encode();js+=b' '*((4-len(js)%4)%4)
    while len(data)%4:data+=b'\0'
    out=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+bytes(data)
    open(GLB,'wb').write(out);return len(out)
def bpm_energy(Q):
    """BPM dal ritmo dei movimenti (somma delle rotazioni di tutte le ossa per fotogramma), con lag interpolato.
    Restituisce (bpm, affidabilità 0-1) oppure (0,0)."""
    import math
    n=len(Q)
    if n<50:return 0,0
    E=[]
    for f in range(1,n):
        s=0
        for a,b in zip(Q[f],Q[f-1]):
            d=abs(sum(x*y for x,y in zip(a,b)));s+=2*math.acos(min(1,d))
        E.append(s)
    m=sum(E)/len(E);E=[e-m for e in E];v0=sum(e*e for e in E)/len(E) or 1
    ac=lambda L:sum(E[i]*E[i-L] for i in range(L,len(E)))/(len(E)-L)
    A={L:ac(L) for L in range(8,26)};best=None
    for L in range(9,25):
        if A[L]>A[L-1] and A[L]>=A[L+1] and (best is None or A[L]>A[best]):best=L
    if best is None:return 0,0
    a1,a2,a3=A[best-1],A[best],A[best+1];den=a1-2*a2+a3;lag=best+(.5*(a1-a3)/den if den<0 else 0)
    bpm=60*30/lag
    while bpm<85:bpm*=2
    while bpm>170:bpm/=2
    return round(bpm,1),A[best]/v0
if __name__=='__main__':
    H,data=read();bones=H['bones'];nb=len(bones);stride=nb*8+6
    # ricompatto: tengo le clip esistenti (tranne quelle sostituite) in ordine
    names=[os.path.basename(f)[:-4] for f in sys.argv[1:]]
    keep=[c for c in H['clips'] if c['name'] not in names];blob=bytearray()
    for c in keep:
        seg=data[c['off']:c['off']+c['frames']*stride];c['off']=len(blob);blob+=seg
    for f,name in zip(sys.argv[1:],names):
        try:info,Q,HP=convert(f,bones)
        except Exception as e:print('SALTO',name,e);continue
        eb,conf=bpm_energy(Q)
        info['bpm']=eb if conf>=.4 else 0;print('   conf',round(conf,2),'stima',eb)
        info.update(name=name,off=len(blob))
        for k in range(info['frames']):
            for q in Q[k]:blob+=struct.pack('<4h',*[max(-32767,min(32767,int(round(v*32767)))) for v in q])
            blob+=struct.pack('<3h',*[max(-32767,min(32767,int(round(v*40)))) for v in HP[k]])
        keep.append(info);print(f"{name:26s} {info['dur']:6.2f}s fr {info['frames']:4d} bpm {info['bpm']:6.1f} yaw {info['yaw']:6.1f} restY {info['rest'][1]:.1f}")
    H['clips']=keep;n=write(H,blob);print('clip',len(keep),'byte',n)
