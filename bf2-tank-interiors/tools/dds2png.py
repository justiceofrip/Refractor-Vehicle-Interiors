import sys, os
from PIL import Image
for f in sys.argv[2:]:
    try:
        im=Image.open(f); print(f, im.size, im.mode, open(f,'rb').read(128)[84:88])
        im.convert('RGBA').split()
        im.convert('RGB').save(os.path.join(sys.argv[1], os.path.basename(f)[:-4]+'.png'))
        if 'A' in im.mode: im.getchannel('A').save(os.path.join(sys.argv[1], os.path.basename(f)[:-4]+'_alpha.png'))
    except Exception as e: print(f, e)
