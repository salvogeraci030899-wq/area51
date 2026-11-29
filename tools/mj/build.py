import sys,io,json,struct;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from load import load
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance
P,Nf,UV,I,imgb,j=load(sys.argv[1] if len(sys.argv)>1 else 'mj_originale.glb')
T=P[I].reshape(-1,3,3);TU=UV[I].reshape(-1,3,2)
# ---- normali lisce per posizione (geometria) ----
key=np.round(T.reshape(-1,3)/2e-4).astype(np.int64);u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel().reshape(-1,3)
fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);area=np.linalg.norm(fn,axis=1,keepdims=True);fnu=fn/np.maximum(area,1e-12)
acc=np.zeros((len(u),3))
for c in range(3):
    e1=T[:,(c+1)%3]-T[:,c];e2=T[:,(c+2)%3]-T[:,c]
    ang=np.arccos(np.clip((e1*e2).sum(1)/np.maximum(np.linalg.norm(e1,axis=1)*np.linalg.norm(e2,axis=1),1e-12),-1,1))
    np.add.at(acc,inv[:,c],fnu*ang[:,None])
VN=acc/np.maximum(np.linalg.norm(acc,axis=1,keepdims=True),1e-12)
TN=VN[inv]  # (F,3,3) normali per angolo
# ---- tassellazione PN-triangles ----
L=3
grid=[];
for a in range(L+1):
    for b in range(L+1-a):
        grid.append((a,b,L-a-b))
grid=np.array(grid,float)/L  # w(for p1),u(p2),v(p3)? use (w,u,v) with w->P1
gi={tuple((g*L).round().astype(int)):k for k,g in enumerate(grid)}
tris=[]
for a in range(L):
    for b in range(L-a):
        c=L-a-b
        tris.append((gi[(a,b,c)],gi[(a+1,b,c-1)],gi[(a,b+1,c-1)]))
        if c-1>0 or True:
            if (a+1,b+1,c-2) in gi:tris.append((gi[(a+1,b,c-1)],gi[(a+1,b+1,c-2)],gi[(a,b+1,c-1)]))
tris=np.array(tris)
P1,P2,P3=T[:,0],T[:,1],T[:,2];N1,N2,N3=TN[:,0],TN[:,1],TN[:,2]
def wij(Pi,Pj,Ni):return ((Pj-Pi)*Ni).sum(1,keepdims=True)
b300,b030,b003=P1,P2,P3
b210=(2*P1+P2-wij(P1,P2,N1)*N1)/3;b120=(2*P2+P1-wij(P2,P1,N2)*N2)/3
b021=(2*P2+P3-wij(P2,P3,N2)*N2)/3;b012=(2*P3+P2-wij(P3,P2,N3)*N3)/3
b102=(2*P3+P1-wij(P3,P1,N3)*N3)/3;b201=(2*P1+P3-wij(P1,P3,N1)*N1)/3
E=(b210+b120+b021+b012+b102+b201)/6;V=(P1+P2+P3)/3;b111=E+(E-V)/2
G=len(grid);w=grid[:,0][None,:,None];uu=grid[:,1][None,:,None];vv=grid[:,2][None,:,None]
def ex(x):return x[:,None,:]
POS=(ex(b300)*w**3+ex(b030)*uu**3+ex(b003)*vv**3+ex(b210)*3*w*w*uu+ex(b120)*3*w*uu*uu+ex(b201)*3*w*w*vv
     +ex(b021)*3*uu*uu*vv+ex(b012)*3*uu*vv*vv+ex(b102)*3*w*vv*vv+ex(b111)*6*w*uu*vv)
