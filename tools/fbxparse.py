"""Lettore minimale di FBX binario (Mixamo): nodi, proprietà, array compressi."""
import struct,zlib,sys
class Node:
    __slots__=('name','props','kids')
    def __init__(s,n,p,k):s.name=n;s.props=p;s.kids=k
    def find(s,n):return [k for k in s.kids if k.name==n]
    def one(s,n):
        r=s.find(n);return r[0] if r else None
def parse(path):
    d=open(path,'rb').read()
    if not d.startswith(b'Kaydara FBX Binary'):raise ValueError('non binario')
    ver=struct.unpack_from('<I',d,23)[0];big=ver>=7500
    def prop(o):
        t=chr(d[o]);o+=1
        if t=='Y':return struct.unpack_from('<h',d,o)[0],o+2
        if t=='C':return bool(d[o]),o+1
        if t=='I':return struct.unpack_from('<i',d,o)[0],o+4
        if t=='F':return struct.unpack_from('<f',d,o)[0],o+4
        if t=='D':return struct.unpack_from('<d',d,o)[0],o+8
        if t=='L':return struct.unpack_from('<q',d,o)[0],o+8
        if t in 'SR':
            n=struct.unpack_from('<I',d,o)[0];o+=4;v=d[o:o+n];return (v.decode('utf8','replace') if t=='S' else v),o+n
        if t in 'fdlib':
            n,enc,cl=struct.unpack_from('<III',d,o);o+=12;raw=d[o:o+cl];o+=cl
            if enc==1:raw=zlib.decompress(raw)
            fmt={'f':'f','d':'d','l':'q','i':'i','b':'?'}[t];return list(struct.unpack('<%d%s'%(n,fmt),raw)),o
        raise ValueError('tipo '+t)
    def node(o):
        if big:end,np,pl=struct.unpack_from('<QQQ',d,o);o+=24
        else:end,np,pl=struct.unpack_from('<III',d,o);o+=12
        nl=d[o];o+=1;name=d[o:o+nl].decode();o+=nl
        if end==0:return None,o
        props=[]
        for _ in range(np):v,o=prop(o);props.append(v)
        kids=[]
        while o<end:
            k,o2=node(o)
            if k is None:o=o2;break
            kids.append(k);o=o2
        return Node(name,props,kids),end
    o=27;top=[]
    while o<len(d)-200:
        try:n,o2=node(o)
        except Exception:break
        if n is None:break
        top.append(n);o=o2
    return Node('root',[],top)
def props70(n):
    out={}
    p=n.one('Properties70')
    if p:
        for q in p.find('P'):out[q.props[0]]=q.props[4:]
    return out
if __name__=='__main__':
    r=parse(sys.argv[1]);objs=r.one('Objects')
    from collections import Counter
    print(Counter(k.name for k in objs.kids))
    models=[k for k in objs.find('Model')]
    print('models',len(models),Counter(m.props[2] for m in models))
    print([m.props[1].split('\x00')[0] for m in models][:8])
    gs=r.one('GlobalSettings');print({k:v for k,v in props70(gs).items() if k in('UnitScaleFactor','UpAxis','TimeMode','CustomFrameRate')})
    for st in objs.find('AnimationStack'):print('stack',st.props[1].split('\x00')[0],{k:v for k,v in props70(st).items()})
