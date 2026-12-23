import sys
from PIL import Image, ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in fs]; h=int(ims[0].height*w/ims[0].width)
s=Image.new('RGB',(cols*w,-(-len(fs)//cols)*h))
for i,(f,im) in enumerate(zip(fs,ims)):
    im=im.resize((w,h)); ImageDraw.Draw(im).text((8,6),f.split('/')[-1][:-4],fill=(255,255,0)); s.paste(im,((i%cols)*w,(i//cols)*h))
s.save(out)
