# finished pictures -> dog/d (desktop) and dog/m (phone), avif with webp behind it, plus one small map: how near (r), where the dog is (g).   python src/blend/pack.py [name ...]
import os,sys,io,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));O=H+'/../../dog/';F=np.float32;B=H+'/build/'
for d in('d','m'):os.makedirs(O+d,exist_ok=True)
def bleed(im):
    # colour runs on under the clear parts, so that no dark edge can creep into the hair
    a=np.asarray(im.convert('RGBA'),F)/255;h,w=a.shape[:2];p=np.concatenate([a[...,:3]*a[...,3:],a[...,3:]],2);L=[p]
    while min(L[-1].shape[:2])>2:q=L[-1];q=np.pad(q,((0,q.shape[0]%2),(0,q.shape[1]%2),(0,0)),'edge');L.append((q[::2,::2]+q[1::2,::2]+q[::2,1::2]+q[1::2,1::2])/4)
    c=L[-1]
    for q in L[-2::-1]:u=np.repeat(np.repeat(c,2,0),2,1)[:q.shape[0],:q.shape[1]];c=q+u*(1-q[...,3:])
    c=c[...,:3]/np.maximum(c[...,3:],1e-4);a[...,:3]=np.where(a[...,3:]>.9,a[...,:3],a[...,:3]*a[...,3:]+c*(1-a[...,3:]));return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
def fix(n,im):
    if n=='combed':a=np.asarray(im,F).copy();y,x=np.mgrid[876:986,664:884];m=np.clip((1.1-np.hypot((x-774)/92,(y-931)/36))/.4,0,1)[...,None];a[876:986,664:884]=a[876:986,664:884]*(1-m)+a[938:1048,664:884]*m;return Image.fromarray((a+.5).astype(np.uint8))      # a gap in the coat left of the eye looked like a second, closed eye: coat from just below it lies over it
    if n!='tuft':return im
    a=np.asarray(im.convert('RGBA'),F)/255;a[...,:3]=np.clip(a[...,:3].mean(2,keepdims=True)*1.12*np.array([1.03,.995,.90],F),0,1)      # cut hair has the colour of the coat, not of the blue room it was taken in
    return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
# name: size for the phone (part of the full one), quality desktop, quality phone
P=dict(before=(.5333,54,45),combed=(.5333,54,54),wet=(.5333,54,52),suds=(.5333,54,50),blown=(.5333,52,50),trimmed=(.5333,54,52),done=(.8,54,52),short=(.8,52,50),long=(.8,54,50),whole=(.75,58,54),shut=(.6,55,50),**{'shut-b':(.6,55,50)},
 brush=(.5,66,60),comb=(.5,66,60),shower=(.5,62,58),dryer=(.5,62,58),scA=(.5,64,60),scB=(.5,64,60),tuft=(.5,60,56))
tot=dict(d=0,m=0)
for n,(k,qd,qm) in P.items():
    s=B+f'f-{n}.png';s=s if os.path.exists(s) else B+f't-{n}.png'
    if (len(sys.argv)>1 and n not in sys.argv[1:]) or not os.path.exists(s):continue
    im=bleed(fix(n,Image.open(s)));w,h=im.size;line=n
    for d,f,q in(('d',1,qd),('m',k,qm)):
        i=im if f==1 else im.resize((round(w*f),round(h*f)),Image.LANCZOS);i.save(O+f'{d}/{n}.avif',quality=q,speed=6,subsampling='4:4:4' if n in('scA','scB','tuft','comb') else '4:2:0');i.save(O+f'{d}/{n}.webp',quality=q+22,method=4,alpha_quality=80)
        for u in range(q+18,20,-4):      # the very first picture on a phone stays under 160 KB, also where avif is not known
            if n!='before' or d!='m' or os.path.getsize(O+'m/before.webp')<158*1024:break
            i.save(O+'m/before.webp',quality=u,method=6,alpha_quality=70)
        a,b=[os.path.getsize(O+f'{d}/{n}.{e}')//1024 for e in('avif','webp')];tot[d]+=a;line+=f'  {d} {i.width}x{i.height} avif {a} webp {b} KB'
    print(line,flush=True)
print('avif in all',tot)
if len(sys.argv)<2 or 'map' in sys.argv:
    # the depth of the combed dog, smooth, carried on into the clear ground and down the body; 27 x 47.5 cm, 6 px per cm
    from scipy.ndimage import gaussian_filter as gf
    s=np.asarray(Image.open(B+'f-combed-s.png').convert('RGBA').resize((162,171),Image.BOX),F)/255;al,z=s[...,3],s[...,2]
    w=np.where(al>.6,1.,0.);p=np.stack([z*w,w],2);L=[p]
    def blur(a,r):return np.stack([gf(a[...,i],r) for i in range(a.shape[2])],2)
    out=np.zeros_like(z);W=np.zeros_like(z)
    for r in(1.6,4,9,20,44):b=blur(p,r);k=np.clip(b[...,1]*(3 if r<5 else 6),0,1)*(1-W);out+=k*b[...,0]/np.maximum(b[...,1],1e-5);W+=k
    out=out/np.maximum(W,1e-4);D=np.zeros((285,162),F);D[:171]=out;D[171:]=out[-6:].mean(0)*np.linspace(1,.9,114)[:,None]+0;D=gf(D,1.6)
    G=np.zeros((285,162),F)
    for n in('before','combed'):G[:171]=np.maximum(G[:171],np.asarray(Image.open(B+f'f-{n}.png').convert('RGBA').resize((162,171),Image.BOX),F)[...,3]/255)
    if os.path.exists(B+'f-whole.png'):G[171:]=(np.asarray(Image.open(B+'f-whole.png').convert('RGBA').resize((162,285),Image.BOX),F)[...,3]/255)[171:]
    Image.fromarray((np.clip(np.stack([D,G,0*D],2),0,1)*255+.5).astype(np.uint8)).save(O+'map.png',optimize=True);print('map',os.path.getsize(O+'map.png')//1024,'KB, near',D.min(),D.max())
    # the outline of the cut head round (.1,.3), for the scissors; the eyes
    if os.path.exists(B+'f-trimmed.png'):
        a=np.asarray(Image.open(B+'f-trimmed.png').convert('RGBA').resize((810,855),Image.BOX),F)[...,3]/255;r=[]
        for t in np.linspace(-2.75,2.75,45):q=np.arange(2,14,.02);x,y=.1+q*np.sin(t),.3+q*np.cos(t);u=a[np.clip(((10.5-y)*30).astype(int),0,854),np.clip(((x+13.5)*30).astype(int),0,809)]>.5;r.append(round(float(q[u].max()),1))
        print('outline',r)
    import body
    for s in(1,-1):p=body.EYE*np.array([s,1,1],F)-np.array([0,body.ER*.8,0],F);w_=(p@body.HR.T)+body.HC;k=92/(92+w_[1]);print('eye',round(float(w_[0]*k),2),round(float((w_[2]-1.2)*k+1.2),2))
