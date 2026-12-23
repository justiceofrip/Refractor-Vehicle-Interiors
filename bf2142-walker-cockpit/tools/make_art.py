"""One 2048 sheet of DICE's own 2142 artwork (Titan interior, consoles, signs, HUD) + rects in build/art.json."""
import json,numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageChops
S=2048;r='build/dice/ref/';op=lambda n:Image.open(r+n+'.png');sheet=Image.new('RGB',(S,S),(30,31,31));emit=Image.new('RGB',(S,S));A={}
def rect(n,x,y,w,h): A[n]=[x/S,1-(y+h)/S,(x+w)/S,1-y/S]
rng=np.random.default_rng(3)
BASE={'i01':('eu_titan_interior_01_detail',0,0),'i02':('eu_titan_interior_02_detail',512,0),'cs':('eu_controlstation_c',1024,0),'c3':('eu_console3_c',1024,512),'signs':('titan_vb_signs',1536,0),'crack':('eu_titan_interior_crack',1536,512)}
for k,(f,x,y) in BASE.items(): i=op(f).convert('RGB');sheet.paste(i,(x,y));rect(k,x,y,*i.size)
sheet.paste(op('eu_titan_exterior_de_03').convert('RGB').crop((0,0,512,562)),(1024,1024))
def sub(n,k,x0,y0,x1,y1): X,Y=BASE[k][1:];rect(n,X+x0,Y+y0,x1-x0,y1-y0)
rect('door',1024+8,1024+6,496,548)
sub('cells','i01',22,1494,316,1628);sub('panel','i02',512-250,1006,512-44,1134);sub('vents','i02',262,1006,380,1070);sub('grid','i02',386,1006,452,1130)
sub('louvre','i02',104,1348,220,1448);sub('wall','i02',2,350,254,414)
sub('backrest','cs',148,330,264,503);sub('ribs','cs',346,438,450,508);sub('head','cs',452,430,508,508);sub('keypad','cs',10,40,122,112);sub('hatchlet','cs',413,340,467,427)
sub('strip','c3',330,2,510,62);sub('fuse1','c3',296,366,360,430);sub('fuse2','c3',296,442,360,506);sub('fuse3','c3',231,402,293,464);sub('knob','c3',366,360,510,506);sub('keys','c3',448,157,482,263);sub('sq','c3',344,72,416,138);sub('duct','c3',22,440,232,486)
sub('sign_bolt','crack',98,738,250,824);sub('orange','crack',8,546,108,604);sub('box22','crack',86,662,146,698);sub('fusebox','crack',98,830,254,916);sub('pins','crack',2,832,94,888)
for n_,y_,h_ in (('num',551,24),('num2',643,22)):                          # DICE's stencilled serials, laid on their own wall paint
    t_=sheet.crop((1536+126,512+y_,1536+248,512+y_+h_));w_=sheet.crop((60,1090,182,1090+h_));Y_=1024 if n_=='num' else 1060;sheet.paste(ImageChops.multiply(t_,w_),(1800,Y_));rect(n_,1800,Y_,122,h_)
G=np.array([.20,.95,.28],'f4')                                          # DICE phosphor green
def scr(n,x,y,w,h,body,hue=G):
    """body: float array 0..1 (h,w) or (h,w,3). Dark glass, faint scan lines, soft glow, vignette."""
    a=body if body.ndim==3 else body[...,None]*hue
    b=Image.fromarray((a.clip(0,1)*255).astype('u1'));glow=np.asarray(b.filter(ImageFilter.GaussianBlur(5)),'f4')/255
    yy,xx=np.mgrid[0:h,0:w];vg=(1-.35*((xx/w-.5)**2+(yy/h-.5)**2)*2)[...,None];scan=np.where(yy%3==0,.80,1.)[...,None]
    c=(np.array([.045,.060,.058])+a*.80*scan+glow*.30)*vg*(.94+.08*rng.random((h,w,1)))
    i=Image.fromarray((c.clip(0,1)*255).astype('u1'));sheet.paste(i,(x,y));emit.paste(Image.fromarray(((a*.85*scan+glow*.35+.02)*vg).clip(0,1).__mul__(255).astype('u1')),(x,y));rect(n,x,y,w,h)
def hud(n,size=None,rot=0,flip=False,gain=1.6):
    i=op(n).convert('RGBA');a=i.getchannel('A');l=ImageChops.multiply(i.convert('L'),a)
    if flip:l=l.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:l=l.rotate(rot,expand=True)
    if size:l=l.resize(size,Image.LANCZOS)
    return (np.asarray(l,'f4')/255*gain).clip(0,1)
