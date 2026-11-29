import json,struct,sys,numpy as np
from PIL import Image,ImageDraw
def load(f):
    b=open(f,'rb').read();cl,=struct.unpack('<I',b[12:16]);j=json.loads(b[20:20+cl]);off=20+cl;bl,=struct.unpack('<I',b[off:off+4]);bin_=b[off+8:off+8+bl];return j,bin_
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),0],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),0],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),0],[0,0,0,1]])
def nm(n):
    if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
    T=np.eye(4);T[:3,3]=n.get('translation',[0,0,0]);R=qm(n.get('rotation',[0,0,0,1]));S=np.diag(list(n.get('scale',[1,1,1]))+[1]);return T@R@S
def pts(f):
    j,bin_=load(f);P=[]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);n=a['count'];st=v.get('byteStride',12)
        arr=np.frombuffer(bin_,dtype=np.float32,count=(n-1)*st//4+3,offset=o).reshape(-1) if st==12 else None
        if st==12:return np.frombuffer(bin_,dtype=np.float32,count=n*3,offset=o).reshape(n,3)
        out=np.zeros((n,3));
        for k in range(n):out[k]=np.frombuffer(bin_,dtype=np.float32,count=3,offset=o+k*st)
        return out
    def walk(i,M):
        n=j['nodes'][i];M=M@nm(n)
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                X=acc(p['attributes']['POSITION']);Xh=np.c_[X,np.ones(len(X))]@M.T;P.append(Xh[:,:3])
        for c in n.get('children',[]):walk(c,M)
    for r in j['scenes'][j.get('scene',0)]['nodes']:walk(r,np.eye(4))
    return np.vstack(P)
f=sys.argv[1];P=pts(f);mn,mx=P.min(0),P.max(0);print(f,'min',mn.round(2),'max',mx.round(2),'size',(mx-mn).round(2))
W=420
def view(a,b,name,flip=True):
    im=Image.new('L',(W,W),0);d=ImageDraw.Draw(im);s=(W-20)/max(mx[a]-mn[a],mx[b]-mn[b])
    for p in P[::max(1,len(P)//60000)]:
        x=10+(p[a]-mn[a])*s;y=10+(p[b]-mn[b])*s;y=W-y if flip else y;d.point((x,y),255)
    return im
row=Image.new('L',(W*3,W));row.paste(view(0,1,'front'),(0,0));row.paste(view(2,1,'side'),(W,0));row.paste(view(0,2,'top',False),(2*W,0));row.save('/tmp/'+f.replace('.glb','.png'))
