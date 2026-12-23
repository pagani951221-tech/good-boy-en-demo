# every hair of the dog in one of its states: same roots, other habits.   python coat.py <hairs per cm2 on the head> <state> ...   ->  build/hair-<state>.npz
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from body import *
from scipy.spatial import cKDTree
DEN=float(sys.argv[1]);FULL=bool(os.environ.get('FULL'));M_=12;TAU=2*np.pi;d=np.load(OUT+'/body.npz');rs=np.random.RandomState(5)
# ---------- roots
def roots(P,T,den):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];ar=norm(np.cross(b-a,c-a))/2;w=ar*den((a+b+c)/3);n=int(w.sum());i=rs.choice(len(T),n,p=w/w.sum());u,v=rs.rand(2,n);f=u+v>1;u[f],v[f]=1-u[f],1-v[f];u,v=u[:,None],v[:,None];return (a[i]*(1-u-v)+b[i]*u+c[i]*v).astype(F)
eyes=lambda h:((np.abs(h[:,0])-2.16)**2+h[:,2]**2<3.6)&(h[:,1]<-1.5)                       # short dense hair round the eyes
R=np.concatenate([roots(d['hP'],d['hT'],lambda C:DEN*(C[:,2]>-6.2)*(1+1.6*eyes(HI(C)))),roots(d['bP'],d['bT'],lambda C:DEN*.85*((C[:,2]<=-6.2)&(C[:,2]>(-36 if FULL else -21.5))))]);N=grad(skin,R)
see=(N@unit(A(0,-90,4)))>-.42;R,N=R[see],N[see];p=HI(R);n=N@HR;m=np.abs(p);x,y,z=p.T;s=np.clip(x/1.45,-1,1);G=np.tile(A(0,0,-1)@HR,(len(R),1)).astype(F)
dh,de,db=head(p),ear(p),ev(lambda P:smin(*trunk(P),3.5),R)
hw=ss(-.9,.9,db-np.minimum(dh,de))*ss(-12,-10,R[:,2]);ew=hw*ss(.35,-.15,de-dh);mw=hw*ss(-3.9,-5.3,y)*(1-ew);lw=ss(-2.75,-3.25,z)*ss(-2.5,-4.5,y)*(1-ew)*hw
ex=np.sqrt(((m[:,0]-EYE[0])/1.15)**2+((z-EYE[2])/.9)**2+((y-EYE[1]+1)/1.6)**2)
# ---------- which way, how long, how steep (in the frame of the head; the body uses the same words)
mixd=lambda a,b,w:a+(b-a)*w[:,None]
c=unit(p-A(0,-6.2,-.8));c[:,2]-=.30*ss(1.5,3.5,m[:,0])+.9*ss(3.2,4.8,m[:,0])
c=mixd(c,np.stack([1.15*s,.55-.25*np.abs(s),.30-1.25*np.abs(s)],1),mw*(1-lw));c=mixd(c,np.stack([.95*s,-.18+0*s,-1+0*s],1),lw)
c=mixd(c,np.stack([.16*np.sign(x),-.10+0*x,-1+0*x],1),ew);bodyc=np.stack([R[:,0]*.05,-.05+0*x,-1+0*x],1)@HR;c=mixd(bodyc,c,hw).astype(F)
aw=np.stack([(m[:,0]-EYE[0])*np.sign(x),0*x,z-EYE[2]+.12],1);c=unit(c)+unit(aw)*(2.6*ss(1.95,1.05,ex)*hw)[:,None]                 # round the eyes the hair grows away from them
bw=np.exp(-((m[:,0]-EYE[0]-.45)/1.0)**4)*ss(.42,.75,z)*ss(2.5,1.7,z)*ss(-2.2,-3.0,y)*hw
c=mixd(unit(c),np.stack([.42*np.sign(x),-.50+0*x,.80+0*x],1),bw)                       # brows stand up and outwards: a friendly face
c-=n*(c*n).sum(1)[:,None];c=unit(c).astype(F)
cr=ss(.6,4.0,z)*hw*(1-ew)*(1-mw)
L=1.5+3.2*cr+.75*ss(1.8,4.2,m[:,0])*(1-cr);L=L+(.85+1.75*np.abs(s)**1.5*ss(-.6,-2.2,z)-L)*mw*(1-lw);L=L+(2.7-L)*lw;L=L+(3.5-L)*ew;bl=(2.0+1.4*ss(-7,-12,R[:,2]))*(1-.25*ss(-20,-29,R[:,2]))*(1-.30*ss(-32,-34,R[:,2]));L=bl+(L-bl)*hw
lift=.50+.16*cr;lift=lift+(.30+.10*np.abs(s)-lift)*mw;lift=lift+(.42-lift)*lw;lift=lift+(.26-lift)*ew;lift=.42+(lift-.42)*hw;lift=lift+(.15-lift)*ss(2.0,1.2,ex)*hw;lift=lift+(.40-lift)*bw
# the groomer's round: on skull and cheeks every hair ends on a soft ball, a little uneven
ball=lambda P:np.minimum(ell(P,(0,.3,1.0),(6.9,6.7,7.3)),ell(P,(0,-3.6,-1.6),(5.3,3.3,4.4)))
q=unit(n*lift[:,None]+c*(1-lift)[:,None]);Lb=np.full(len(p),5.4,F)
for t in np.arange(5.2,.5,-.3):Lb=np.where(ball(p+q*t)>0,t,Lb)
w=hw*(1-ew)*(1-mw);L=L+(np.clip(Lb,.8,5.2)*1.06-L)*w;eb=lambda P:ell(mir(P),(5.4,.35,-2.9),(1.75,3.1,6.2))
Le=np.full(len(p),5.4,F)
for t in np.arange(5.2,.5,-.3):Le=np.where(eb(p+q*t)>0,t,Le)
L=np.where(ew>.3,np.minimum(L,np.maximum(Le,.9)),L)
L*=1-.62*ss(2.0,1.0,ex);L=L+(1.2-L)*bw;L=np.where((ew<.5)&(hw>.5),np.minimum(L,5.4-2.9*ss(3.6,4.8,m[:,0])),L)
st=np.exp(-(x/1.5)**4)*ss(-3.2,-3.9,y)*ss(2.6,1.2,z)*ss(-1.6,-.6,z);L=L+(.42+.55*ss(.5,2.1,z)-L)*st;lift=lift+(.24-lift)*st;rf=1-.34*st-.20*ss(2.0,1.2,ex)*hw;inner=np.exp(-(((m[:,0]-1.30)/.36)**2+((z+.05)/.60)**2))*(y<-2.8)         # the stop: short, so the look stays free
# where the scissors work: skull and cheeks, not ears, muzzle and body
cutw=w>.5
# no hair on the nose, on the rims of the eyes and on the lips
nz=norm((p-NOSE-A(0,.25,0))/A(1.02,1.0,.80));eo=np.where(x>0,1,-1);e=eyeframe(np.stack([m[:,0],y,z],1));al=np.where((e[:,1]<0)&(norm(e)<ER+.7),almond(e),9)
lip=np.abs(z-zl(x))<.09;ok=(nz>1)&(al>.13)&~(lip&(np.abs(x)<1.2)&(y<-4.6))
near=(ss(2.0,1.0,ex)>.12)|(st>.12)|(bw>.12);R,N,p,n,c,L,lift,G,hw,ew,mw,lw,cr,x,z,y,s,m,cutw,rf,inner,near,st_=[q[ok] for q in(R,N,p,n,c,L,lift,G,hw,ew,mw,lw,cr,x,z,y,s,m,cutw,rf,inner,near,st*(.55+.45*np.exp(-(x/.55)**2)))];k=len(R)
# ---------- tufts in three sizes; a hair belongs to a small one, that to a middle one, that to a big one
def tufts(P,gap,key):
    g=np.random.RandomState(key);i=g.permutation(len(P));q=np.round((P[i]+g.rand(3)*gap)/gap).astype(int);_,f=np.unique(q,axis=0,return_index=True);return P[i[f]],i[f]
