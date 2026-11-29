import json,struct,io,sys
from PIL import Image
def shrink(src,dst,maxs=1024,q=82):
    b=open(src,'rb').read();cl,=struct.unpack('<I',b[12:16]);j=json.loads(b[20:20+cl])
    off=20+cl;bl,=struct.unpack('<I',b[off:off+4]);bin_=b[off+8:off+8+bl]
    imgv={i['bufferView']:k for k,i in enumerate(j.get('images',[])) if 'bufferView' in i}
    out=bytearray();views=j['bufferViews']
    for vi,v in enumerate(views):
        data=bin_[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        if vi in imgv:
            im=Image.open(io.BytesIO(data));im.load()
            alpha=im.mode in('RGBA','LA','P') and im.convert('RGBA').getchannel('A').getextrema()[0]<250
            w,h=im.size;s=min(1,maxs/max(w,h))
            if s<1:im=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
            buf=io.BytesIO()
            if alpha:im.convert('RGBA').save(buf,'PNG',optimize=True);mt='image/png'
            else:im.convert('RGB').save(buf,'JPEG',quality=q,optimize=True);mt='image/jpeg'
            nd=buf.getvalue()
            if len(nd)<len(data) or s<1:data=nd;j['images'][imgv[vi]]['mimeType']=mt
        while len(out)%4:out.append(0)
        v['byteOffset']=len(out);v['byteLength']=len(data);v['buffer']=0;out+=data
    while len(out)%4:out.append(0)
    j['buffers']=[{'byteLength':len(out)}]
    js=json.dumps(j,separators=(',',':')).encode()
    while len(js)%4:js+=b' '
    total=12+8+len(js)+8+len(out)
    o=struct.pack('<III',0x46546C67,2,total)+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+bytes(out)
    open(dst,'wb').write(o);print(src,len(b)//1024,'KB ->',len(o)//1024,'KB')
for f in sys.argv[1:]:shrink(f,f.replace('.glb','.min.glb'))
