"""The camera picture layer: soft scan lines, dark rim, corner brackets. Alpha over the live view, in DICE's own nose-camera material."""
import io,struct,zipfile,numpy as np
from PIL import Image,ImageDraw,ImageFilter
Z=zipfile.ZipFile(r'G:\BF2142VR\local\before-mech-cockpits\Vehicles_client.zip');HDR=Z.read('eu_titan/textures/eu_titan_hexagons.dds')[:128]
def dds(img,path):
    lv=[];c=img
    while True:
        q=c if min(c.size)>=4 else c.resize((4,4));b=io.BytesIO();q.save(b,'DDS',pixel_format='DXT5');lv.append(b.getvalue()[128:])
        if max(c.size)==1: break
        c=c.resize((max(c.width//2,1),max(c.height//2,1)),Image.BOX)
    h=bytearray(HDR);struct.pack_into('<5I',h,12,img.height,img.width,len(lv[0]),0,len(lv));open(path,'wb').write(bytes(h)+b''.join(lv));print(path,img.size,len(lv))
def layer(n,w,h,period,r,path,copies=1):
    yy,xx=np.mgrid[0:n,0:n];X=(xx+.5)/n*w;Y=(yy+.5)/n*h                    # metres on the glass
    ax,ay=np.abs(X-w/2)-(w/2-r),np.abs(Y-h/2)-(h/2-r);d=r-(np.hypot(ax.clip(0),ay.clip(0))+np.minimum(np.maximum(ax,ay),0))   # distance in from the rounded rim
    line=.5+.5*np.cos(2*np.pi*yy/period);band=np.exp(-((Y/h-.36)/.10)**2)
    a=.045+.115*line+.030*band+.50*np.exp(-(d.clip(0)/.022))+.12*np.exp(-(d.clip(0)/.10));c=np.stack([np.full((n,n),v,float) for v in (9,20,18)],2)
    m=Image.new('L',(n*2,n*2));g=ImageDraw.Draw(m);px=lambda x,y:(x/w*n*2,y/h*n*2);i,l=.060,.085;t=max(3,round(.0022/w*n*2))
    for sx,sy in ((0,0),(1,0),(1,1),(0,1)):
        p=lambda u,v:px(w-i-u if sx else i+u,h-i-v if sy else i+v);g.line([p(0,l),p(0,.030),p(.030,0),p(l,0)],fill=255,width=t)
    for q in ((px(w/2-.012,i),px(w/2+.012,i)),(px(w/2-.012,h-i),px(w/2+.012,h-i)),(px(i,h/2-.012),px(i,h/2+.012)),(px(w-i,h/2-.012),px(w-i,h/2+.012))): g.line(q,fill=255,width=t)
    k=np.asarray(m.resize((n,n),Image.LANCZOS),'f4')/255*.55
    a2=a*(1-k)+k;c=(c*(a*(1-k))[...,None]+np.array([150,196,180])*k[...,None])/np.maximum(a2,1e-4)[...,None]
    im=np.dstack([c,a2*255]).clip(0,255).astype('u1');dds(Image.fromarray(np.hstack([im]*copies),'RGBA'),path)
layer(1024,.94,.70,8,.11,'textures/riesig_screen_main_c.dds');layer(1024,.50,.52,10,.10,'textures/riesig_screen_side_c.dds',2)
dds(Image.new('RGBA',(8,8),(128,128,255,0)),'textures/riesig_screen_b.dds')
