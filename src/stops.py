# every stop of the live page on one sheet.   python src/stops.py <out.jpg> [w h] [f f ...]      f = stop with decimals; without: 0 1 2 3 4 5 6 by real scrolling
import os,sys,io,http.server,threading,functools
from PIL import Image
from playwright.sync_api import sync_playwright
D=os.path.abspath(os.path.dirname(__file__)+'/..');O=sys.argv[1];w,h=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (390,844);FS=[float(v) for v in sys.argv[4:]]
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);m=w<700
  g=b.new_context(viewport={'width':w,'height':h},is_mobile=m,has_touch=m,device_scale_factor=2 if m else 1,screen={'width':w,'height':h}).new_page();E=[]
  g.on('pageerror',lambda x:E.append('PAGE '+str(x)[:900]));g.on('console',lambda x:E.append(x.text[:900]) if x.type in('error','warning') else None);g.on('response',lambda r:E.append(f'{r.status} {r.url[-40:]}') if r.status>=400 else None)
  g.goto(f'http://127.0.0.1:{s.server_port}/');L=[]
  try:g.wait_for_selector('#dog[data-ready]',state='attached',timeout=15000);g.wait_for_selector('#dog[data-all]',state='attached',timeout=30000)
  except Exception as e:print('not ready',E)
  for i in FS or range(7):
    if FS:g.evaluate('f=>{const r=document.querySelector(".show");scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*Math.min(1,(Math.round(f)+.12)/6.8),behavior:"instant"});DOG.hold(f)}',i)
    else:g.evaluate('f=>{const r=document.querySelector(".show");scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*Math.min(1,(f+.12*(f>0))/6.8),behavior:"instant"})}',i)
    g.wait_for_timeout(700 if FS else 1900);L.append(Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=92))).convert('RGB'))
  print('errors',E,flush=True)
n=len(L);k=n if m else 3;tw=min(L[0].width,(2000-6*k)//k);th=round(tw*h/w);S=Image.new('RGB',(k*(tw+6)-6,-(-n//k)*(th+6)-6),'white')
for i,q in enumerate(L):S.paste(q.resize((tw,th),1),(i%k*(tw+6),i//k*(th+6)))
S.save(O,quality=90);print(S.size);os._exit(0)