def put(c,a,x,y): h,w=a.shape;H,W=c.shape;x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H);c[y0:y1,x0:x1]=np.maximum(c[y0:y1,x0:x1],a[y0-y:y1-y,x0-x:x1-x])
def sil(n,size,gain=.62):
    i=Image.open('build/ref/sil_%s.png'%n).convert('RGBA');b=i.getbbox();i=i.crop(b);l=np.asarray(i.convert('L').resize(size[:1]+(round(size[0]*i.height/i.width),) if len(size)==1 else size,Image.LANCZOS),'f4')/255;a=np.asarray(i.getchannel('A').resize(l.shape[::-1],Image.LANCZOS),'f4')/255
    gx=np.abs(np.gradient(l)[0])+np.abs(np.gradient(l)[1]);return a*(.20+l*gain)*(1-(gx*4).clip(0,.7))
def side_text(c,x,y,h):                                                  # DICE's unreadable data column, lifted from their gun monitor
    t=np.asarray(op('eu_controlstation_c').convert('RGB').crop((8,332,22,366)).split()[1],'f4')/255;t=((t-.16)*2.2).clip(0,1);w=t.shape[1]*2
    t=np.asarray(Image.fromarray((t*255).astype('u1')).resize((w,t.shape[0]*2),Image.BICUBIC),'f4')/255
    for k in range(0,h,t.shape[0]+8): put(c,t[:max(0,min(h-k,t.shape[0]))],x,y+k)
def border(c,m=6,v=.45): c[m:m+2,m:-m]=v;c[-m-2:-m,m:-m]=v;c[m:-m,m:m+2]=v;c[m:-m,-m-2:-m]=v
w,h=512,320;c=np.zeros((h,w),'f4');border(c);put(c,sil('front',(166,)),173,50);side_text(c,22,26,250);put(c,hud('hud_Land_Mech_EU_driver_step_base',(44,138)),440,92);put(c,hud('hud_Land_Mech_EU_driver_compass_base',(396,22)),64,20);put(c,hud('hud_Air_Attack_gunship_EU_aroundReticule',(130,56)),196,250);scr('s_walker',1024,1600,w,h,c)
w=h=320;m=np.asarray(op('map_suez').convert('L').resize((w,h),Image.LANCZOS),'f4')/255;m=((m-m.min())/(np.ptp(m))*1.0-.18).clip(0,1)*.62;c=m;put(c,hud('hud_Minimap_me_minimapRadar',(300,300),gain=1.1)*.9,10,10);border(c)
for k in range(64,320,64): c[k,8:-8]=np.maximum(c[k,8:-8],.20);c[8:-8,k]=np.maximum(c[8:-8,k],.20)
put(c,hud('hud_Land_APC_EU_Driver_gunner_turret_bearing',(200,200),gain=2),60,150);scr('s_map',1536,1536,w,h,c)
w,h=192,448;c=np.zeros((h,w),'f4');put(c,hud('hud_Air_Attack_gunship_EU_angleAttackBars',(150,770)),21,-160);border(c);scr('s_pitch',1856,1536,w,h,c)
w,h=256,192;c=np.zeros((h,w),'f4');border(c);put(c,sil('side',(122,)),82,16);side_text(c,16,20,140);scr('s_side',1792,512,w,h,c)
w,h=256,256;c=np.zeros((h,w),'f4');border(c);put(c,sil('top',(120,)),68,50);put(c,hud('hud_Land_APC_EU_Mortar_reticule',(200,190)),28,20);scr('s_top',1792,712,w,h,c)
rx=lambda x0,y0,x1,y1:(1024+x0,y0,1024+x1,y1)                            # DICE's own screens on the consoles glow too
for b,g in ((rx(73,48,113,85),1.7),(rx(2,330,105,390),1.4),(rx(2,442,105,500),1.4),(rx(48,243,142,296),1.2)):
    emit.paste(sheet.crop(b).point(lambda v:max(0,min(255,int((v-30)*g)))),b[:2])
d=ImageDraw.Draw(sheet);d.rectangle((1792,980,1823,1011),fill=(225,232,235));ImageDraw.Draw(emit).rectangle((1792,980,1823,1011),fill=(235,245,255));rect('tube',1794,982,28,28)
sheet.save('build/art.png');emit.save('build/art_emit.png');json.dump(A,open('build/art.json','w'),indent=0);print(len(A),'rects')
