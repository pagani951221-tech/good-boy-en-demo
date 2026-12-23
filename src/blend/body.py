# the dog without hair, 1 unit = 1 cm, x right, y away from us, z up. The head has its own frame (origin = middle of the skull, nose towards -y).
# python src/blend/body.py  ->  build/body.npz
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *
import math
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build');os.makedirs(OUT,exist_ok=True)
def rot(rx,ry,rz):
    c,s=math.cos,math.sin;X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]);return (Z@Y@X).astype(F)
# nod, tilt to the side, turn
HR=rot(math.radians(3),math.radians(-9),math.radians(5));HC=np.array([0,0,0],F)
EYE=np.array([2.16,-3.22,.0],F);ER=1.04;NOSE=np.array([0,-8.25,-1.28],F);EZ=.20   # eyes look a little outwards
def eyeframe(M):
    q=M-EYE;c,k=math.cos(EZ),math.sin(EZ);return np.stack([q[...,0]*c+q[...,1]*k,-q[...,0]*k+q[...,1]*c,q[...,2]],-1).astype(F)
def almond(P,g=0.):
    # below 0 inside the opening of the lids, in cm
    r=norm(P);u=np.arctan2(P[...,0],-P[...,1]);v=np.arcsin(np.clip(P[...,2]/np.maximum(r,1e-6),-1,1))+.16*u;w=.75;k=np.clip(1-(u/w)**2,0,1)
    return np.maximum(np.maximum(v-.47*k**.55,-.52*k**.60-v),np.abs(u)-w)*ER-g
def head(P,shut=0):
    M=mir(P)
    d=ell(P,(0,.4,.3),(4.25,5.0,4.2))
    d=smin(d,ell(M,(3.0,-1.7,-1.3),(1.9,2.7,2.1)),1.6)                       # cheekbones
    d=smin(d,ell(M,(1.95,-3.5,1.45),(1.5,1.0,.7)),1.2)                    # brows: the stop sits between and under them
    u=cone(P,(0,-3.4,-.75),(0,-7.3,-1.35),1.25,.95)                           # bridge of the muzzle
    u=smin(u,cone(M,(.95,-3.6,-1.9),(.78,-7.15,-2.2),1.62,1.22),.9)           # upper lips, two soft pads
    d=smin(d,u,1.1)
    d=smax(d,-ell(M,(2.35,-5.05,-.05),(1.05,1.30,.85)),.7)                    # sockets
    e=eyeframe(M);d=smin(d,norm(e)-(ER+(-.03 if shut else .09)),.75);d=d if shut else smax(d,-np.maximum(almond(e,.07),e[...,1]),.12)   # closed lids over the ball, then the opening
    d=smax(d,-ell(P,(0,-5.1,.95),(1.0,1.5,1.0)),1.2)                          # the stop
    j=cone(P,(0,-1.2,-3.5),(0,-6.3,-3.62),1.75,1.02);j=smin(j,ell(P,(0,-6.65,-3.55),(1.05,.85,.80)),.4)
    return smin(d,j,.22)                                                       # lower jaw: hardly blended, so the mouth stays a line
def ear(P):
    M=mir(P);return smin(ell(M,(5.42,.35,-1.35),(.50,1.9,3.3),az=-.06),cone(M,(3.4,.6,2.5),(5.15,.45,1.2),.8,.7),1.2)
HI=lambda P:(P-HC)@HR                                                          # world -> head frame
trunk=lambda P:(cone(P,(0,1.6,-2.6),(0,4.6,-9.2),3.3,5.4),ell(P,(0,5.8,-15.5),(7.4,7.8,9.)))
zl=lambda x:-3.08+.040*np.minimum(np.abs(x),2.3)**2                           # the line of the mouth, corners up
def skin(P):
    Q=HI(P);d=smin(head(Q),ear(Q),.7);M=mir(P)
    n,b=trunk(P);b=smin(b,ell(M,(5.4,4.4,-16.5),(3.2,4.4,6.6)),2.2);b=smin(b,ell(P,(1.5,16.,-17.5),(7.6,12.,9.)),4.);b=smin(b,smin(cone(M,(5.1,1.0,-19.),(4.7,.2,-31.6),2.9,1.75),ell(M,(4.7,-1.3,-33.),(2.1,2.9,1.5)),.8),2.0);b=smin(b,smin(cone(M,(5.6,21.,-19.),(5.4,23.,-31.6),3.6,1.7),ell(M,(5.4,21.3,-33.),(2.,2.8,1.4)),.8),2.0)
    return smin(d,smin(n,b,3.5),1.6)
def nose(P):
    M=mir(P);d=ell(P,(0,.25,.05),(1.06,1.0,.80));d=smin(d,ell(P,(0,.05,.34),(1.12,.80,.44)),.35)
    d=smin(d,ell(M,(.66,-.12,-.13),(.52,.66,.47)),.28)                         # wings
    d=smin(d,ell(P,(0,-.30,-.18),(.40,.52,.50)),.25)
    d=smax(d,-ell(M,(.50,-.86,-.10),(.215,.62,.205),az=.35),.10)               # nostrils, open to the outside
    d=smax(d,-cone(M,(.60,-.80,-.17),(1.16,-.30,-.40),.095,.06),.10)
    d=smax(d,-cone(P,(0,-.93,-.02),(0,-.62,-.80),.045,.075),.14);return d
# the scarf: a ring of cloth round the neck with a point in front. Angle from the front, height -> where the cloth is
AX=lambda z:1.6+3.*(-2.6-z)/6.6
ZT=lambda f:-7.3+2.3*np.minimum(np.abs(f)/2.,1)**1.6
ZB=lambda f:np.minimum(-15.9+8.6*np.sqrt((f/1.15)**2+.004),ZT(f)-1.9)
def lids(P):
    # P around the eyeball, already looking along -y. An almond opening in a thin wet skin
    r=norm(P);op=almond(P);sh=np.maximum(r-(ER+.115),(ER+.012)-r);d=smax(sh,-op,.08);d=smax(d,op-.16,.1);return smax(d,P[...,1]-.05,.1)
if __name__=='__main__':
    D={}
    for k,lo,hi,h in(('b',(-14,-6,-35.4),(14,28,-3.5),.34),('h',(-8,-10,-8),(8,7.5,8),.12)):P,Q=nets(skin,lo,hi,h);D[k+'P'],D[k+'T'],D[k+'N']=P,tris(P,Q),grad(skin,P)
    P,Q=nets(nose,(-1.6,-1.3,-1.2),(1.6,1.5,1.1),.036);D['noseP'],D['noseT']=P,tris(P,Q)
    P,Q=nets(lids,(-1.35,-1.4,-1.35),(1.35,.3,1.35),.032);D['lidP'],D['lidT']=P,tris(P,Q)
    np.savez(OUT+'/body.npz',HR=HR,HC=HC,EYE=EYE,ER=ER,EZ=EZ,NOSE=NOSE,**D);print({k:v.shape for k,v in D.items()})
