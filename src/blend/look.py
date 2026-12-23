# puts the new pictures into the page's own first screen, old left, new right.   python look.py    needs build/{b,t}-{d,m}.png
import os,sys,io,threading,functools,http.server,base64,numpy as np
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));D=os.path.abspath(H+'/../..');rs=np.random.RandomState(3)
def soft(w,h,r):return np.asarray(Image.fromarray((rs.rand(h//r+2,w//r+2)*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)).astype(float)/255-.5
def mask(w,h,cx,cy,rx,ry,a,k):
    y,x=np.mgrid[0:h,0:w].astype(float);x-=cx;y-=cy;c,s=np.cos(a),np.sin(a);u,v=(x*c+y*s)/rx,(-x*s+y*c)/ry;e=np.sqrt(u*u+v*v)+.42*soft(w,h,int(26*k))+.22*soft(w,h,int(9*k));m=np.clip((1.10-e)/.34,0,1);return (m*m*(3-2*m))[...,None]
def mixed(f,*m):
    b,t=[np.asarray(Image.open(f'{H}/build/{s}-{f}.png').convert('RGB')).astype(float) for s in 'bt'];q=mask(b.shape[1],b.shape[0],*m);im=Image.fromarray((b*(1-q)+t*q).round().astype(np.uint8));im.save(f'{H}/build/new-{f}.png');o=io.BytesIO();im.save(o,'WEBP',quality=90);return 'data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
N={'d':mixed('d',806,398,118,205,.10,1.),'m':mixed('m',150,690,125,235,.10,1.15)}
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
  for f,k,w,h in(('d','d',1440,900),('m','m',390,844),('s','m',360,640)):
    g=b.new_context(viewport={'width':w,'height':h},is_mobile=k=='m',has_touch=k=='m',device_scale_factor=2 if k=='m' else 1).new_page();g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_selector('#dog[data-ready]',state='attached');g.wait_for_timeout(5000);T=[g.screenshot() for _ in range(4) if g.wait_for_timeout(500) is None];A=[max(T,key=lambda t:(np.asarray(Image.open(io.BytesIO(t)).convert('L'))<45).sum())]          # the one without a blink
    g.evaluate("u=>new Promise(r=>{const c=document.querySelector('#dog'),i=new Image();i.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 0';i.onload=()=>{c.style.visibility='hidden';setTimeout(r,300)};c.after(i);i.src=u})",N[k]);A.append(g.screenshot());g.close()
    I=[Image.open(io.BytesIO(a)).convert('RGB') for a in A];o=Image.new('RGB',(I[0].width*2+8,I[0].height),'#fff');o.paste(I[0],(0,0));o.paste(I[1],(I[0].width+8,0));o.save(f'{D}/shots/r5-look-{f}.jpg',quality=93);print(f,o.size,flush=True)
os._exit(0)
