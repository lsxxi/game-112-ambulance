"""Master body surface of the Sprinter (implicit: f<0 inside) + projections, reference views and panel cutter.
Car space: x rearward (front axle 0, rear axle 3.665), y right, z up. Every table is read from the reference sheet."""
import numpy as np, math
from geo import *
WB=3.665
KS,X0,G0=104.2,212.,772.                       # side view: px per metre, front axle, ground
sx=lambda p:(p-X0)/KS
sz_=lambda p:(G0-p)/KS
YF=lambda p:(200.-p)/133.5; ZF=lambda p:(453.-p)/133.5      # front view (picture left half = car right half, +y)
YR=lambda p:(p-561.)/132.; ZR=lambda p:(450.-p)/132.        # rear view (picture right = +y)
L0,L1=-1.4,5.3
ZL=[.15,.30,.45,.60,.80,1.00,1.20,1.40,1.60,1.80,2.00,2.11,2.20,2.275,2.34,2.42,2.50,2.62]
XS=[-1.1,-.6,0,.6,1.3,2.5,4.0,4.6,5.0]
_m=[.925,.950,.963,.970,.975,.975,.970,.957,.935,.906,.873,.853,.834,.815,.795,.752,.660,.48]
WT=np.array([np.array(_m)+d for d in(np.r_[np.full(8,-.030),np.full(10,-.045)],np.full(18,-.018),np.r_[np.full(8,-.008),np.full(10,-.012)],np.full(18,-.002),np.zeros(18),np.full(18,.002),np.full(18,.002),np.r_[np.zeros(9),np.full(9,-.002)],np.full(18,-.006))])
def _W(X,Z):
    A=pchip(XS,WT,X[:,0]); return np.stack([pchip(ZL,a,Z[0]) for a in A])
W1=Grid(L0,L1,0,2.7,.0125,_W,.05,.018)
ARC_F,ARC_R=(0.,.369),(WB,.369)
def flare(X,Z):
    r=0
    for (cx,cz),Ro in((ARC_F,.572),(ARC_R,.602)):
        d=np.hypot(X-cx,(Z-cz)*(1. if cx<1 else 1.02)); r=np.maximum(r,smooth(Ro+.004,Ro-.012,d)*(.017-.004*np.clip((Ro-d)/.12,0,1)))
    return r*smooth(.74,.80,Z)
def _Wf(X,Z):
    r=flare(X,Z)
    k=smooth(.55,1.15,X)                                              # swage lines of the high side wall
    r=r-.010*k*smooth(2.268,2.284,Z)                                  # roof side step
    r=r-.0055*smooth(.95,1.25,X)*np.exp(-((Z-2.112)/.006)**2)         # pressed line above the windows
    r=r+.0035*np.exp(-((Z-.735)/.02)**2)*0
    return r
W2=Grid(L0,L1,0,2.7,.008,_Wf,.004,.004)
def W(x,z): return W1(x,z)+W2(x,z)
# hood and roof silhouettes (side view pixels)
_h=[(104,690),(110,675),(118,665.5),(121,660.5),(125,656.8),(132,652.3),(140,648),(157,640),(178,630.8),(190,626.5),(198,623.8),(212,620.5),(240,617)]
HX=[sx(p[0]) for p in _h]; HZ=[sz_(p[1]) for p in _h]
_c=[(170,651),(184,637.5),(198,624),(210,612.2),(220,602.2),(240,582),(262,560),(275,547.6),(290,536.6),(300,530.4),(320,521),(335,516.8),(350,514.8),(380,513.2),(420,512.6),(520,511.6),(650,512),(690,513.6),(712,517)]
CX=[sx(p[0]) for p in _c]; CZ=[sz_(p[1]) for p in _c]
def crest(X): return np.interp(X,[-.95,-.87,-.10,.2],[.50,.56,.80,.84])
def _hood(X,Y):
    y=np.abs(Y); d=pchip([0,.3,.5,.62,.72,.84,.92,1.05],[0,.004,.016,.034,.060,.110,.18,.36],y)
    return pchip(HX,HZ,X+.05*y*y,ext=True)-d*pchip([-1,-.6,-.25,0,.3],[1.0,1.15,.72,.22,.15],X)
