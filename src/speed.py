# weight at the moment the page is live, and every slow frame with its place: right after the start, and with everything loaded.   python src/speed.py [w h] [times slower network, KB per s]
import os,sys,http.server,threading,functools
sys.stdout.reconfigure(encoding="utf8",line_buffering=True)
from playwright.sync_api import sync_playwright
D=os.path.abspath(os.path.dirname(__file__)+'/..');w,h=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (1440,900);net=int(sys.argv[3]) if len(sys.argv)>3 else 0
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
run='''async T=>{const r=document.querySelector(".show"),h=r.offsetHeight-innerHeight,a=[],slow=[];let l=performance.now();const t0=l;
 await new Promise(ok=>{const f=n=>{const d=n-l;a.push(d);if(d>28)slow.push([Math.round(d),+DOG.at.toFixed(2),Object.keys(DOG.T).length]);l=n;const u=(n-t0)/T;scrollTo({top:h*Math.min(1,u),behavior:"instant"});u<1?requestAnimationFrame(f):ok()};requestAnimationFrame(f)});a.shift();a.sort((x,y)=>x-y);return{frames:a.length,middle:+a[a.length>>1].toFixed(1),p99:+a[a.length*.99|0].toFixed(1),longest:Math.round(a.at(-1)),over50:a.filter(v=>v>50).length,slow:slow.slice(0,12),tasks:window.__L.splice(0)}}'''
# what else works on the card while we measure: blender runs of other projects make single frames slow
import subprocess
def gpu():return subprocess.run('tasklist',capture_output=True,text=True,errors='ignore').stdout.lower().count('blender.exe')
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);m=w<700
  g=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},is_mobile=m,has_touch=m,device_scale_factor=2 if m else 1).new_page();g.add_init_script('window.__L=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__L.push(["task",Math.round(e.duration),window.DOG&&DOG.at&&+DOG.at.toFixed(2)]))).observe({type:"longtask",buffered:true});addEventListener("ready3d",()=>{window.__t=performance.now()},true)')
  if net:c=g.context.new_cdp_session(g);c.send('Network.enable');c.send('Network.emulateNetworkConditions',{'offline':False,'latency':60,'downloadThroughput':net*1024,'uploadThroughput':net*1024})
  g.goto(f'http://127.0.0.1:{s.server_port}/',wait_until='commit');g.wait_for_selector('#dog[data-ready]',state='attached',timeout=60000)
  print(w,h,'first picture ms',g.evaluate('Math.round(performance.getEntriesByName("first-contentful-paint")[0]?.startTime)'),'dog picture there ms',g.evaluate('Math.round(performance.getEntriesByType("resource").find(e=>/m.before/.test(e.name)).responseEnd)'),'live ms',g.evaluate('Math.round(window.__t)'),'KB before live',g.evaluate('Math.round(performance.getEntriesByType("resource").concat(performance.getEntriesByType("navigation")).filter(e=>e.name.includes("127.0.0.1")&&e.responseEnd<=window.__t).reduce((a,e)=>a+e.encodedBodySize,0)/1024)'))
  print('scrolled at once',g.evaluate(run,9000));g.wait_for_selector('#dog[data-all]',state='attached',timeout=90000);g.evaluate('scrollTo({top:0,behavior:"instant"})');g.wait_for_timeout(1500);print('blender programs running',gpu());print('all loaded, KB',g.evaluate('Math.round(performance.getEntriesByType("resource").concat(performance.getEntriesByType("navigation")).filter(e=>e.name.includes("127.0.0.1")).reduce((a,e)=>a+e.encodedBodySize,0)/1024)'),'dog alone',g.evaluate('Math.round(performance.getEntriesByType("resource").filter(e=>/.dog.(m|d|map)/.test(e.name)).reduce((a,e)=>a+e.encodedBodySize,0)/1024)'),g.evaluate(run,14000))
  # a very slow device: does it give up softly?
  c=g.context.new_cdp_session(g);g.evaluate('scrollTo({top:0,behavior:"instant"})');c.send('Emulation.setCPUThrottlingRate',{'rate':6});g.wait_for_timeout(6000);w1=g.evaluate('document.getElementById("dog").width');c.send('Emulation.setCPUThrottlingRate',{'rate':40});g.wait_for_timeout(14000);print('processor 6 times slower: picture',w1,'px wide; 40 times slower:',g.evaluate('document.getElementById("dog").width'),'px, stills',g.evaluate('document.documentElement.classList.contains("no3d")'))
os._exit(0)
