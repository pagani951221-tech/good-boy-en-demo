# odd visitors: a browser without avif, a device that manages 20 or 12 pictures a second, one that loses its 3D, a slow line.   python src/odd.py
import os,re,io,http.server,threading,functools,time
from PIL import Image
from playwright.sync_api import sync_playwright
D=os.path.abspath(os.path.dirname(__file__)+'/..')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{s.server_port}/';L=[]
slow=lambda ms:'(()=>{const R=requestAnimationFrame;window.requestAnimationFrame=f=>setTimeout(()=>R(f),%d)})()'%ms
def page(b,init=None,html=None):
  c=b.new_context(viewport={'width':390,'height':844},screen={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2);g=c.new_page();g.err=[];g.kb=[]
  g.on('pageerror',lambda e:g.err.append(str(e)[:200]));g.on('console',lambda m:g.err.append(m.text[:200]) if m.type=='error' else None);g.on('response',lambda r:g.kb.append(r.url.split('/')[-1]))
  if init:g.add_init_script(init)
  if html:g.route(U,lambda r:r.fulfill(body=html,content_type='text/html'))
  return g
shot=lambda g:L.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((260,563),1))
state='()=>({live:document.documentElement.classList.contains("live"),stills:document.documentElement.classList.contains("no3d"),px:document.getElementById("dog").width})'
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
  h=open(D+'/index.html',encoding='utf8').read();h2=re.sub(r'<source type="image/avif"[^>]*>','',h);assert h2!=h
  g=page(b,html=h2);g.goto(U);g.wait_for_selector('#dog[data-all]',state='attached',timeout=30000);g.wait_for_timeout(1500);shot(g);print('no avif:',g.evaluate(state),'avif files',sum('.avif' in x for x in g.kb),'webp files',sum('.webp' in x for x in g.kb),g.err,flush=True);g.close()
  for ms in(45,85):
    g=page(b,slow(ms));g.goto(U);g.wait_for_selector('#dog[data-ready]',state='attached',timeout=30000);t=time.time()
    while time.time()-t<24 and not g.evaluate(state)['stills']:g.wait_for_timeout(500)
    print(f'about {1000//(ms+4)} pictures a second: after {time.time()-t:.0f} s',g.evaluate(state),g.err,flush=True);shot(g);g.close()
  g=page(b);g.goto(U);g.wait_for_selector('#dog[data-ready]',state='attached');g.wait_for_timeout(900);LOSE='document.getElementById("dog").getContext("webgl2").getExtension("WEBGL_lose_context").loseContext()';g.evaluate(LOSE);g.wait_for_timeout(1200);g.wait_for_selector('.live #dog[data-ready]',state='attached',timeout=20000);print('3D lost once:',g.evaluate(state),flush=True);g.evaluate(LOSE);g.wait_for_timeout(2500);shot(g)
  g.evaluate('scrollTo(0,document.querySelector(".caps .c2").getBoundingClientRect().top+scrollY)');g.wait_for_timeout(900);shot(g);print('3D lost twice:',g.evaluate(state),g.err,flush=True);g.close()
  g=page(b);c=g.context.new_cdp_session(g);c.send('Network.enable');c.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':200*1024,'uploadThroughput':90*1024});t=time.time();g.goto(U,wait_until='commit')
  g.wait_for_function('document.querySelector(".still img").complete&&document.querySelector(".still img").naturalWidth>0',timeout=60000);a=time.time()-t;g.wait_for_timeout(200);shot(g)
  g.wait_for_selector('#dog[data-ready]',state='attached',timeout=60000);l=time.time()-t;g.evaluate('()=>{const r=document.querySelector(".show");scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*4.12/6.8,behavior:"instant"})}');g.wait_for_timeout(1500);shot(g);e=time.time()-t
  g.wait_for_selector('#dog[data-all]',state='attached',timeout=60000);print(f'200 KB a second, 150 ms away: dog picture {a:.1f} s, live {l:.1f} s, everything {time.time()-t:.1f} s',g.err,flush=True);g.wait_for_timeout(1500);shot(g)
S=Image.new('RGB',(len(L)*266,563),'white')
for i,x in enumerate(L):S.paste(x,(i*266,0))
S.save(D+'/shots/odd.jpg',quality=88);print(S.size,flush=True);os._exit(0)
