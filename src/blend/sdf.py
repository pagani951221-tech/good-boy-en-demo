# distance fields and surface nets, taken from src/dog.py
import numpy as np
F=np.float32
A=lambda *v:np.array(v,F)
norm=lambda v:np.sqrt((v*v).sum(-1));unit=lambda v:v/np.maximum(norm(v)[...,None],1e-6)
def ell(P,c,r,ax=0,az=0):
    q=P-A(*c)
    if ax:s,k=np.sin(ax),np.cos(ax);q=np.stack([q[...,0],q[...,1]*k+q[...,2]*s,-q[...,1]*s+q[...,2]*k],-1)
    if az:s,k=np.sin(az),np.cos(az);q=np.stack([q[...,0]*k+q[...,1]*s,-q[...,0]*s+q[...,1]*k,q[...,2]],-1)
    r=A(*r);a=norm(q/r);b=norm(q/(r*r));return a*(a-1)/np.maximum(b,1e-6)
def cone(P,a,b,r1,r2):
    a,b=A(*a),A(*b);d=b-a;h=np.clip(((P-a)@d)/(d@d),0,1);return norm(P-a-h[...,None]*d)-(r1+(r2-r1)*h)
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
smax=lambda a,b,k:-smin(-a,-b,k)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def chain(P,L,k=.6):
    d=None
    for i in range(len(L)-1):
        c=cone(P,L[i][:3],L[i+1][:3],L[i][3],L[i+1][3]);d=c if d is None else smin(d,c,k)
    return d
mir=lambda P:np.concatenate([np.abs(P[...,:1]),P[...,1:]],-1)
def ev(f,P,n=400000):
    P=np.asarray(P,F);return np.concatenate([f(P[i:i+n]) for i in range(0,len(P),n)]).astype(F)
def grad(f,P,e=.05):
    g=np.stack([ev(f,P+e*np.eye(3,dtype=F)[i])-ev(f,P-e*np.eye(3,dtype=F)[i]) for i in range(3)],-1);return unit(g)
def nets(f,lo,hi,h):
    lo,hi=A(*lo),A(*hi);n=np.ceil((hi-lo)/h).astype(int)+1;ax=[lo[i]+h*np.arange(n[i],dtype=F) for i in range(3)]
    V=np.empty(n,F)
    for i in range(n[0]):
        y,z=np.meshgrid(ax[1],ax[2],indexing='ij');V[i]=ev(f,np.stack([np.full(y.size,ax[0][i],F),y.ravel(),z.ravel()],-1)).reshape(n[1],n[2])
    S=V<0;C=[(a,b,c) for a in(0,1) for b in(0,1) for c in(0,1)];sl=lambda M,c:M[c[0]:n[0]-1+c[0],c[1]:n[1]-1+c[1],c[2]:n[2]-1+c[2]]
    cnt=sum(sl(S,c).astype(np.int8) for c in C);mk=(cnt>0)&(cnt<8);I=np.argwhere(mk);idx=np.full(mk.shape,-1);idx[mk]=np.arange(len(I))
    P=np.zeros((len(I),3),F);w=np.zeros(len(I),F)
    for a in C:
        for d in range(3):
            if a[d]:continue
            b=list(a);b[d]=1;va,vb=V[tuple((I+a).T)],V[tuple((I+b).T)];k=(va<0)!=(vb<0);t=np.where(k,va/np.where(k,va-vb,1),0);q=np.tile(A(*a),(len(I),1));q[:,d]=t;P+=q*k[:,None];w+=k
    P=lo+h*(I+P/w[:,None]);T=[]
    for d in range(3):
        u,v=(d+1)%3,(d+2)%3;a=[slice(None)]*3;b=[slice(None)]*3;a[d]=slice(0,-1);b[d]=slice(1,None);E=np.argwhere(S[tuple(a)]!=S[tuple(b)]);E=E[(E[:,u]>0)&(E[:,v]>0)&(E[:,u]<n[u]-1)&(E[:,v]<n[v]-1)]
        o=np.zeros((4,3),int);o[1,u]=-1;o[2,u]=-1;o[2,v]=-1;o[3,v]=-1;q=np.stack([idx[tuple((E+k).T)] for k in o],1);fl=S[tuple(E.T)];q[~fl]=q[~fl][:,::-1];T.append(q)
    Q=np.concatenate(T);return P.astype(F),Q
def tris(P,Q):
    a=norm(P[Q[:,0]]-P[Q[:,2]])<norm(P[Q[:,1]]-P[Q[:,3]]);return np.concatenate([np.where(a[:,None],Q[:,[0,1,2]],Q[:,[0,1,3]]),np.where(a[:,None],Q[:,[0,2,3]],Q[:,[1,2,3]])])