def _hoodf(X,Y):
    y=np.abs(Y); c=crest(X); e=smooth(-.98,-.86,X)
    r=.011*smooth(c+.022,c-.012,y)*e                                   # raised centre between the two crest lines
    return r
def _cab(X,Y):
    y=np.abs(Y); z=pchip(CX,CZ,X-.205*y*y,ext=True); k=smooth(.55,1.25,X)
    return z-k*pchip([0,.3,.5,.62,.70,.80,1.0],[0,.003,.010,.018,.030,.070,.20],y)
RIBY=(.155,.465)
def _cabf(X,Y):
    y=np.abs(Y); r=0*X
    for a,b in((1.93,2.36),(2.43,3.76),(3.83,4.12)):
        for c in RIBY: r=r+.006*smooth(a,a+.03,X)*smooth(b,b-.03,X)*smooth(.036,.024,np.abs(y-c))
    r=r-.005*smooth(1.35,1.42,X)*smooth(4.62,4.55,X)*np.exp(-((y-.665)/.008)**2)       # roof drip channel
    return r
H1=Grid(L0,.9,-1.2,1.2,.0125,_hood,.018,.02); H1f=Grid(L0,.9,-1.2,1.2,.008,_hoodf,.006,.004)
H2=Grid(L0,L1,-1.2,1.2,.0125,_cab,.022,.02); H2f=Grid(1.2,L1,-1.2,1.2,.008,_cabf,.004,.004)
def Hh(x,y): return H1(x,y)+H1f(x,y)
def Hc(x,y): return H2(x,y)+H2f(x,y)*(x>1.2)
FZ=[.10,.20,.27,.32,.36,.47,.66,.70,.735,.80,.90,.98,1.04,1.10,1.18,1.26,1.40]
FX=[-.70,-.86,-.955,-.995,-1.003,-1.004,-1.002,-.985,-.962,-.950,-.932,-.910,-.880,-.82,-.72,-.66,-.64]
PY=[0,.2,.3,.4,.5,.6,.67,.75,.83,.88,.92,.955,.985,1.02,1.15]
PX=[0,.006,.014,.028,.053,.093,.138,.205,.300,.385,.495,.64,.86,1.3,3.2]
def _F(Y,Z):
    y=np.abs(Y); s=pchip([.2,.35,.6,.72,.9,1.1],[1.0,1.02,1.02,1.0,.985,.965],Z); return pchip(FZ,FX,Z)+pchip(PY,PX,y/s,ext=True)
Fg=Grid(-1.2,1.2,0,2.7,.006,_F,.014,.012)
RZ=[.15,.30,.45,.77,1.27,1.65,1.89,2.13,2.30,2.40,2.47,2.55,2.65]
RX=[4.82,4.872,4.886,4.893,4.893,4.884,4.866,4.826,4.782,4.742,4.690,4.58,4.40]
QY=[0,.4,.7,.80,.855,.90,.935,.965,.988,1.01,1.12]
QX=[0,.006,.020,.034,.052,.080,.118,.172,.25,.40,1.6]
def _R(Y,Z):
    y=np.abs(Y); s=pchip(ZL,np.array(_m)/.975,Z); return pchip(RZ,RX,Z)-pchip(QY,QX,y/np.maximum(s,.5),ext=True)
Rg=Grid(-1.2,1.2,0,2.7,.0125,_R,.010,.014)

def f(P,use='WHFR'):
    x,y,z=P[...,0],np.abs(P[...,1]),P[...,2]; r=None
    def add(g,k):
        nonlocal r; r=g if r is None else smax(r,g,k)
    if 'W' in use: add(y-W(x,z),.05)
    if 'H' in use: add(z-smax(Hh(x,y),Hc(x,y),.055),.085)
    if 'h' in use: add(z-Hh(x,y),.07)
    if 'c' in use: add(z-Hc(x,y),.10)
    if 'F' in use: add(Fg(y,z)-x,.06)
    if 'R' in use: add(x-Rg(y,z),.05)
    return r
def grad(P,use,h=.0012):
    g=np.stack([f(P+d,use)-f(P-d,use) for d in np.eye(3)*h],-1); return nrm(g)

