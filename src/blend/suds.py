# heaps of suds on the wet dog: fine foam inside, clear bubbles at the edges and on top, a few on their own.   python suds.py  ->  build/suds.npz
from body import *
from scipy.spatial import cKDTree
g=np.random.RandomState(8)
def onto(O,D,off=.22):
    t=np.zeros(len(O),F)
    for _ in range(70):t+=np.clip(ev(skin,(O+D*t[:,None]).astype(F))-off,-.5,3)*.8
    return O+D*t[:,None],np.abs(t)<60
C,Rl,Ed=[],[],[]
def heap(n,c,sg,r0,r1,top,up=0.):
    a=g.randn(n,2)*A(*sg);d=np.sqrt(((a/A(*sg))**2).sum(1));a=a+A(*c);r=(r1+(r0-r1)*ss(2.2,.2,d))*(.75+.5*g.rand(n))
    O=np.stack([a[:,0],a[:,1],0*r+30],1) if top else np.stack([a[:,0],0*r-40,a[:,1]],1);P,ok=onto(O.astype(F),A(0,0,-1) if top else A(0,1,0));C.append(P[ok]);Rl.append(r[ok]);Ed.append(ss(.9,1.9,d)[ok])
    if up:q=ok&(d<1.5);C.append(P[q]+A(0,-.1,1)*(r[q]*up*(1.1-.32*d[q]))[:,None]);Rl.append(r[q]*.85);Ed.append(ss(.6,1.3,d)[q])
heap(80,(-.5,-1.2),(2.6,1.7),.80,.28,1,1.15);heap(60,(-.6,-1.2),(2.2,1.3),.70,.32,1,2.0);heap(26,(-4.9,1.2),(.6,1.6),.52,.2,0);heap(16,(5.0,-.4),(.45,1.4),.42,.18,0);heap(9,(-3.7,-2.7),(.5,.5),.30,.15,0)
heap(85,(2.2,-11.2),(2.7,1.),.68,.2,0);heap(34,(3.0,-13.6),(.8,1.7),.48,.18,0);heap(42,(-3.8,-9.6),(1.7,.9),.58,.2,0);heap(18,(-4.4,-12.4),(.5,1.6),.40,.15,0);heap(44,(-.8,-16.6),(2.4,.9),.5,.2,0)
C,Rl,Ed=np.concatenate(C).astype(F),np.concatenate(Rl).astype(F),np.concatenate(Ed).astype(F);h=HI(C);X=np.abs(h[:,0]);free=(np.hypot(X-2.16,h[:,2])>1.25+Rl*.8)&(np.hypot(h[:,0],h[:,2]+1.6)>1.9+Rl*.8);free|=h[:,1]>-1.;C,Rl,Ed=C[free],Rl[free],Ed[free]
near=(cKDTree(C).query(C,4)[0][:,3]<Rl*2.4);C,Rl,Ed=C[near],Rl[near],Ed[near]
def skinof(n,rad,out,w):
    i=g.choice(len(C),n,p=w/w.sum());d=unit(g.randn(n,3)).astype(F);P=C[i]+d*Rl[i][:,None];u=np.min(np.stack([norm(P-c)-r for c,r in zip(C,Rl)]),0);ok=(u>-.04)&(d[:,1]<.45)&(ev(skin,P)>.02);r=rad(g.rand(n)).astype(F);return (P+d*(r*out)[:,None])[ok],r[ok]
# fine foam thins out towards the edge of a heap, there the clear bubbles take over
f=skinof(330000,lambda u:.028+.070*u**2.5,-.2,Rl**2*(1-.88*Ed));m=skinof(26000,lambda u:.05+.09*u**1.5,.2,Rl**2*(.6+Ed));b,br=skinof(9000,lambda u:.15+.50*u**2.0,.30,Rl*(.08+Ed));
a=np.stack([g.uniform(-6,6,40),0*np.zeros(40)-40,g.uniform(-17,-7.5,40)],1).astype(F);q,_=onto(a,A(0,1,0),.36);b=np.concatenate([b,q[:18]]);br=np.concatenate([br,(.16+.22*g.rand(18)).astype(F)])
o=np.argsort(-br);b,br=b[o],br[o];K=[]
for i in range(len(b)):
    if not K or (norm(b[K]-b[i])>.70*(br[K]+br[i])).all():K.append(i)
np.savez(OUT+'/suds.npz',core=C,coreR=Rl*(.90-.42*Ed),froth=f[0],frothR=f[1],bub=m[0],bubR=m[1],film=b[K],filmR=br[K]);print('lumps',len(C),'froth',len(f[0]),'small',len(m[0]),'clear',len(K))
