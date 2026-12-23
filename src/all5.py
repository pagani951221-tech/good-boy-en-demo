# one sheet from the live page: every stop on the phone in one row, the first screen of the computer below.   python src/all5.py   -> shots/r5-all.jpg
import os,io,http.server,threading,functools
from PIL import Image
from playwright.sync_api import sync_playwright
D=os.path.abspath(os.path.dirname(__file__)+'/..')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
go='f=>{const r=document.querySelector(".show");scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*Math.min(1,(f+.12*(f>0))/6.8),behavior:"instant"})}'
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);L=[]
  for w,h,k in((390,844,2),(1440,900,2000/1440)):
    m=w<700;g=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},is_mobile=m,has_touch=m,device_scale_factor=k).new_page();g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_selector('#dog[data-ready]',state='attached');g.evaluate('DOG.m.bt=99')       # no blink in the sheet
    g.wait_for_function('DOG.hand.on>.95&&DOG.hand.auto&&DOG.hand.Z<3.5',polling='raf',timeout=20000)
    L.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
    if m:
      g.wait_for_selector('#dog[data-all]',state='attached')
      for f in range(1,7):g.evaluate(go,f);g.wait_for_timeout(1950 if f==1 else 2300);L.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
W=2000;tw=(W-6*6)//7;th=round(tw*844/390);d=L[7];S=Image.new('RGB',(W,th+8+round(W*d.height/d.width)),'white')
for i in range(7):S.paste(L[i].resize((tw,th),1),(i*(tw+6),0))
S.paste(d.resize((W,round(W*d.height/d.width)),1),(0,th+8));S.save(D+'/shots/r5-all.jpg',quality=91);print(S.size,os.path.getsize(D+'/shots/r5-all.jpg')//1024,'KB',flush=True);os._exit(0)