def march(O,D,t0,t1,use,n=14):
    """outermost root along O+tD, t0 outside -> t1 inside: coarse march then safeguarded false position"""
    O=np.broadcast_to(O,D.shape); N=len(D); a=np.full(N,float(t0)); b=np.full(N,float(t1)); n=min(n,16)
    fa=f(O+t0*D,use); fb=np.full(N,-1.); done=fa<0; done[:]=False
    for k in range(1,n+1):
        i=np.flatnonzero(~done)
        if len(i)==0: break
        t=t0+(t1-t0)*k/n; v=f(O[i]+t*D[i],use); hit=v<0
        b[i[hit]]=t; fb[i[hit]]=v[hit]; done[i[hit]]=True; a[i[~hit]]=t; fa[i[~hit]]=v[~hit]
    miss=~done; side=np.zeros(N)
    for k in range(9):
        w=np.clip(fa/(fa-fb+1e-15),.02,.98); 
        if k in(3,6): w[:]=.5
        m=a+(b-a)*w; v=f(O+m[:,None]*D,use); neg=v<0
        fa=np.where(neg&(side==-1),fa*.5,fa); fb=np.where(~neg&(side==1),fb*.5,fb); side=np.where(neg,-1,1)
        b=np.where(neg,m,b); fb=np.where(neg,v,fb); a=np.where(neg,a,m); fa=np.where(neg,fa,v)
    w=np.clip(fa/(fa-fb+1e-15),0,1); P=O+(a+(b-a)*w)[:,None]*D; P[miss]=np.nan; return P

# ---------- projections: uv (metres) <-> ray ----------
class Side:
    def ray(s,uv): 
        O=np.c_[uv[:,0],np.full(len(uv),1.25),uv[:,1]]; return O,np.tile([0,-1.,0],(len(uv),1)),0,1.15
    def uv(s,P): return P[:,[0,2]]
class SideP:
    zc=1.2;R=1.1
    def ray(s,uv):
        a=uv[:,1]/s.R; O=np.c_[uv[:,0],0*a,0*a+s.zc]; return O,np.c_[0*a,np.cos(a),np.sin(a)],1.4,.25
    def uv(s,P): return np.c_[P[:,0],np.arctan2(P[:,2]-s.zc,np.abs(P[:,1]))*s.R]
class HoodP:
    def __init__(s,xc=.15,zc=.35,R=.8,t0=1.75,t1=.3): s.xc=xc;s.zc=zc;s.R=R;s.t=(t0,t1)
    def ray(s,uv):
        a=uv[:,0]/s.R; O=np.c_[0*a+s.xc,uv[:,1],0*a+s.zc]; return O,np.c_[-np.cos(a),0*a,np.sin(a)],*s.t
    def uv(s,P): return np.c_[np.arctan2(P[:,2]-s.zc,-(P[:,0]-s.xc))*s.R,P[:,1]]
class Top:
    def ray(s,uv): O=np.c_[uv,np.full(len(uv),2.75)]; return O,np.tile([0,0,-1.],(len(uv),1)),0,2.1
    def uv(s,P): return P[:,:2]
class Rear:
    def ray(s,uv): O=np.c_[np.full(len(uv),5.2),uv]; return O,np.tile([-1.,0,0],(len(uv),1)),0,1.5
    def uv(s,P): return P[:,1:]
class RearP:  # polar about a lateral axis: tailgate incl. spoiler
    def __init__(s,xc=2.45,zc=.9,R=.9): s.xc=xc;s.zc=zc;s.R=R
    def ray(s,uv):
        a=uv[:,1]/s.R; O=np.c_[0*a+s.xc,uv[:,0],0*a+s.zc]; return O,np.c_[np.cos(a),0*a,np.sin(a)],1.5,.2
    def uv(s,P): return np.c_[P[:,1],np.arctan2(P[:,2]-s.zc,P[:,0]-s.xc)*s.R]
class Cyl:    # polar about a vertical axis (bumpers, lamps); sgn -1 front, +1 rear
    def __init__(s,xc,sgn,R=.85): s.xc=xc;s.sgn=sgn;s.R=R
    def ray(s,uv):
        a=uv[:,0]/s.R; O=np.c_[0*a+s.xc,0*a,uv[:,1]]; return O,np.c_[s.sgn*np.cos(a),np.sin(a),0*a],1.7,.25
    def uv(s,P): return np.c_[np.arctan2(P[:,1],s.sgn*(P[:,0]-s.xc))*s.R,P[:,2]]
