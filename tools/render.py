import os
import sys,json,struct,numpy as np
from PIL import Image
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'view.py')).read().split("def pts(f):")[0])
def tris(f):
    j,bin_=load(f);T=[]
    def acc(i,dt=np.float32,c=3):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);n=a['count']
        ct={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']];k={'SCALAR':1,'VEC3':3}[a['type']]
        st=v.get('byteStride',0);isz=np.dtype(ct).itemsize*k
        if st and st!=isz:
            raw=np.frombuffer(bin_,dtype=np.uint8,count=st*n,offset=o).reshape(n,st)[:,:isz].copy();return raw.view(ct).reshape(n,k)
        return np.frombuffer(bin_,dtype=ct,count=n*k,offset=o).reshape(n,k)
    def walk(i,M):
        n=j['nodes'][i];M=M@nm(n)
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                X=acc(p['attributes']['POSITION']).astype(float);X=(np.c_[X,np.ones(len(X))]@M.T)[:,:3]
                I=acc(p['indices']).reshape(-1) if 'indices' in p else np.arange(len(X))
                T.append(X[I.reshape(-1,3)])
        for c in n.get('children',[]):walk(c,M)
    for r in j['scenes'][j.get('scene',0)]['nodes']:walk(r,np.eye(4))
    return np.vstack(T)
f=sys.argv[1];eye=np.array(eval(sys.argv[2]),float);tgt=np.array(eval(sys.argv[3]),float);out=sys.argv[4]
T=tris(f);C=T.mean(1);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
fw=tgt-eye;fw/=np.linalg.norm(fw);rt=np.cross(fw,[0,1,0]);rt/=np.linalg.norm(rt);up=np.cross(rt,fw)
W,H=800,450;img=np.zeros((H,W));zb=np.full((H,W),1e9)
# sample points on triangles
k=6;r=np.random.rand(len(T),k,2);m=r.sum(2)>1;r[m]=1-r[m]
P=T[:,None,0]+r[...,0:1]*(T[:,None,1]-T[:,None,0])+r[...,1:2]*(T[:,None,2]-T[:,None,0]);P=P.reshape(-1,3)
sh=np.repeat(np.abs(N@np.array([.3,.8,.5]))*.8+.2,k)
V=P-eye;z=V@fw;ok=z>.1;x=(V@rt)[ok]/z[ok];y=(V@up)[ok]/z[ok];z=z[ok];sh=sh[ok]
px=(W/2+x*W*.6).astype(int);py=(H/2-y*W*.6).astype(int);ok=(px>=0)&(px<W)&(py>=0)&(py<H);px,py,z,sh=px[ok],py[ok],z[ok],sh[ok]
o=np.argsort(-z);img[py[o],px[o]]=sh[o]
Image.fromarray((img*255).astype(np.uint8)).save(out);print('ok',len(T))