C3,i3=tufts(R,.26,1);C2,i2=tufts(R,.72,2);C1,i1=tufts(R,1.75,3)
t3=cKDTree(C3).query(R+rs.randn(k,3).astype(F)*.03)[1];t23=cKDTree(C2).query(C3+np.random.RandomState(4).randn(*C3.shape)*.09)[1];t12=cKDTree(C1).query(C2+np.random.RandomState(6).randn(*C2.shape)*.2)[1];t2=t23[t3];t1=t12[t2]
o3,o2,o1=(R-C3[t3])@HR,(C3[t3]-C2[t2])@HR,(C2[t2]-C1[t1])@HR
own=rs.rand(k,6).astype(F);ownN=rs.randn(k,3).astype(F);T=np.linspace(0,1,M_,dtype=F)
def cut(P,i,o):
    # the hairs i end where o turns positive
    o[:,:2]=-1;hit=(o>0).any(1);j=(o>0).argmax(1);a=np.arange(len(i));u=np.where(hit,j-1+(-o[a,j-1])/np.maximum(o[a,j]-o[a,j-1],1e-6),M_-1)
    f=u[:,None]*T[None];g0=np.minimum(f.astype(int),M_-2);f=(f-g0)[...,None];P[i]=P[i[:,None],g0]*(1-f)+P[i[:,None],g0+1]*f
