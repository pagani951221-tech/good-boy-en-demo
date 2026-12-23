# python sheet.py out.jpg width file ...   puts pictures side by side
import sys
from PIL import Image
o,w=sys.argv[1],int(sys.argv[2]);I=[Image.open(f).convert('RGB') for f in sys.argv[3:]];I=[i.resize((w,i.height*w//i.width),Image.LANCZOS) for i in I];s=Image.new('RGB',(len(I)*(w+4),max(i.height for i in I)));[s.paste(i,(k*(w+4),0)) for k,i in enumerate(I)];s.save(o,quality=90)