NRM=ex(N1)*w+ex(N2)*uu+ex(N3)*vv;NRM/=np.linalg.norm(NRM,axis=2,keepdims=True)
UVO=TU[:,0][:,None,:]*w+TU[:,1][:,None,:]*uu+TU[:,2][:,None,:]*vv
POS=POS.reshape(-1,3);NRM=NRM.reshape(-1,3);UVO=UVO.reshape(-1,2)
F=len(T);IDX=(tris[None,:,:]+(np.arange(F)*G)[:,None,None]).reshape(-1,3)
# winding: keep original orientation
o=np.cross(POS[IDX[:,1]]-POS[IDX[:,0]],POS[IDX[:,2]]-POS[IDX[:,0]]);nf=NRM[IDX].mean(1)
flip=(o*nf).sum(1)<0;IDX[flip]=IDX[flip][:,[0,2,1]]
print('verts',len(POS),'tris',len(IDX))
# ---- scheletro ----
J={}
def put(n,p,par):J[n]=(np.array(p,float),par)
put('Hips',(0,1.00,0),None);put('Spine',(0,1.09,0),'Hips');put('Spine1',(0,1.22,0),'Spine');put('Spine2',(0,1.36,0),'Spine1')
put('Neck',(0,1.60,-0.01),'Spine2');put('Head',(0,1.70,0),'Neck');put('HeadTop_End',(0,1.97,0),'Head')
for s,S in ((1,'Left'),(-1,'Right')):
    put(S+'Shoulder',(0.04*s,1.53,-0.01),'Spine2');put(S+'Arm',(0.19*s,1.54,-0.04),S+'Shoulder');put(S+'ForeArm',(0.44*s,1.385,-0.02),S+'Arm')
    put(S+'Hand',(0.625*s,1.26,0.01),S+'ForeArm');put(S+'HandTip',(0.78*s,1.15,0.04),S+'Hand')
    put(S+'UpLeg',(0.09*s,0.96,0),'Hips');put(S+'Leg',(0.125*s,0.55,0),S+'UpLeg');put(S+'Foot',(0.15*s,0.10,-0.05),S+'Leg')
    put(S+'ToeBase',(0.15*s,0.025,0.07),S+'Foot');put(S+'Toe_End',(0.15*s,0.02,0.14),S+'ToeBase')
names=list(J.keys());ix={n:i for i,n in enumerate(names)}
# segmenti d'influenza: (osso, da, a)
seg=[('Hips',(0,0.92,0),(0,1.09,0)),('Spine',J['Spine'][0],J['Spine1'][0]),('Spine1',J['Spine1'][0],J['Spine2'][0]),('Spine2',J['Spine2'][0],(0,1.56,0)),
     ('Neck',J['Neck'][0],J['Head'][0]),('Head',J['Head'][0],J['HeadTop_End'][0])]
for S in ('Left','Right'):
    seg+= [(S+'Shoulder',J[S+'Shoulder'][0],J[S+'Arm'][0]),(S+'Arm',J[S+'Arm'][0],J[S+'ForeArm'][0]),(S+'ForeArm',J[S+'ForeArm'][0],J[S+'Hand'][0]),
           (S+'Hand',J[S+'Hand'][0],J[S+'HandTip'][0]),(S+'UpLeg',J[S+'UpLeg'][0],J[S+'Leg'][0]),(S+'Leg',J[S+'Leg'][0],J[S+'Foot'][0]),
           (S+'Foot',J[S+'Foot'][0],J[S+'ToeBase'][0]),(S+'ToeBase',J[S+'ToeBase'][0],J[S+'Toe_End'][0])]
def ss(e0,e1,x):t=np.clip((x-e0)/(e1-e0),0,1);return t*t*(3-2*t)
X=POS[:,0];Y=POS[:,1];AX=np.abs(X)
W=np.zeros((len(POS),len(names)))
for b,a,c in seg:
    a=np.array(a,float);c=np.array(c,float);d=c-a;t=np.clip(((POS-a)@d)/(d@d),0,1);dist=np.linalg.norm(POS-(a+t[:,None]*d),axis=1)
    side=1.0
    if b.startswith('Left'):side=ss(-0.02,0.03,X)
    if b.startswith('Right'):side=ss(-0.02,0.03,-X)
    reg=np.ones(len(POS))
    if any(k in b for k in ('UpLeg','Leg','Foot','Toe')):reg=ss(1.07,0.93,Y)
    elif any(k in b for k in ('Arm','Hand')):reg=ss(0.15,0.23,AX)*ss(1.0,1.1,Y)
    elif 'Shoulder' in b:reg=ss(0.02,0.09,AX)*ss(1.40,1.50,Y)
    elif b in ('Hips',):reg=ss(1.15,1.02,Y)
    elif b in ('Spine','Spine1','Spine2'):reg=ss(0.88,1.0,Y)*(1-0.85*ss(0.2,0.3,AX))
    elif b=='Neck':reg=ss(1.5,1.58,Y)
    elif b=='Head':reg=ss(1.6,1.68,Y)
    W[:,ix[b]]+=side*reg/((dist+0.015)**4)
