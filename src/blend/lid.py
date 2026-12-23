# short hair on the closed eyes. It lies on the lid, down and outwards, and ends at the closing line; round the eye it turns and joins the coat; a few light lashes.   python lid.py  ->  build/lid.npz (used by shot.py, frame X)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from body import *
W_=.75;M_=12;T=np.linspace(0,1,M_);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));NU,NV=260,220;U0,V0=1.42,1.22
K=lambda u:np.clip(1-(u/W_)**2,0,1);line=lambda u:-.52*.62*K(u)**.60;al=lambda u,v:np.maximum(np.maximum(v-.47*K(u)**.55,-.52*K(u)**.60-v),np.abs(u)-W_)*ER     # where the lids meet; how far from the opening
def way(u,v):w=v-.16*u;return np.stack([np.sin(u)*np.cos(w),-np.cos(u)*np.cos(w),np.sin(w)],-1)
c_,s_=math.cos(EZ),math.sin(EZ);toh=lambda Q:np.stack([Q[...,0]*c_-Q[...,1]*s_,Q[...,0]*s_+Q[...,1]*c_,Q[...,2]],-1)+EYE                                          # frame of the eye -> of the head
# the skin with the eye shut: from outside down to it, for every direction
gu,gv=np.meshgrid(np.linspace(-U0,U0,NU),np.linspace(-V0,V0,NV));D_=way(gu,gv);rr=np.full(gu.shape,2.4)
for _ in range(60):rr-=.7*head(toh(D_*rr[...,None]).reshape(-1,3).astype(F),1).reshape(rr.shape)
def rad(u,v):
    x=(np.clip(u,-U0,U0)+U0)/(2*U0)*(NU-1.001);y=(np.clip(v,-V0,V0)+V0)/(2*V0)*(NV-1.001);i,j=x.astype(int),y.astype(int);a,b=x-i,y-j;return (rr[j,i]*(1-a)+rr[j,i+1]*a)*(1-b)+(rr[j+1,i]*(1-a)+rr[j+1,i+1]*a)*b
def tuft(u,v,gap,g):q=np.round(np.stack([u,v],1)/gap+g.rand(2));_,i=np.unique(q,axis=0,return_inverse=True);i=i.ravel();n=np.bincount(i);return i,(lambda x:(np.bincount(i,x)/n)[i])
def eye(sd):
    g=np.random.RandomState(sd);n=60000;u=g.uniform(-1.3,1.3,n);v=g.uniform(-1.1,1.1,n);A=al(u,v);ok=(A<.20-.08*g.rand(n))&(np.abs(v-line(u)-.0)>np.where(np.abs(u)<W_,.034,0));u,v,A=u[ok],v[ok],A[ok];lo=np.where(v<line(u))[0];more=np.repeat(lo,3);u,v,A=np.r_[u,u[more]+.02*g.randn(len(more))],np.r_[v,v[more]-.02*g.rand(len(more))],np.r_[A,A[more]];n=len(u)
    up=(v>line(u));j2,m2=tuft(u,v,.19,g);j3,m3=tuft(u,v,.085,g);r2=g.randn(j2.max()+1,3)[j2]
    # on the lid down and outwards, round the eye away from it like the coat
    w=ss(.0,.24,A);q=np.hypot(u/1.05,v)+1e-6;du=(1-w)*(.42+.55*u/W_)+w*u/1.05/q;dv=(1-w)*np.where(up,-.80,-1.)+w*v/q;du+=.20*r2[:,0]+.10*g.randn(n);dv+=.10*r2[:,1]+.06*g.randn(n);k=np.hypot(du,dv);du/=k;dv/=k
    d=np.clip(v-line(u),0,1);L=np.where(up,.20+.32*np.clip(d/.6,0,1),.34)*(1-w)+w*.50;L=L*(1+.16*r2[:,2])*g.uniform(.72,1.15,n);t=T[None]*L[:,None]
    uu,vv=u[:,None]+du[:,None]*t,v[:,None]+dv[:,None]*t;a=g.randn(n)[:,None];uu=uu+.016*a*np.sin(T*5+a*3)*T;c1=(T**1.4)[None]*.30;c2=(T**1.4)[None]*.42                                            # hairs of a tuft end near each other
    mu,mv,mL,qu,qv,qL=m2(u)[:,None],m2(v)[:,None],m2(L)[:,None],m3(u)[:,None],m3(v)[:,None],m3(L)[:,None];uu=uu*(1-c1-c2)+(mu+du[:,None]*mL*T)*c1+(qu+du[:,None]*qL*T)*c2;vv=vv*(1-c1-c2)+(mv+dv[:,None]*mL*T)*c1+(qv+dv[:,None]*qL*T)*c2
    h=(.035+.05*g.rand(n)+.12*w)[:,None]*np.sin(np.minimum(T*2.4,2.2))-.03*(T==0)
    # the upper lid ends at the line, ragged
    over=np.where(g.rand(n)<.08,.080,.020)*g.rand(n)-.027;o=np.where(up[:,None]&(np.abs(uu)<W_),line(uu)-over[:,None]-vv,-1);hit=(o>0).any(1);j=np.where(hit,(o>0).argmax(1),M_-1).clip(1);f=np.where(hit,(j-.5)/(M_-1),1.);x=f[:,None]*T*(M_-1);k0=np.minimum(x.astype(int),M_-2);fr=x-k0;r=np.arange(n)[:,None]
    pick=lambda Z:Z[r,k0]*(1-fr)+Z[r,k0+1]*fr;uu,vv,h=pick(uu),pick(vv),pick(np.broadcast_to(h,uu.shape));rq=np.minimum(rad(uu,vv),rad(uu[:,:1],vv[:,:1])+1.1*np.hypot(uu-uu[:,:1],vv-vv[:,:1]));P=way(uu,vv)*(rq+h)[...,None];P=P[f>.10]                   # straight on where cheek and muzzle rise, they end under the coat there
    m=12;b=np.linspace(-.50,.62,m)+.035*g.randn(m);p=way(b,line(b)+.012)*(rad(b,line(b))+.01)[:,None];dr=unit(np.stack([.20+.80*b,-.50+.12*g.randn(m),-.85+.14*g.randn(m)],1));l=g.uniform(.42,.72,m);Q=p[:,None]+dr[:,None]*(l[:,None]*T)[...,None]+np.array([0,0,1.])*(l[:,None]*T**2)[...,None]*.34
    return np.concatenate([P,Q]),np.r_[np.zeros(len(P)),np.ones(m)],g.rand(len(P)+m)
