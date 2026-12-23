# words and dog, on the live page.   python src/words.py 1440x900 390x844 ...
# 1 at every stop: how much of each line of words has the dog or a tool behind it (percent)   2 scrolling down and up at three speeds: two captions at once? the dog behind a caption that can be read?
# 3 the brush by itself: does it come near the header, the headline or the button?   4 still picture and first live picture: how different
import os,sys,io,http.server,threading,functools,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8',line_buffering=True);D=os.path.abspath(os.path.dirname(__file__)+'/..')
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
JS='''()=>{const cv=document.getElementById('dog'),pin=document.querySelector('.pin'),W=innerWidth,H=innerHeight,c=document.createElement('canvas'),K=4;c.width=Math.ceil(W/K);c.height=Math.ceil(H/K);const x=c.getContext('2d',{willReadFrequently:true});let a;
const rects=e=>{const r=document.createRange(),o=[];for(const n of e.querySelectorAll('h1,h2,p,button,.cost,.sum,.what,li,.brand,nav a')){if(getComputedStyle(n).display=='none')continue;r.selectNodeContents(n.className=='brand'?n.firstChild:n);for(const b of n.tagName=='BUTTON'?[n.getBoundingClientRect()]:r.getClientRects())if(b.width>2&&b.height>2)o.push([b.left,b.top,b.right,b.bottom,(n.textContent.trim().slice(0,14))])}return o};
const sheet=()=>{const s=getComputedStyle(pin,'::after');if(s.content=='none'||!s.transform||s.transform=='none')return H;return pin.getBoundingClientRect().top+new DOMMatrix(s.transform).m42};
window.LOOK=()=>{x.clearRect(0,0,c.width,c.height);const b=cv.getBoundingClientRect();if(getComputedStyle(cv).visibility!='hidden')x.drawImage(cv,b.left/K,b.top/K,b.width/K,b.height/K);a=x.getImageData(0,0,c.width,c.height).data};
window.COVER=(r,S)=>{let n=0,m=0;for(let j=Math.max(0,r[1]/K|0);j<Math.min(c.height,r[3]/K);j++)for(let i=Math.max(0,r[0]/K|0);i<Math.min(c.width,r[2]/K);i++){n++;if(j*K<S&&a[(j*c.width+i)*4+3]>50)m++}return n?Math.round(100*m/n):0};
window.WORDS=()=>{const S=sheet(),o={};LOOK();for(const e of document.querySelectorAll('.caps>li.on,header')){for(const r of rects(e)){if(e.tagName=='HEADER'&&r[4]=='Prices')continue;const v=COVER(r,S);if(v>1)o[r[4]]=Math.max(o[r[4]]||0,v)}}return o};
window.REST=async()=>{const o={},t0=performance.now();while(performance.now()-t0<4500){await new Promise(requestAnimationFrame);for(const[k,v]of Object.entries(WORDS()))o[k]=Math.max(o[k]||0,v);await new Promise(r=>setTimeout(r,90))}return o};
window.RUN=async(v,up)=>{const L=[...document.querySelectorAll('.caps>li')],R=document.querySelector('.show'),T=R.offsetHeight-H,far={};let two=0,n=0,l=0;const t0=performance.now();for(;;){const y=(performance.now()-t0)/1000*v;scrollTo({top:up?T-y:y,behavior:'instant'});await new Promise(requestAnimationFrame);n++;
 const vis=L.filter(e=>{const s=getComputedStyle(e);return s.visibility!='hidden'&&+s.opacity>.06});if(vis.length>1)two++;if(n%4==0){const S=sheet();LOOK();for(const r of rects(document.querySelector('header'))){if(r[4]=='Prices')continue;const q=COVER(r,S);if(q>3){const k='header '+r[4]+' near stop '+DOG.at.toFixed(1);far[k]=Math.max(far[k]||0,q)}}}
 if(n%4==0&&vis.length){const e=vis[0],o=+getComputedStyle(e).opacity;if(o>.35){const S=sheet();LOOK();for(const r of rects(e)){const q=COVER(r,S);if(q>3){const k=e.className.split(' ')[0]+' '+r[4];far[k]=Math.max(far[k]||0,q)}}}}
 if(y>T)break}return v+(up?' up':' down')+': frames '+n+', two captions at once '+two+', dog behind readable words '+JSON.stringify(far)};
window.BRUSH=async(img)=>{const i=new Image();i.src=img;await i.decode();const w=120,h=Math.round(120*i.height/i.width),d=Object.assign(document.createElement('canvas'),{width:w,height:h}).getContext('2d');d.drawImage(i,0,0,w,h);const p=d.getImageData(0,0,w,h).data,P=[];const e=(X,Y)=>X>=0&&Y>=0&&X<w&&Y<h&&p[(Y*w+X)*4+3]>90;for(let Y=0;Y<h;Y++)for(let X=0;X<w;X++)if(e(X,Y)&&!(e(X-1,Y)&&e(X+1,Y)&&e(X,Y-1)&&e(X,Y+1)))P.push([X/w,Y/h]);
 const T=DOG.T.brush.r,near={};const go=async s=>{const t0=performance.now();while(performance.now()-t0<s*1000){await new Promise(requestAnimationFrame);const H=DOG.hand;if(H.on<.03)continue;const C=DOG.C,A=H.a-.40,o=1-H.on,sc=.62*(1+.1*o),X0=H.X+(H.a>0?1:-1)*o*3,Z0=H.Z-o*4,S=sheet();
  for(const el of document.querySelectorAll('.caps>li.on,header'))for(const r of rects(el))for(const q of P){const ax=(T[0]+q[0]*T[2]),ay=(T[1]-q[1]*T[3]),bx=(ax*Math.cos(A)-ay*Math.sin(A))*sc+X0,by=(ax*Math.sin(A)+ay*Math.cos(A))*sc+Z0,sx=C.x+bx*C.u,sy=C.y-by*C.u;if(sy>S)continue;const g=Math.max(r[0]-sx,sx-r[2],r[1]-sy,sy-r[3]);if(!(r[4] in near)||g<near[r[4]])near[r[4]]=Math.round(g)}}};
 DOG.hold(null);scrollTo(0,0);DOG.m.n=0;DOG.m.wait=.05;await go(2.6);DOG.m.wait=.05;await go(2.6);document.getElementById('brush').click();await go(4);DOG.m.wait=1e9;return Object.fromEntries(Object.entries(near).filter(e=>e[1]<8))}}'''
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
  for z in sys.argv[1:]:
    w,h=map(int,z.split('x'));m=w<800;g=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},is_mobile=m,has_touch=m,device_scale_factor=2 if m else 1).new_page();g.on('pageerror',lambda x:print('PAGE ERROR',x));print('=====',z)
    # still picture first, the script held back
    held=[];g.route('**/dog.js*',lambda r:held.append(r));g.goto(f'http://127.0.0.1:{s.server_port}/',wait_until='commit');g.wait_for_selector('.still img',state='attached');g.wait_for_function('document.querySelector(".still img").complete&&document.fonts.status=="loaded"');g.wait_for_timeout(500);A=Image.open(io.BytesIO(g.screenshot())).convert('RGB')
    g.add_init_script('');held[0].continue_();g.wait_for_selector('#dog[data-ready]',state='attached',timeout=40000);br=g.evaluate('()=>{const b=+DOG.hand.on.toFixed(2);DOG.m.wait=1e9;DOG.m.bt=1e9;DOG.hold(0);return b}');g.wait_for_timeout(120);Bi=Image.open(io.BytesIO(g.screenshot())).convert('RGB')
    a,c=[np.asarray(i.resize((w,h),1).convert('L')).astype(np.float32) for i in(A,Bi)];d=np.abs(a-c);best=min(((np.abs(a[8:-8,8:-8]-np.roll(c,(j,i),(0,1))[8:-8,8:-8]).mean(),i,j) for i in range(-3,4) for j in range(-3,4)))
    print('still to live: mean difference',round(float(d.mean()),2),'of 255, best fit when moved by',best[1:],'px; the brush was',br,'visible')
    g.wait_for_selector('#dog[data-all]',state='attached',timeout=60000);g.evaluate(JS);R=[]
    only=os.environ.get('ONLY')
    for f in range(0 if only else 7):
      g.evaluate('f=>{DOG.hold(null);const r=document.querySelector(".show");scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*Math.min(1,(f+.12*(f>0))/6.8),behavior:"instant"})}',f);g.wait_for_timeout(1700);R.append((f,g.evaluate('REST()')));
      if R[-1][1]:g.screenshot(path=f'{D}/src/blend/build/w{w}-{f}.jpg',type='jpeg',quality=85)
    if not only:print('behind words at rest, percent',[r for r in R if r[1]] or 'nothing at any stop','| check: at the last stop the dog covers',g.evaluate('new Promise(r=>requestAnimationFrame(()=>{LOOK();r(COVER([0,0,innerWidth,innerHeight],innerHeight))}))'),'% of the screen')
    for v in() if only else(700,) if os.environ.get('FAST') else(500,1200,3000):
      for up in((0,) if os.environ.get('FAST') else(0,1)):print(' ',g.evaluate('([v,u])=>RUN(v,u)',[v,up]));g.wait_for_timeout(900)
    print('brush by itself closer than 8 px to:',g.evaluate('BRUSH("dog/d/brush.webp")') or 'nothing');g.close()
os._exit(0)
