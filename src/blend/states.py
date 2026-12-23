# python states.py [page]     mixes "half brushed" from build/{before,combed}-m.png strand by strand, sets it into the page's first screen, and puts all states on one sheet
import os,sys,io,threading,functools,http.server,base64,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));D=os.path.abspath(H+'/../..');B=lambda n:Image.open(f'{H}/build/{n}.png').convert('RGB');N=lambda n:np.asarray(B(n)).astype(np.float32)/255
def turn(a,b,s,mask,soft=.07):
    # b shows where the ROOT of its strand is reached by the mask; every strand has its own threshold, so the border follows the hair
    w=np.clip((mask(s[...,0],1-s[...,1])*1.16-.08-s[...,2])/soft+.5,0,1)[...,None];return a*(1-w)+b*w
half=turn(N('before-m'),N('combed-m'),N('combed-m-s'),lambda u,v:np.clip(.5+(u-.47-.10*(v-.45))/.18,0,1));half=Image.fromarray((half*255).round().astype(np.uint8));half.save(H+'/build/half-m.png')
def page(im,w,h):
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start();o=io.BytesIO();im.save(o,'WEBP',quality=92);u='data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);g=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,device_scale_factor=2).new_page();g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_timeout(2500)
        g.evaluate("u=>new Promise(r=>{const c=document.querySelector('#dog'),i=new Image();i.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 0';i.onload=()=>{c.style.visibility='hidden';setTimeout(r,300)};c.after(i);i.src=u})",u);r=Image.open(io.BytesIO(g.screenshot())).convert('RGB');b.close();return r
I=[B('before-m'),page(half,390,844) if 'page' in sys.argv else half]+[B(n+'-m') for n in('wet','blown','combed','trimmed')]
if 'page' in sys.argv:page(half,360,640).save(H+'/build/half-360.png')
w,h=328,710;o=Image.new('RGB',(6*w+5*6,h),'#fff')
for i,p in enumerate(I):o.paste(p.resize((w,h),Image.LANCZOS),(i*(w+6),0))
o.save(D+'/shots/r5-states.jpg',quality=92);print(o.size,'brightest',[round(float(np.percentile(np.asarray(p).max(2),99.5))) for p in I])