class Sph:
    def __init__(s,c,sgn,R=.95): s.c=np.array(c,float);s.sgn=sgn;s.R=R
    def ray(s,uv):
        a,b=uv[:,0]/s.R,uv[:,1]/s.R; return np.tile(s.c,(len(uv),1)),np.c_[s.sgn*np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],1.9,.15
    def uv(s,P):
        d=nrm(P-s.c); return np.c_[np.arctan2(d[:,1],s.sgn*d[:,0]),np.arcsin(np.clip(d[:,2],-1,1))]*s.R

# ---------- reference views (orthographic sheet) ----------
def cam_ray(view,p):
    p=np.asarray(p,float); n=len(p); o=np.zeros(n)
    if view=='S': return np.c_[sx(p[:,0]),o+3.,sz_(p[:,1])],np.tile([0,-1.,0],(n,1))
    if view=='F': return np.c_[o-3.,YF(p[:,0]),ZF(p[:,1])],np.tile([1.,0,0],(n,1))
    if view=='R': return np.c_[o+7.,YR(p[:,0]),ZR(p[:,1])],np.tile([-1.,0,0],(n,1))
RNG={'S':(1.9,2.9),'F':(1.9,4.2),'R':(1.95,3.2)}
def resample_keep(p,step):
    out=[p[0]]
    for a,b in zip(p[:-1],p[1:]):
        k=max(1,int(math.ceil(np.linalg.norm(b-a)/step))); out+=[a+(b-a)*(i+1)/k for i in range(k)]
    return np.array(out)
def hit(view,p,use='WHFR',sm=False,n=6):
    p=np.asarray(p,float); p=catmull(p,n) if sm else resample_keep(p,1.6)
    O,D=cam_ray(view,p); P=march(O,D,*RNG[view],use,60); return P[~np.isnan(P[:,0])]
def topxy(p,use='WHFR',sm=True):
    """plan coordinates in metres (x,y) -> 3D"""
    p=np.asarray(p,float); q=catmull(p,6) if sm else resample_keep(p,.015); O,D,a,b=Top().ray(q); return march(O,D,a,b,use)

def join(proj,*curves,step=.012,r=.004,drop=.0015):
    """3D curves -> closed uv outline, corners kept and slightly rounded"""
    L=[]
    for c in curves:
        q=proj.uv(np.asarray(c,float)); q=resample(q,step) if len(q)>1 else q
        if L and np.linalg.norm(L[-1]-q[0])<step*.6: q=q[1:]
        L+=list(q)
    L=np.array(L)
    if np.linalg.norm(L[0]-L[-1])<step*.6: L=L[:-1]
    L=L if area2(L)>0 else L[::-1]
    return fillet(L,r,n=3,minang=25) if r else L

def surf(proj,uv,use):
    O,D,a,b=proj.ray(uv); return march(O,D,a,b,use)