WORLD=lambda Q:(Q@HR.T+HC).astype(F)
TI=np.random.RandomState(3).rand(len(C3)).astype(F)[t3];LO=(.5*np.random.RandomState(12).rand(len(C2)).astype(F)[t2]+.35*TI+.15*own[:,0]);SV=np.clip(.6*TI+.4*own[:,5],0,1)                 # which strand gives way first when one state turns into the next
TRIM=lambda P:smin(smin(ell(P,(0,-.1,.75),(6.55,6.7,7.0)),ell(mir(P),(5.0,.2,-1.9),(1.95,3.0,4.3)),1.8),ell(P,(0,-3.9,-2.7),(4.5,4.7,4.1)),1.)
def reach(env):
    # how far a hair can go before it leaves the shape
    q=unit(n*lift[:,None]+c*(1-lift)[:,None]);o=np.full(len(p),5.4,F)
    for t in np.arange(5.2,.4,-.2):o=np.where(env(p+q*t)>0,t,o)
    return o
WIND=(unit(A(-1,.12,.20))@HR).astype(F)
def style(q):
    # clump: how much the hairs of a big, middle, small tuft run together; lean: how wild the tufts stand; cling: how near to the skin they lie; cut: the scissors
    q={**dict(stray=.045,lift=1.,len=1.,fly=.02,frizz=.035,bend=0.,drop=2.,eye=.015,lip=.42,stop=.30,dirt=(.0,.03),mats=0,blift=0.,soft=1.,rag=.12,wind=0.,cling=None,cut=None,env=None,part=0,fix=None,scarf=0,body=1.,even=.6,comb=.35,shut=0),**q}
    g=np.random.RandomState(11);lean=sum(a*g.randn(len(C),3)[t] for a,C,t in zip(q['lean'],(C1,C2,C3),(t1,t2,t3))).astype(F)+ownN*q['stray'];bs=q['soft']+(1-q['soft'])*hw;lean*=bs[:,None]
    # felt: some big tufts at ears, cheeks and chest have grown together
    mt=np.zeros(k,F)
    if q['mats']:
        # felt: the big tuft next to each of these places has grown into a knot
        KN=np.array([(-6.1,-1.4,-3.6),(6.2,-1.6,-3.0),(-3.4,-3.6,-10.6),(3.6,-3.4,5.0),(4.6,-3.,-12.5)]);KN=C1[cKDTree(C1).query(KN)[1]];di,wh=cKDTree(KN).query(C1);mt=(di<1.75)[t1].astype(F);wh=wh[t1]
    nn=unit(n*.55+n[i2][t2]*.45);cq=c
    if q['part']:c_=np.stack([np.where(x>0,1.,-1.),.1+0*x,-.25+0*x],1);c_-=n*(c_*n).sum(1)[:,None];cq=unit(c+(unit(c_)-c)*(ss(.2,2.2,z)*hw)[:,None]).astype(F)
    cc=unit(cq*.4+cq[i2][t2]*.6);li=np.clip(lift*q['lift']+q['blift']*(1-hw),0,.9)[:,None];d0=nn*li+cc*(1-li)+lean*(.35+.65*(1-mw*.7))[:,None]
    wd=(q['wind']*(1-.6*mw))[:,None];d0=unit(d0)+WIND*wd*.55
    f=(d0*n).sum(1);d0+=n*np.maximum((.03 if q['cling'] else .16)-f,0)[:,None];d0=unit(d0)
    va=1-q['even']*cr;LL=L*(1-(.20-.40*g.rand(len(C2))[t2])*va)*(1-(.26-.34*own[:,0])*va)*q['len']*(q['body']+(1-q['body'])*hw)*(1-.30*mt);LL=np.where(own[:,1]<q['fly'],LL*(1.08+.32*own[:,2]),LL).astype(F)
    if q['env']:Lt=reach(q['env']);LL=np.where(hw<.5,LL,np.where((mw<.5)&(lw<.5)&~near,Lt*(1.05+.12*own[:,0]),np.minimum(LL,Lt*1.08))).astype(F)
    if q['fix']:LL=((q['fix'][0]+q['fix'][1]*own[:,0])*np.where(near|(mw>.5),.7,1.)).astype(F)
    amp=(.45+.55*np.clip(LL/3,0,1)+.35*cr)*(1-.75*mw*(1-np.abs(s)))
    def curl(a,lam,t,key):
        g=np.random.RandomState(key);nt=t.max()+1;ph=g.rand(nt)*TAU;l=lam*(.6+.85*g.rand(nt));h=np.where(g.rand(nt)<.5,-1,1);am=a*(.25+1.7*g.rand(nt)**1.6);return am[t],l[t],ph[t],h[t]
    cu=[curl(a,l,t,20+i) for i,(a,l,t) in enumerate(zip(q['curl'],q['wave'],(t1,t2,t3)))]
    e1=unit(np.cross(d0,np.where(np.abs(d0[:,:1])<.8,A(1,0,0)[None],A(0,1,0)[None])));e2=np.cross(d0,e1);P=np.empty((k,M_,3),F);NG=np.repeat(n[:,None],M_,1);pos=np.zeros((k,3),F);v=d0.copy();h=LL/(M_-1)
    ph=own[:,3]*TAU;ph2=own[:,4]*TAU;lm=.45+.5*own[:,5];cl=(q['cling'][0]+q['cling'][1]*LO*(1-.55*ew)) if q['cling'] else None
    for i,t in enumerate(T):
        l=t*LL;off=(e1*ownN[:,:1]+e2*ownN[:,1:2])*(q['bend']*(l/3)**2)[:,None]
        for a,lam,f0,hd in cu:w=a*amp*np.clip(l/lam*1.6,0,1);th=f0+TAU*l/lam;off+=e1*(w*np.cos(th))[:,None]+e2*(w*np.sin(th)*hd)[:,None]
        w=(q['frizz']+.05*mt)*amp*np.clip(l/.6,0,1);off+=e1*(w*np.sin(ph+TAU*l/lm))[:,None]+e2*(w*np.sin(ph2+TAU*l/(lm*.8)))[:,None]
        ff=[((b*bs+(e-b)*mt)*np.clip(l/(r*(1-.5*mt)),0,1)**1.3)[:,None] for b,r,e in zip(q['clump'],q['reach'],(.86,.95,.95))]
        P[:,i]=p+pos+off-o1*ff[0]-o2*ff[1]-o3*ff[2]
        if i==M_-1:break
        v=unit(v+(G*q['drop']+cc*q['comb']+WIND*wd*3.2)*(h*.16)[:,None]);pos=pos+v*h[:,None]
        if cl is not None:
            # the coat lies on the skin, or on the hair below it: no way through, on along it
            Q=(p+pos).astype(F);of=cl*np.clip((l+h)/.7,0,1);dd=ev(skin,WORLD(Q));u=np.where(dd<of)[0];gr=(grad(skin,WORLD(Q[u]))@HR).astype(F);pos[u]+=gr*(of-dd)[u][:,None];v[u]-=gr*np.minimum((v[u]*gr).sum(1),0)[:,None];v=unit(v);NG[u,i+1]=gr
    P[:,0]=p-n*.05
    if q['mats']:
        # strands of the tufts round it run into the knot and round and round in it; some ends stick out
        u=np.where(mt>0)[0];j=wh[u];K=np.stack([np.bincount(j,p[u][:,a],len(KN)) for a in range(3)],1)/np.maximum(np.bincount(j,minlength=len(KN)),1)[:,None];Kn=np.stack([np.bincount(j,n[u][:,a],len(KN)) for a in range(3)],1);K=(K+unit(Kn+1e-6)*2.05+G[0]*.8)[j].astype(F)
        g=np.random.RandomState(5);b=unit(G[u]+.55*g.randn(len(u),3));a=unit(np.cross(b,g.randn(len(u),3)));rr=(1.12*g.rand(len(u))**.42)[:,None]*(1+.34*np.sin(a[:,:1]*4+a[:,1:2]*5+j[:,None]*2.));en=2+(g.rand(len(u))*4).astype(int);lo_=g.rand(len(u))<.16
        for i in range(2,M_):w=np.clip((i-en+1)/3.,0,1)*np.where(lo_&(i>8),.35,1.);w=w[:,None];th=(i*1.05+ph[u])[:,None];P[u,i]=P[u,i]*(1-w)+(K+(a*np.cos(th)*.92+b*np.sin(th)*1.42)*rr)*w
        # what grows round the knot runs into it and ends there
        for a in range(len(KN)):kc=K[np.argmax(j==a)];i=np.where((mt==0)&(norm(p-kc)<5.5)&(own[:,3]>.10))[0];cut(P,i,1.10-norm((P[i]-kc)/A(.92,1.3,1.35)))
    # hairs that would grow through the skin are lifted
    lo=.03 if q['cling'] and q['cling'][1]<.5 else .10
    for i in range(1,M_):dd=np.minimum(ev(head,P[:,i]),ev(ear,P[:,i]));sk=(dd<lo)&(hw>.6);P[sk,i]+=NG[sk,i]*(lo+.02-dd[sk])[:,None]
    for _ in range(3):P[:,1:-1]=P[:,1:-1]*.5+(P[:,:-2]+P[:,2:])*.25
    # scissors: the round is cut, nearly every tip ends on it
    if q['cut']:
        i=np.where(cutw)[0];cut(P,i,ev(ball,P[i].reshape(-1,3)).reshape(-1,M_)-(q['cut'][0]+q['cut'][1]*own[i,1]**2+.6*(own[i,2]<.012))[:,None])
        if len(q['cut'])>2:i=np.where((lw>.4)|((ew>.4)))[0];cut(P,i,ev(ROUND,P[i].reshape(-1,3)).reshape(-1,M_)-(.25*own[i,1]**2)[:,None])
    if q['env']:i=np.where(hw>.5)[0];cut(P,i,ev(q['env'],P[i].reshape(-1,3)).reshape(-1,M_)-(.02+.20*own[i,1]**2+.35*(own[i,2]<.008))[:,None])
    if q['scarf']:
        # under the scarf the coat is pressed flat
        i=np.where((hw<.5)&(R[:,2]>-17.5))[0];Q=WORLD(P[i].reshape(-1,3));f=np.arctan2(Q[:,0],AX(Q[:,2])-Q[:,1]);cut(P,i,np.where((Q[:,2]<ZT(f)+.35)&(Q[:,2]>ZB(f)-.02),ev(skin,Q)-.62,-1.).reshape(-1,M_))
    # the hair of the upper lip ends at the line of the mouth, a few cross it
    i=np.where((np.abs(x)<2.4)&(y<-4.6)&(z>zl(x))&(z<-1.4)&(own[:,2]>q['lip']+.6*ss(.5,1.6,np.abs(x))))[0];cut(P,i,np.where((np.abs(P[i,:,0])<1.7),zl(P[i,:,0])+(.02+.20*own[i,4:5])-P[i,:,2],-1.))
    # eyes and nose are free. A few hairs stay in front
    keep=np.ones(k,bool);r=np.random.RandomState(9).rand(k)
    # seen from the camera nothing hangs before the eyes: what would is cut off at their edge, ragged or neat
    ca=HI(A(0,-92,1.2)[None])[0];ye=EYE[1]-.9;f=(ye-ca[1])/(P[...,1]-ca[1]);rg=1-q['rag']*own[:,4:5];X=(np.abs(ca[0]+(P[...,0]-ca[0])*f)-EYE[0])/(.98*rg);Z=(ca[2]+(P[...,2]-ca[2])*f-EYE[2]+.02)/(.74*rg);o=np.where(P[...,1]<ye+.3,1-np.sqrt(X*X+Z*Z),-1.)-9*q['shut'];keep&=~((o[:,0]>0)&(np.abs(p[:,0])>1.12));i=np.where((o>0).any(1)&(r>q['eye']))[0];cut(P,i,o[i])
    X=(P[...,0]-NOSE[0])/1.12;Z=(P[...,2]-NOSE[2])/.92;ins=((X*X+Z*Z<1)&(P[...,1]<-7.6)).any(1);keep&=~(ins&(r>.012))
    g=np.random.RandomState(31);dirt=np.clip(q['dirt'][0]+q['dirt'][1]*(.6*g.randn(len(C1))[t1]+.5*g.randn(len(C2))[t2])+.55*mt+.60*inner+q['stop']*st_,0,1).astype(F)
    # a little rust under the eyes and round the mouth, cream on the ears: no white dog is white everywhere
    warm=.45*np.exp(-(((np.abs(p[:,0])-1.45)/.55)**2+((p[:,2]+1.25)/.95)**2))*(p[:,1]<-3)+.34*np.exp(-((p[:,2]+3.1)/.8)**2)*ss(-4.5,-6.2,p[:,1])+.35*ew*ss(1.,-3.,p[:,2])
    W=WORLD(P[keep].reshape(-1,3)).reshape(-1,M_,3);W[...,2]=np.maximum(W[...,2],-34.42);print('hairs',len(W),'of',k,'length',round(float(LL.mean()),2),flush=True);return dict(P=W,sv=SV[keep].astype(F),rf=rf[keep].astype(F),len=LL[keep].astype(F),dirt=dirt[keep],mat=mt[keep],warm=warm[keep].astype(F),rnd=own[keep,5].astype(F))