o=[[],[],[]]
for sg in(1,-1):
    P,k,r=eye(7 if sg>0 else 8);Q=toh(P);Q[...,0]*=sg;o[0].append((Q@HR.T+HC).astype(F));o[1].append(k);o[2].append(r)
P,k,r=map(np.concatenate,o);n=len(P);z=np.zeros(n,F)
# the skin under it, and how near a point is to the closing line. Outside the opening it dives under the skin of the head
A=al(gu,gv);nr=.4*np.sin(gu*31)+.6*np.sin(gu*17+2);ln=np.abs(gv-line(gu)-.007*nr)/(.050*(1+.35*np.sin(gu*23+1)))*np.where(np.abs(gu)>W_-.01,9,1);rr=np.where(gv<line(gu),np.minimum(rr,rad(gu,line(gu))+.8*(line(gu)-gv)-.02),rr);G=toh(D_*(rr+.012-.05*ss(.10,.24,A))[...,None]).reshape(-1,3)
q=(np.arange(NV-1)[:,None]*NU+np.arange(NU-1)[None]).ravel();TT=np.concatenate([np.stack([q,q+1,q+NU+1],1),np.stack([q,q+NU+1,q+NU],1)]);e_=rr.ravel()[TT];TT=TT[(A.ravel()[TT]<.13).all(1)&(e_.max(1)<1.75)&(e_.max(1)-e_.min(1)<.12)]                   # only the lid, not across to the cheek
np.savez(OUT+'/lid.npz',P=P,sv=r.astype(F),rf=(np.where(k>0,1.25,.70)*(.8+.4*r)).astype(F),len=z+.4,dirt=np.where(k>0,1.,.03).astype(F),mat=np.where(k>0,1.,0).astype(F),warm=np.where(k>0,.3,.08).astype(F),rnd=r.astype(F),gP=G.astype(F),gT=TT.astype(np.int32),ln=ln.ravel().astype(F));print('hairs on the lids',n)

# for the page: the closing line as it stands in the picture, in the axes of the eye (the numbers in dog.js, function lid)
cam_=lambda Q:(lambda W:np.stack([W[...,0]*92/(92+W[...,1]),1.2+(W[...,2]-1.2)*92/(92+W[...,1])],-1))(Q@HR.T+HC)
for sg,cx,cz,k in((-1,-1.82,-.63,.36),(1,2.62,.08,-.05)):
    for nm,fn in(('closed',line),('open',lambda u:.47*K(u)**.55),('below',lambda u:-.52*K(u)**.60)):
        u=np.linspace(-W_,W_,9);Q=toh(way(u,fn(u))*(rad(u,fn(u)) if nm=='closed' else 1.155)[...,None] if nm=='closed' else way(u,fn(u))*1.155);Q[...,0]*=sg;q=cam_(Q)-np.array([cx,cz]);x,y=q[:,0]*math.cos(k)+q[:,1]*math.sin(k),q[:,1]*math.cos(k)-q[:,0]*math.sin(k);print(sg,nm,' '.join(f'({a:.2f},{b:.2f})' for a,b in zip(x,y)))
