# one sheet of the last round: the blink at 100 % on "Scissors", "Matted" at three sizes, the worst picture between "Done" and the prices at four sizes (from src/down.py, run it first) -> shots/r5-fix.jpg
import io,os,http.server,threading,functools
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=D+'/src/blend/build/'
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start();E,M=[],[]
pic=lambda g:Image.open(io.BytesIO(g.screenshot())).convert('RGB')
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
  def page(w,h,f):
    m=w<700;g=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2 if m else 1,is_mobile=m,has_touch=m,screen={'width':w,'height':h}).new_page();g.on('console',lambda x:print(x.text[:300]) if x.type in('error','warning') else None);g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_selector('#dog[data-all]',state='attached',timeout=30000)
    g.evaluate('f=>{const s=document.querySelector(".show");scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*(f+.12)/6.8)}',f);g.wait_for_timeout(2600);return g
  g=page(1440,900,4)
  for c in(0,.35,.6,.85,1):
    g.evaluate('c=>{Object.defineProperty(DOG.m,"bl",{configurable:true,get:()=>c,set(){}})}',c);g.wait_for_timeout(120);x,y=g.evaluate('[DOG.C.x+.4*DOG.C.u,DOG.C.y+.3*DOG.C.u]');E.append(pic(g).crop((int(x)-197,int(y)-120,int(x)+197,int(y)+120)))
  g.close()
  for w,h in((1440,900),(390,844),(360,640)):
    g=page(w,h,1);g.wait_for_function('DOG.m.ct%4.2>1.12&&DOG.m.ct%4.2<1.9',timeout=9000);M.append(pic(g));g.close()
F=ImageFont.truetype('arial.ttf',15);row=lambda L,h:[i.resize((round(i.width*h/i.height),h),1) for i in L]
R=[(E,['open','a third down','half closed','nearly closed','closed (all five: "Scissors", 1440x900, 100 %)']),(row(M,600),['"Matted" 1440x900','390x844','360x640']),(row([Image.open(B+f'down-{a}.png').convert('RGB') for a in('1440x900','390x844','390x664','360x640')],520),['"Done" to prices, worst of all 40 px steps: 1440x900','390x844','390x664','360x640'])]
S=Image.new('RGB',(2000,sum(l[0].height+30 for l,_ in R)),'white');d=ImageDraw.Draw(S);y=0
for l,t in R:
  x=0
  for i,n in zip(l,t):d.text((x+4,y+6),n,font=F,fill=(20,20,20));S.paste(i,(x,y+26));x+=i.width+7
  y+=l[0].height+30
S.save(D+'/shots/r5-fix.jpg',quality=92);print(S.size,flush=True);os._exit(0)
