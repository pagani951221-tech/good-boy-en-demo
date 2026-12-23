# the scarf as cloth: python scarf.py -> build/scarf.npz
from body import *
from sdf import *
nu,nv=660,150;g=np.random.RandomState(4);U,V=np.meshgrid(np.linspace(-np.pi,np.pi,nu),np.linspace(0,1,nv),indexing='ij');f=U.ravel().astype(F);v=V.ravel().astype(F);top,bot=ZT(f),ZB(f);z=top+(bot-top)*v
D=np.stack([np.sin(f),-np.cos(f),0*f],1);O=np.stack([0*f,AX(z),z],1);t=np.full(len(f),16.,F)
wob=lambda a,b,k:sum(np.sin(a*x+b*y+p)*s for x,y,p,s in((1,.6,0,1),(1.7,-1.1,2,.6),(.6,2.1,4,.5),(2.9,.8,1,.3)))*k
# folds run from the sides of the neck down to the point, deeper near the neck
fo=(.20*np.sin(f*7.5+wob(f*2,v*3,.55))*(1-v)**.6+.12*np.sin((np.abs(f)*3.1+v*2.4)*2.6+wob(f,v*2,.7)))*ss(0,.12,v)+wob(f*3,v*5,.030)
d=.80+.10*v+fo*.85+.20*np.exp(-((v-.035)/.03)**2)*(1+.25*np.sin(f*17+wob(f*4,v,1.)))
# the ring lies on the neck, not on the ears
neck=lambda P:smin(smin(*trunk(P),3.5),ell(mir(P),(5.4,4.4,-16.5),(3.2,4.4,6.6)),2.2)
i=np.arange(nu*nv).reshape(nu,nv);a,b,c,e=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();T=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,e],1)])
for nm,less in(('scarf',0),('scarf-short',.42)):
    t=np.full(len(f),16.,F)
    for _ in range(60):t-=np.clip(ev(neck,(O+D*t[:,None]).astype(F))-d+less,-1,2)*.75
    P=(O+D*t[:,None]).astype(F);np.savez(OUT+f'/{nm}.npz',P=P,T=T,uv=np.stack([f*5.6,(top-z)],1).astype(F),edge=np.minimum(z-bot,top-z).astype(F));print(nm,P.min(0),P.max(0))
