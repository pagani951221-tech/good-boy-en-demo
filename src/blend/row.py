# python row.py <out.jpg> <height> <picture> ...    pictures side by side
import sys
from PIL import Image
h=int(sys.argv[2])
def on(f):
    i=Image.open(f)
    if i.mode!='RGBA':return i.convert('RGB')
    b=Image.new('RGBA',i.size,(178,195,237,255));b.alpha_composite(i);return b.convert('RGB')
I=[on(f) for f in sys.argv[3:]];I=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in I];o=Image.new('RGB',(sum(i.width+6 for i in I)-6,h),'#fff');x=0
for i in I:o.paste(i,(x,0));x+=i.width+6
o.save(sys.argv[1],quality=90);print(sys.argv[1],o.size)
