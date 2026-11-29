import os;HERE=os.path.dirname(os.path.abspath(__file__))
import numpy as np,sys,base64,json
exec(open(os.path.join(HERE,'render.py')).read().split("f=sys.argv[1]")[0])
T=tris('stage.min.glb')
C=T.mean(1);keep=(np.hypot(C[:,0],C[:,2])<18)&(T[:,:,1].min(1)<4.2)&(np.abs(C[:,0])<60)
T=T[keep];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(N,axis=1)/2;Nn=N/(2*A[:,None]+1e-12)
# hide same outliers as runtime: ground plane Object_10 (size>80) excluded by r<18 filter partially; it's at y=0 flat -> acts as floor, fine
R=16.0;CS=.2;G=int(2*R/CS)
cnt=np.clip((A/0.004).astype(int),1,4000)
idx=np.repeat(np.arange(len(T)),cnt)
r=np.random.rand(len(idx),2);m=r.sum(1)>1;r[m]=1-r[m]
P=T[idx,0]+r[:,0:1]*(T[idx,1]-T[idx,0])+r[:,1:2]*(T[idx,2]-T[idx,0])
up=Nn[idx,1]>.7
gx=((P[:,0]+R)/CS).astype(int);gz=((P[:,2]+R)/CS).astype(int);ok=(gx>=0)&(gx<G)&(gz>=0)&(gz<G)
ground=np.zeros((G,G))  # floor default 0
sel=ok&up&(P[:,1]<2.3)&(P[:,1]>-.5)
np.maximum.at(ground,(gz[sel],gx[sel]),P[sel,1])
blocked=np.zeros((G,G),bool)
sel2=ok&(~up|(P[:,1]>2.3))
gzz,gxx,py=gz[sel2],gx[sel2],P[sel2,1]
hb=py-ground[gzz,gxx]
b=(hb>.7)&(hb<1.9)
blocked[gzz[b],gxx[b]]=True
# outside the hall floor ring
yy,xx=np.mgrid[0:G,0:G];wr=np.hypot((xx+.5)*CS-R,(yy+.5)*CS-R);blocked|=wr>15.4
hq=np.clip(np.round(ground/0.02),0,255).astype(np.uint8)
out={'R':R,'CS':CS,'G':G,'h':base64.b64encode(hq.tobytes()).decode(),'b':base64.b64encode(np.packbits(blocked.reshape(-1)).tobytes()).decode()}
json.dump(out,open(os.path.join(HERE,'walkmap.json'),'w'))
print('G',G,'blocked frac',blocked.mean().round(3),'ground max',ground.max().round(2),'center ground',ground[G//2-3:G//2+3,G//2-3:G//2+3].round(2).max())
from PIL import Image
img=np.zeros((G,G,3),np.uint8);img[...,1]=np.clip(ground/1.5*255,0,255);img[blocked]=[255,0,0]
Image.fromarray(img[::-1]).resize((480,480),Image.NEAREST).save(os.path.join(HERE,'walk.png'))
print(len(out['h'])+len(out['b']),'chars')
