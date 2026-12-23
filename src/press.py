# presses the real things, on a computer and on a phone: mouse, finger, wheel, swipe, button, keys, links, prices. Also weight and speed.   python src/press.py [w h]
import os,sys,http.server,threading,functools
sys.stdout.reconfigure(encoding="utf8",line_buffering=True)
from playwright.sync_api import sync_playwright
D=os.path.abspath(os.path.dirname(__file__)+'/..');ONE=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else None
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start()
go='f=>{const r=document.querySelector(".show");scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*Math.min(1,(f+.12*(f>0))/6.8),behavior:"instant"})}'
done='(()=>{let a=0;for(const v of DOG.mk)a+=v;return +(a/DOG.mk.length).toFixed(3)})()'
kb='()=>Math.round(performance.getEntriesByType("resource").concat(performance.getEntriesByType("navigation")).filter(e=>e.name.includes("127.0.0.1")).reduce((a,e)=>a+e.encodedBodySize,0)/1024)'
speed='''async()=>{const r=document.querySelector(".show"),h=r.offsetHeight-innerHeight,a=[];scrollTo({top:0,behavior:"instant"});await new Promise(r=>setTimeout(r,900));let l=performance.now();const t0=l,T=14000;
 await new Promise(ok=>{const f=n=>{a.push(n-l);l=n;const u=(n-t0)/T;scrollTo({top:h*Math.min(1,u),behavior:"instant"});u<1?requestAnimationFrame(f):ok()};requestAnimationFrame(f)});a.shift();a.sort((x,y)=>x-y);return{frames:a.length,middle:+a[a.length>>1].toFixed(1),p95:+a[a.length*.95|0].toFixed(1),p99:+a[a.length*.99|0].toFixed(1),longest:+a.at(-1).toFixed(0),over50:a.filter(v=>v>50).length}}'''
# how long one picture takes when nothing waits for the screen
cost='''async()=>{const g=document.getElementById("dog").getContext("webgl2"),p=new Uint8Array(4),o={};for(const f of[0,1,2,2.8,3.8,5]){DOG.hold(f);await new Promise(r=>setTimeout(r,250));const a=[];for(let i=0;i<14;i++){g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,p);const t=performance.now();DOG.draw(.016);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,p);a.push(performance.now()-t)}a.sort((x,y)=>x-y);o[f]=+a[7].toFixed(1)}DOG.hold(null);return o}'''
with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
  for w,h in [ONE] if ONE else [(1440,900),(390,844)]:
    m=w<700;g=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},is_mobile=m,has_touch=m,device_scale_factor=2 if m else 1).new_page();E=[];g.on('pageerror',lambda x:E.append(str(x)[:300]));g.on('console',lambda x:E.append(x.text[:200]) if x.type in('error','warning') else None)
    J=lambda e,*a:g.evaluate(e,*a);shot=lambda n:g.screenshot(path=f'{D}/src/blend/build/h{w}-{n}.jpg',type='jpeg',quality=90);print('=====',w,h)
    g.goto(f'http://127.0.0.1:{s.server_port}/');g.wait_for_selector('#dog[data-ready]',state='attached');print('live after',J('Math.round(performance.now())'),'ms, loaded so far',J(kb),'KB; first picture',J('()=>performance.getEntriesByName("first-contentful-paint")[0]?.startTime|0'),'ms')
    g.wait_for_timeout(1900);shot('own');g.wait_for_timeout(1500);print('own stroke: brushed',J(done));g.wait_for_selector('#dog[data-all]',state='attached');print('everything loaded',J(kb),'KB')
    if not m:
      y=J('scrollY');g.mouse.move(980,300);t=J('performance.now()')
      for i in range(40):g.mouse.move(980+i*7,300+i*6);g.wait_for_timeout(8)
      lag=J('Math.hypot(DOG.hand.X-DOG.hand.x,DOG.hand.Z-DOG.hand.z)');shot('mouse');a=J(done);print('mouse stroke: brushed',a,'brush is behind the pointer by',round(lag,2),'cm');g.mouse.move(60,500);g.wait_for_timeout(5000);print('5 s later',J(done));g.mouse.move(1000,400);g.mouse.wheel(0,500);g.wait_for_timeout(500);print('wheel over the dog scrolls',y,J('scrollY'))
    else:
      c=g.context.new_cdp_session(g);T=lambda t,x,y:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
      Y=int(h*.45);T('touchStart',90,Y)
      for i in range(28):T('touchMove',90+i*8,Y+(i%6)*2);g.wait_for_timeout(12)
      print('finger stroke: brushed',J(done),'page stayed at',J('scrollY'));shot('finger');T('touchEnd',0,0);g.wait_for_timeout(700);T('touchStart',200,Y+100)
      for i in range(20):T('touchMove',200,Y+100-i*12);g.wait_for_timeout(12)
      T('touchEnd',0,0);g.wait_for_timeout(500);print('swipe up over the dog scrolls',J('scrollY'))
    J(go,0);g.wait_for_timeout(1500);g.focus('#brush');g.keyboard.press('Enter');g.wait_for_timeout(1500);shot('half');g.wait_for_timeout(2300);print('button by key, 3.8 s later: brushed',J(done));g.wait_for_timeout(900);shot('button')
    if m:g.tap('#brush');g.wait_for_timeout(300);print('button by finger moves the brush',J('!!DOG.hand.auto'))
    (g.tap if m else g.click)('nav .go');g.wait_for_timeout(3000);print('prices link: stop',J('+DOG.at.toFixed(2)'),'form on',J("document.querySelector('.c6').classList.contains('on')"))
    out=[]
    for i in range(4):
      for k in range(3):
        for sel in(f'#ask fieldset:first-child label:nth-of-type({i+1})',f'#sizes label:nth-of-type({k+1})'):(g.tap if m else g.click)(sel)
        out.append(g.inner_text('.sum').replace('\n',' '))
      g.wait_for_timeout(1100);shot(f'coat{i}')
    print(out,'cat picture',J("!document.getElementById('cat').hidden"));g.focus('#ask [name=coat]:checked');g.keyboard.press('ArrowLeft');print('arrow key',g.inner_text('.sum').replace('\n',' '))
    print('scrolling through in 14 s',J(speed));print('one picture costs, ms per stop',J(cost));print('errors',E,flush=True);g.close()
os._exit(0)