W/=np.maximum(W.sum(1,keepdims=True),1e-12)
top=np.argsort(-W,axis=1)[:,:4];TW=np.take_along_axis(W,top,1);TW[TW<0.02]=0;TW/=TW.sum(1,keepdims=True)
print('max infl hist',np.bincount((TW>0).sum(1)))
# ---- texture ----
im=Image.open(io.BytesIO(imgb)).convert('RGB');im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
im=im.filter(ImageFilter.UnsharpMask(radius=2,percent=90,threshold=2));im=ImageEnhance.Contrast(im).enhance(1.06);im=ImageEnhance.Color(im).enhance(1.08)
tb=io.BytesIO();im.save(tb,'JPEG',quality=88,optimize=True);tex=tb.getvalue()
# ---- scrittura GLB ----
buf=bytearray();views=[];accs=[]
def add(arr,target=None,comp=5126,typ='VEC3',minmax=False):
    while len(buf)%4:buf.append(0)
    off=len(buf);b=arr.tobytes();buf.extend(b);v={'buffer':0,'byteOffset':off,'byteLength':len(b)}
    if target:v['target']=target
    views.append(v);a={'bufferView':len(views)-1,'componentType':comp,'count':int(arr.shape[0]),'type':typ}
    if minmax:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    accs.append(a);return len(accs)-1
aP=add(POS.astype(np.float32),34962,minmax=True);aN=add(NRM.astype(np.float32),34962);aU=add(UVO.astype(np.float32),34962,typ='VEC2')
aJ=add(top.astype(np.uint8),34962,5121,'VEC4')
W8=np.floor(TW*255+0.5).astype(np.int32);W8[:,0]+=255-W8.sum(1);W8=np.clip(W8,0,255).astype(np.uint8)
aW=add(W8,34962,5121,'VEC4');accs[aW]['normalized']=True
aI=add(IDX.astype(np.uint16).ravel(),34963,5123,'SCALAR')
ibm=np.zeros((len(names),16),np.float32)
for n,i in ix.items():M=np.eye(4);M[:3,3]=-J[n][0];ibm[i]=M.T.ravel()
aB=add(ibm,None,5126,'MAT4')
while len(buf)%4:buf.append(0)
toff=len(buf);buf.extend(tex);views.append({'buffer':0,'byteOffset':toff,'byteLength':len(tex)})
nodes=[{'name':'MJ_mesh','mesh':0,'skin':0}]
for n in names:
    p,par=J[n];pp=J[par][0] if par else np.zeros(3);nodes.append({'name':n,'translation':(p-pp).tolist()})
for n in names:
    ch=[1+ix[c] for c in names if J[c][1]==n]
    if ch:nodes[1+ix[n]]['children']=ch
nodes.append({'name':'MJ','children':[0,1+ix['Hips']]})
g={'asset':{'version':'2.0','generator':'A51','extras':{'author':'MrLOCKiDY (Sketchfab)','license':'CC-BY-4.0','note':'tessellato, riggato e texture migliorata per A51'}},
   'scene':0,'scenes':[{'nodes':[len(nodes)-1]}],'nodes':nodes,
   'meshes':[{'name':'MJ','primitives':[{'attributes':{'POSITION':aP,'NORMAL':aN,'TEXCOORD_0':aU,'JOINTS_0':aJ,'WEIGHTS_0':aW},'indices':aI,'material':0}]}],
   'skins':[{'joints':[1+ix[n] for n in names],'inverseBindMatrices':aB,'skeleton':1+ix['Hips']}],
   'materials':[{'name':'MJ','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':0.5},'doubleSided':False}],
   'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],
   'images':[{'bufferView':len(views)-1,'mimeType':'image/jpeg'}],'accessors':accs,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
js=json.dumps(g,separators=(',',':')).encode()
while len(js)%4:js+=b' '
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf)
open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','assets','mj.glb'),'wb').write(out);print('size',len(out))
