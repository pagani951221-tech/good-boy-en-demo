# the finished stills for browsers without 3D or with calm motion, taken from the live page: img/s0 to s5, s0-m; and the dog in the hours section.   python src/stills5.py
import sys,os,io,http.server,threading,functools
from PIL import Image
from playwright.sync_api import sync_playwright
D=os.path.abspath(os.path.dirname(__file__)+'/..')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
  for P in(0,1) if len(sys.argv)<2 else (1,):
    w,h=(390,580) if P else (1440,900);g=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},is_mobile=bool(P),has_touch=bool(P),device_scale_factor=2 if P else 1).new_page()
    g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_selector('#dog[data-all]',state='attached',timeout=60000);g.add_style_tag(content='header,.caps,#cat,.still{visibility:hidden!important}.caps *{visibility:hidden!important}.live .pin::after{display:none}'+('.pin{--u:21px!important;--y:216px!important}' if P else ''))
    if P:g.evaluate('dispatchEvent(new Event("resize"))')
    g.evaluate('DOG.m.wait=1e9');g.wait_for_timeout(3600)
    for f in([0] if P else [0,1,2,3,3.94,5]):
      # the first: one side brushed. The others as the page shows them
      g.evaluate('f=>{DOG.hold(f);DOG.m.bt=9}',f);g.wait_for_timeout(2600 if f==1 else 1500);n=f's{round(f)}'+('-m' if P else '');q=f'{D}/img/{n}.webp';Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(q,quality=74 if P else 80,method=6);print(n,os.path.getsize(q)//1024,'KB',flush=True)
if os.path.exists(D+'/src/blend/build/f-whole.png'):
  # the whole dog, clear ground, a soft shadow under him: the section behind has the same blue
  import numpy as np
  i=Image.open(D+'/src/blend/build/f-whole.png').convert('RGBA');k=20/46;i=i.resize((round(i.width*k),round(i.height*k)),1);W,H=1200,1000;o=Image.new('RGBA',(W,H));ox,oy=round(W*.64),60+round(10.5*20);y,x=np.mgrid[0:H,0:W].astype(np.float32);X=(x-ox)/20;Z=(oy-y)/20
  s_=np.clip(.40*np.exp(-(((X-1.6)/12.5)**2+((Z+34.2)/1.7)**2)*1.5)+.42*np.exp(-(((X+4.5)/2.9)**2+((Z+34.6)/.55)**2)*1.4)+.42*np.exp(-(((X-5.1)/2.9)**2+((Z+34.6)/.55)**2)*1.4),0,.8);sh=np.dstack([np.full_like(s_,28),np.full_like(s_,38),np.full_like(s_,92),s_*255]).astype(np.uint8);o=Image.fromarray(sh,'RGBA');o.alpha_composite(i,(ox-round(13.5*20),60));o.save(D+'/img/end.webp',quality=82,method=6);print('end',os.path.getsize(D+'/img/end.webp')//1024,'KB',flush=True)
os._exit(0)
