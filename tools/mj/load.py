import json,struct,numpy as np
def load(path):
    d=open(path,'rb').read();L=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+L]);b0=20+L+8;BL=struct.unpack('<I',d[20+L:24+L])[0];binb=d[b0:b0+BL]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ct={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];off=v.get('byteOffset',0)+a.get('byteOffset',0)
        stride=v.get('byteStride',0);size=np.dtype(ct).itemsize*n
        if stride and stride!=size:
            raw=np.frombuffer(binb,dtype=np.uint8,count=stride*a['count'],offset=off).reshape(a['count'],stride)[:,:size].copy()
            return raw.view(ct).reshape(a['count'],n)
        return np.frombuffer(binb,dtype=ct,count=a['count']*n,offset=off).reshape(a['count'],n).copy()
    # world matrix of the mesh node
    N=j['nodes'];par={}
    for i,n in enumerate(N):
        for c in n.get('children',[]):par[c]=i
    def local(n):
        if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
        T=np.eye(4);t=n.get('translation',[0,0,0]);r=n.get('rotation',[0,0,0,1]);s=n.get('scale',[1,1,1])
        x,y,z,w=r;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        T[:3,:3]=R*np.array(s);T[:3,3]=t;return T
    mi=[i for i,n in enumerate(N) if 'mesh' in n][0]
    M=np.eye(4);x=mi
    while x is not None:M=local(N[x])@M;x=par.get(x)
    p=j['meshes'][N[mi]['mesh']]['primitives'][0]
    P=acc(p['attributes']['POSITION']);Nn=acc(p['attributes']['NORMAL']);UV=acc(p['attributes']['TEXCOORD_0'])
    I=acc(p['indices']).ravel() if 'indices' in p else np.arange(len(P))
    P=(np.c_[P,np.ones(len(P))]@M.T)[:,:3];R3=M[:3,:3];Nn=Nn@np.linalg.inv(R3).T;Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)
    img=j['images'][0];v=j['bufferViews'][img['bufferView']];imgb=binb[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
    return P,Nn,UV,I,imgb,j