def panel(outline,proj,mat,use='WHFR',holes=(),off=None,gap=.0018,r=.0022,depth=.012,h=.02,loops=(),rim_mat=None,hole_rim=True,flip=False,hole_depth=None):
    """cut a panel from the master surface with rolled edges. off(P)->normal offset (m)"""
    M=Mesh(); Ls=[outline if area2(outline)>0 else outline[::-1]]+[q if area2(q)<0 else q[::-1] for q in holes]
    def pos(P,N): return P if off is None else P+N*off(P)[:,None]
    def nor(P,N):
        if off is None: return N
        t1=nrm(np.cross(N,[.13,.21,.97])); t2=np.cross(N,t1); e=.0015
        g1=(off(P+e*t1)-off(P-e*t1))/(2*e); g2=(off(P+e*t2)-off(P-e*t2))/(2*e)
        return nrm(N-g1[:,None]*t1-g2[:,None]*t2)
    uvL=[]; rim=[]
    for L in Ls:
        P=surf(proj,L,use); ok=~np.isnan(P[:,0]); L=L[ok];P=P[ok]; N=grad(P,use)
        T=np.roll(P,-1,0)-np.roll(P,1,0); B=nrm(np.cross(T,N))      # outward (ccw loop seen from outside)
        c=proj.uv(P+B*.001)-L; e=np.roll(L,-1,0)-np.roll(L,1,0); 
        if np.sum(e[:,1]*c[:,0]-e[:,0]*c[:,1])<0: B=-B
        q=proj.uv(P-B*(gap+r)); uvL.append(q)
    lo=np.vstack(uvL).min(0);hi=np.vstack(uvL).max(0); hy=h*.866
    gy=np.arange(lo[1]+hy/2,hi[1],hy); G=[]
    for i,y in enumerate(gy): x=np.arange(lo[0]+(h/2 if i%2 else 0)+h/4,hi[0],h); G.append(np.c_[x,np.full(len(x),y)])
    G=np.vstack(G) if G else np.zeros((0,2)); k=pip(G,uvL[0])
    for q in uvL[1:]: k&=~pip(G,q)
    G=G[k]
    if len(G):
        d=np.min([pdist(G,q) for q in uvL],0); G=G[d>h*.45]
    for q in loops: 
        qq=q[pip(q,uvL[0])]; 
        if len(qq) and len(G): G=G[pdist(G,qq,False)>h*.35]
        G=np.vstack([G,qq])
    pts,F,idx=cdt(uvL,G)
    B0=surf(proj,pts,use); bad=np.isnan(B0[:,0])
    if bad.any(): F=F[~bad[F].any(1)]; B0[bad]=0
    N0=grad(B0,use); P=pos(B0,N0); N=nor(B0,N0)
    a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; s=np.einsum('ij,ij->i',np.cross(b-a,c-a),N[F].sum(1))
    F=np.where((s<0)[:,None],F[:,::-1],F)
    M.add(P,F,mat,N,UV=pts)
    # rims
    o=0
    for k,q in enumerate(uvL):
        n=len(q); id_=idx[o:o+n]; o+=n
        if k and not hole_rim: continue
        p=P[id_]; nn=N[id_]; T=np.roll(p,-1,0)-np.roll(p,1,0); bb=nrm(np.cross(T,nn)); e=np.roll(q,-1,0)-np.roll(q,1,0)
        c=proj.uv(p+bb*.001)-proj.uv(p)
        if np.sum(e[:,1]*c[:,0]-e[:,0]*c[:,1])<0: bb=-bb
        dd=depth if k==0 or hole_depth is None else hole_depth
        rows=[];nr=[]
        for a in np.linspace(0,math.pi/2,4): rows.append(p+bb*r*math.sin(a)-nn*r*(1-math.cos(a))); nr.append(nn*math.cos(a)+bb*math.sin(a))
        rows.append(p+bb*r-nn*dd); nr.append(bb)
        m=len(rows); V=np.stack(rows,1).reshape(-1,3); NN=np.stack(nr,1).reshape(-1,3); f_=quads(n,m,cu=True)
        a,b,c=V[f_[:,0]],V[f_[:,1]],V[f_[:,2]]; s=np.einsum('ij,ij->i',np.cross(b-a,c-a),NN[f_].sum(1)); f_=np.where((s<0)[:,None],f_[:,::-1],f_)
        M.add(V,f_,rim_mat or mat,NN)
    return M

def skin(outline,proj,mat,depth,use='WHFR',holes=(),h=.035,off=None,face_in=False):
    """plain offset copy of the surface (inner shells)"""
    o=(lambda P:np.full(len(P),-depth)) if off is None else off
    M=panel(outline,proj,mat,use,holes,o,gap=0,r=.0005,depth=.001,h=h)
    if face_in:
        for i in range(len(M.F)): M.F[i]=M.F[i][:,::-1]; M.N[i]=-M.N[i]
    return M

def tuck(M,m=.012,z0=.40):
    """pull every vertex that would pierce the outer skin back inside it"""
    for i,V in enumerate(M.V):
        d=f(V); b=(d>-m)&(V[:,2]>z0)
        if not b.any(): continue
        V=V.copy()
        for _ in range(3):
            d=f(V[b]); g=grad(V[b],'WHFR'); V[b]-=g*np.clip(d+m,0,None)[:,None]
        M.V[i]=V
    return M