ROUND=lambda P:np.minimum(ell(P,(0,-1.4,-.2),(6.7,7.4,6.9)),ell(mir(P),(5.30,.35,-1.5),(1.45,2.7,4.5)))
S=dict(
 before =dict(rag=.15,clump=(.50,.80,.88),reach=(4.0,2.2,1.4),lean=(.14,.24,.10),lift=.86,len=1.04,fly=.03,curl=(.38,.42,.17),wave=(3.8,1.9,.95),drop=2.7,cling=(.12,1.7),eye=.004,lip=.5,dirt=(.36,.14),mats=1,even=.2),
 wet    =dict(clump=(.55,.94,.985),reach=(3.0,1.15,.6),lean=(.03,.06,.03),stray=.012,lift=.04,len=.92,fly=0.,curl=(.16,.12,.04),wave=(4.5,2.4,1.2),frizz=.006,drop=1.3,comb=1.2,cling=(.03,.20),eye=.02,lip=.4,dirt=(.0,.05),even=.2),
 blown  =dict(clump=(.14,.36,.52),reach=(4.5,2.8,1.8),lean=(.24,.30,.12),lift=1.1,len=1.30,fly=.05,curl=(.34,.28,.09),wave=(5.5,2.9,1.4),bend=.14,drop=.3,cling=(.10,1.0),wind=1.15,eye=.004,lip=.45,even=.3),
 combed =dict(blift=.08,soft=.7,clump=(.06,.20,.50),reach=(4.5,2.8,1.7),lean=(.08,.13,.08),lift=1.14,len=1.12,fly=.012,curl=(.12,.18,.09),wave=(5.5,3.,1.5),frizz=.045,bend=.30,drop=1.5,cut=(.30,.45)),
 trimmed=dict(env=TRIM,blift=.30,soft=.4,clump=(.06,.18,.34),reach=(4.0,2.4,1.4),lean=(.03,.05,.05),lift=1.12,len=1.05,fly=.0,curl=(.06,.10,.06),wave=(5.,2.6,1.3),bend=.10,drop=1.,body=.60,eye=.01,lip=.35),
 short  =dict(fix=(.50,.22),scarf=1,clump=(.02,.10,.22),reach=(3.,1.6,.8),lean=(.03,.05,.04),lift=.42,fly=0.,curl=(.0,.02,.02),wave=(5.,2.6,1.3),drop=1.2,eye=.0,lip=.3,frizz=.01,stray=.03),
 long   =dict(part=1,scarf=1,clump=(.30,.60,.72),reach=(5.5,3.4,2.),lean=(.08,.10,.05),lift=.62,len=1.65,fly=.02,curl=(.30,.22,.05),wave=(8.,4.6,2.2),drop=4.2,comb=.5,cling=(.08,1.0),eye=.004,lip=.5,even=.3,frizz=.02,stray=.02,dirt=(.10,.10)))
S['done']=dict(S['trimmed'],scarf=1);S['shut']=dict(S['trimmed'],shut=1)             # the same hairs, also where the open eye keeps them away
if __name__=='__main__':
    for nm in sys.argv[2:]:np.savez(OUT+f'/hair-{nm}.npz',**style(S[nm]))
