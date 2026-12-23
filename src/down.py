# from "Done" to the prices and back in steps of 40 px: is the straight edge of the bust ever seen?   python down.py w h dpr [coat]   (NOWHOLE=1: as if the full body had not loaded)
import io,os,sys,http.server,threading,functools
import numpy as np
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
w,h,r=map(int,sys.argv[1:4]);m=w<700;wait=int(os.environ.get('WAIT','90'));o=[]
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);g=b.new_context(viewport={'width':w,'height':h},device_scale_factor=r,is_mobile=m,has_touch=m,screen={'width':w,'height':h}).new_page();g.on('console',lambda x:print(x.text[:600]) if x.type in('error','warning') else None);os.environ.get('NOWHOLE') and g.route('**/whole.*',lambda r:r.abort());g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_selector('#dog[data-all]',state='attached',timeout=30000);print('whole there:',g.evaluate('!!DOG.T.whole'))
  y=lambda f:g.evaluate('f=>{const s=document.querySelector(".show");return s.offsetTop+(s.offsetHeight-innerHeight)*f/6.8}',f)
  a,z=round(y(4.9)),round(y(6.6));g.evaluate('y=>scrollTo(0,y)',a);g.wait_for_timeout(1500)
  if len(sys.argv)>4:g.evaluate('c=>document.dispatchEvent(new CustomEvent("coat",{detail:{c,k:0}}))',int(sys.argv[4]));g.wait_for_timeout(1200)
  Y=list(range(a,z,40));Y=Y+Y[::-1]
  for i,v in enumerate(Y):
    g.evaluate('y=>scrollTo(0,y)',v);g.wait_for_timeout(wait);im=Image.open(io.BytesIO(g.screenshot())).convert('RGB')
    q=g.evaluate('''()=>{const p=document.querySelector(".pin"),t=getComputedStyle(p,"::after"),M=t.transform=="none"?null:new DOMMatrix(t.transform),k=M?M.m42:1e9,C=DOG.C,T=DOG.T.whole;let c=1e9;document.querySelectorAll(".caps>li.on").forEach(e=>c=Math.min(c,e.getBoundingClientRect().top));return {f:DOG.at,edge:C.y+18*C.u,panel:Math.min(k,innerHeight),cap:c,u:C.u}}''');o.append((v,i>=len(Y)//2,q,im))
# how far the straight edge stands clear of the panel; how strong a horizontal step in the picture is there
out=[]
for v,up,q,im in o:
  a=np.asarray(im,np.float32).mean(2);e=q['edge']*r;clear=min(q['panel'],h)-q['edge'];st=0
  if clear>6 and e<h*r-8:
    e=int(e);x0,x1=int(w*r*.1),int(w*r*.95);d=np.abs(a[e+4:e+7,x0:x1].mean(0)-a[e-6:e-3,x0:x1].mean(0));st=float((d>14).mean())
  out.append((clear,st,v,up,q,im))
print(w,h,'steps',len(out),'edge clear of the panel in',sum(c>6 for c,*_ in out),'| largest step across the edge',round(max(s for _,s,*_ in out),3))
for c,st,v,up,q,_ in out:
  if c>6:print('up  ' if up else 'down',v,'f %.2f'%q['f'],'edge %d panel %d'%(q['edge'],q['panel']),'step %.3f'%st)
k=max(range(len(out)),key=lambda i:(out[i][1],out[i][0]));out[k][5].save(D+f'/src/blend/build/down-{w}x{h}.png')
S=[im for *_,im in out];n=len(S)//2;S=S[2:n:max(1,n//9)][:9];t=360;S=[i.resize((round(i.width*t/i.height),t),1) for i in S];R=Image.new('RGB',(sum(i.width+4 for i in S),t),(255,255,255));x=0
for i in S:R.paste(i,(x,0));x+=i.width+4
R.save(D+f'/src/blend/build/downs-{w}x{h}.jpg',quality=90);os._exit(0)
