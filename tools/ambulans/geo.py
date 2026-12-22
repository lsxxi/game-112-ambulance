"""Geometry core: curves, splines, meshes, panels. Car space: x rearward (front axle=0), y right, z up. Metres."""
import numpy as np, math
from mathutils import geometry as mg, Vector

# ---------- 1D splines ----------
def pchip(xk, yk, x, ext=False):
    xk=np.asarray(xk,float); yk=np.asarray(yk,float); x=np.asarray(x,float)
    if not ext: x=np.clip(x,xk[0],xk[-1])
    h=np.diff(xk); d=np.diff(yk,axis=0)/(h if yk.ndim==1 else h[:,None])
    m=np.zeros_like(yk)
    a,b=d[:-1],d[1:]; h0,h1=h[:-1],h[1:]
    if yk.ndim>1: h0,h1=h0[:,None],h1[:,None]
    with np.errstate(divide='ignore',invalid='ignore'):
        w1=2*h1+h0; w2=h1+2*h0
        mm=np.where(a*b>0,(w1+w2)/(w1/a+w2/b),0.0)
    m[1:-1]=np.nan_to_num(mm); m[0]=d[0]; m[-1]=d[-1]
    i=np.clip(np.searchsorted(xk,x)-1,0,len(xk)-2)
    t=(x-xk[i])/h[i]; H=h[i]
    if yk.ndim>1: t=t[...,None]; H=H[...,None]
    r=(2*t**3-3*t**2+1)*yk[i]+(t**3-2*t**2+t)*H*m[i]+(-2*t**3+3*t**2)*yk[i+1]+(t**3-t**2)*H*m[i+1]
    lo=t<0; hi=t>1
    r=np.where(lo,yk[0]+m[0]*t*H,r); r=np.where(hi,yk[-1]+m[-1]*(t-1)*H,r)
    return r

def smooth(e0,e1,x):
    t=np.clip((x-e0)/(e1-e0),0,1); return t*t*t*(t*(6*t-15)+10)

def gauss1d(a,s,axis):
    if s<=0: return a
    r=int(4*s)+1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    p=[(0,0)]*a.ndim; p[axis]=(r,r)
    b=np.pad(a,p,mode='reflect',reflect_type='odd')
    return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),axis,b)

class Grid:
    """C2 cubic B-spline over a regular grid."""
    def __init__(s,x0,x1,y0,y1,h,fn,sx=0,sy=0):
        s.h=h; s.x0=x0-4*h; s.y0=y0-4*h
        X=np.arange(s.x0,x1+5*h,h); Y=np.arange(s.y0,y1+5*h,h)
        g=fn(*np.meshgrid(X,Y,indexing='ij'))
        s.g=gauss1d(gauss1d(g,sx/h,0),sy/h,1)
    def __call__(s,x,y):
        n,m=s.g.shape
        u=np.clip((x-s.x0)/s.h,1.001,n-2.002); v=np.clip((y-s.y0)/s.h,1.001,m-2.002)
        i=u.astype(int); j=v.astype(int); a=u-i; b=v-j
        if np.shape(x)!=np.shape(y): i,j,a,b=np.broadcast_arrays(i,j,a,b)
        def w(t): t2=t*t; t3=t2*t; r=np.empty(t.shape+(4,)); r[...,0]=1-3*t+3*t2-t3; r[...,1]=3*t3-6*t2+4; r[...,2]=-3*t3+3*t2+3*t+1; r[...,3]=t3; return r
        if not hasattr(s,'P'):
            g=s.g; q=np.zeros((n,m,16)); 
            for p in range(4):
                for r_ in range(4): q[1:n-2,1:m-2,p*4+r_]=g[p:n-3+p,r_:m-3+r_]
            s.P=q.reshape(-1,16)
        wa,wb=w(a),w(b); return ((wa[...,:,None]*wb[...,None,:]).reshape(a.shape+(16,))*s.P[i*m+j]).sum(-1)/36

def smax(a,b,r):
    h=np.clip(1-np.abs(a-b)/r,0,None); return np.maximum(a,b)+h**3*r/6

# ---------- polylines ----------
def resample(P,step,closed=False):
    P=np.asarray(P,float)
    if closed: P=np.vstack([P,P[:1]])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    keep=np.r_[True,np.diff(d)>1e-9]; P=P[keep]; d=d[keep]
    n=max(int(round(d[-1]/step)),2 if not closed else 3)
    t=np.linspace(0,d[-1],n+1)
    R=np.stack([np.interp(t,d,P[:,k]) for k in range(P.shape[1])],1)
    return R[:-1] if closed else R

def catmull(P,n=8,closed=False):
    """centripetal-ish smooth curve through points"""
    P=np.asarray(P,float)
    if len(P)<3 and not closed: return P
    if closed: Q=np.vstack([P,P[:1]])
    else: Q=P
    d=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(Q,axis=0),axis=1),1e-9)**.5)]
    m=np.zeros_like(Q)
    for i in range(len(Q)):
        if closed:
            a=Q[i-1] if i>0 else Q[-2]; b=Q[i]; c=Q[i+1] if i<len(Q)-1 else Q[1]
            h0=d[i]-d[i-1] if i>0 else d[-1]-d[-2]; h1=d[i+1]-d[i] if i<len(Q)-1 else d[1]
        elif i==0: m[i]=(Q[1]-Q[0])/(d[1]-d[0]); continue
        elif i==len(Q)-1: m[i]=(Q[-1]-Q[-2])/(d[-1]-d[-2]); continue
        else: a,b,c=Q[i-1],Q[i],Q[i+1]; h0=d[i]-d[i-1]; h1=d[i+1]-d[i]
        m[i]=((b-a)/h0*h1+(c-b)/h1*h0)/(h0+h1)
    out=[]
    for i in range(len(Q)-1):
        H=d[i+1]-d[i]
        for t in np.arange(n)/n:
            out.append((2*t**3-3*t**2+1)*Q[i]+(t**3-2*t**2+t)*H*m[i]+(-2*t**3+3*t**2)*Q[i+1]+(t**3-t**2)*H*m[i+1])
    if not closed: out.append(Q[-1])
    return np.array(out)

def fillet(P,r,closed=True,n=5,minang=12):
    """round the corners of a polyline; r scalar or per-vertex"""
    P=np.asarray(P,float); N=len(P); r=np.broadcast_to(r,(N,))
    out=[]
    for i in range(N):
        if not closed and i in(0,N-1): out.append(P[i]); continue
        a,b,c=P[i-1],P[i],P[(i+1)%N]
        u=a-b; v=c-b; lu=np.linalg.norm(u); lv=np.linalg.norm(v)
        if lu<1e-9 or lv<1e-9: continue
        u/=lu; v/=lv; ang=math.acos(np.clip(u@v,-1,1))
        if r[i]<=0 or math.degrees(math.pi-ang)<minang: out.append(b); continue
        t=min(r[i]/math.tan(ang/2),.48*lu,.48*lv)
        p0=b+u*t; p1=b+v*t
        for k in range(n+1):
            s=k/n; out.append((1-s)**2*p0+2*s*(1-s)*b+s*s*p1)
    return np.array(out)

def corners_first(P,closed=True): return P
def area2(P): x,y=P[:,0],P[:,1]; return .5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)

def _chunks(P,c=192):
    """spatially coherent blocks of points"""
    n=len(P); 
    if n<=c: return [np.arange(n)]
    lo=P.min(0); ext=P.max(0)-lo+1e-9; k=max(1,int(math.sqrt(n/c)*1.0)); m=ext.max()/k; q=((P-lo)/m).astype(int); key=q[:,0]*100003+q[:,1]; o=np.argsort(key,kind='stable'); return np.split(o,np.flatnonzero(np.diff(key[o]))+1)
def pip(P,poly):
    P=np.asarray(P,float); a=poly; b=np.roll(poly,-1,0); ins=np.zeros(len(P),bool)
    if not len(P): return ins
    for I in _chunks(P):
        p=P[I]; y=p[:,1]; k=(np.minimum(a[:,1],b[:,1])<=y.max())&(np.maximum(a[:,1],b[:,1])>=y.min())&(np.maximum(a[:,0],b[:,0])>=p[:,0].min()); A,B=a[k],b[k]
        if not len(A): continue
        yy=y[:,None]; c=(A[:,1]>yy)!=(B[:,1]>yy); d=B[:,1]-A[:,1]; x=(B[:,0]-A[:,0])*(yy-A[:,1])/np.where(d==0,1e-30,d)+A[:,0]; ins[I]=(c&(p[:,:1]<x)).sum(1)%2==1
    return ins
def pdist(P,poly,closed=True):
    P=np.asarray(P,float); a=poly if closed else poly[:-1]; b=np.roll(poly,-1,0) if closed else poly[1:]; out=np.full(len(P),1e9)
    if not len(P) or not len(a): return out
    mid=(a+b)/2; hl=np.linalg.norm(b-a,axis=1)/2
    for I in _chunks(P):
        p=P[I]; c=(p.min(0)+p.max(0))/2; R=np.linalg.norm(p-c,axis=1).max(); dm=np.linalg.norm(mid-c,axis=1); k=dm-hl-R<=(dm+hl).min()+R; A=a[k]; d=b[k]-A
        q=p[:,None]-A; t=np.clip((q*d).sum(-1)/np.maximum((d*d).sum(-1),1e-18),0,1); e=q-t[...,None]*d; out[I]=np.sqrt((e*e).sum(-1).min(1))
    return out
def cdt(loops,interior,eps=1e-6):
    """triangulate region inside loops[0] minus loops[1:]. returns pts,tris"""
    V=[];E=[]
    for L in loops:
        o=len(V); n=len(L); V+= [tuple(p) for p in L]; E+=[(o+i,o+(i+1)%n) for i in range(n)]
    nb=len(V); V+=[tuple(p) for p in interior]
    v,e,f,ov,oe,of=mg.delaunay_2d_cdt([Vector(p) for p in V],E,[],0,eps,True)
    pts=np.array([(p.x,p.y) for p in v]); F=np.array([t for t in f if len(t)==3],int)
    c=pts[F].mean(1); k=pip(c,loops[0])
    for L in loops[1:]: k&=~pip(c,L)
    F=F[k]; T=pts[F]; A=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); F=F[np.abs(A)>1e-12]; A=A[np.abs(A)>1e-12]
    F[A<0]=F[A<0][:,::-1]
    idx=np.full(nb,-1)
    for i,o in enumerate(ov):
        for q in o:
            if q<nb: idx[q]=i
    return pts,F,idx

# ---------- mesh accumulation ----------
class Mesh:
    def __init__(s): s.V=[];s.N=[];s.F=[];s.M=[];s.UV=[];s.n=0
    def add(s,V,F,mat,N=None,UV=None):
        V=np.asarray(V,float); F=np.asarray(F,int)
        if len(F)==0: return s
        if N is None: N=vnormals(V,F)
        s.V.append(V);s.N.append(np.asarray(N,float));s.F.append(F+s.n);s.M+= [mat]*len(F)
        s.UV.append(np.asarray(UV,float) if UV is not None else np.zeros((len(V),2))); s.n+=len(V); return s
    def get(s):
        return np.vstack(s.V),np.vstack(s.N),np.vstack(s.F),s.M,np.vstack(s.UV)
    def merge(s,o,T=None):
        for V,N,UV in zip(o.V,o.N,o.UV): 
            s.V.append(V if T is None else xf(T,V)); s.N.append(N if T is None else nrm(N@np.linalg.inv(T[:3,:3])))
            s.UV.append(UV)
        fl=T is not None and np.linalg.det(T[:3,:3])<0
        for F in o.F: s.F.append((F[:,::-1] if fl else F)+s.n)
        s.M+=o.M; s.n+=o.n; return s
    def mirrored(s): 
        T=np.eye(4); T[1,1]=-1; return Mesh().merge(s,T)

def xf(T,V): return V@T[:3,:3].T+T[:3,3]
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def T_(t=(0,0,0),r=(0,0,0),s=1):
    a,b,c=[math.radians(q) for q in r]
    X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]])
    Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    M=np.eye(4); M[:3,:3]=(Z@Y@X)*np.asarray(s,float); M[:3,3]=t; return M

def vnormals(V,F):
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return nrm(N)

def autosmooth(V,F,deg=35):
    """split vertices by face angle, returns V,F,N"""
    # weld
    key=np.round(V,6); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); fn=nrm(n)
    ang=np.zeros((len(F),3))
    T=[a,b,c]
    for k in range(3):
        u=nrm(T[(k+1)%3]-T[k]); v=nrm(T[(k+2)%3]-T[k]); ang[:,k]=np.arccos(np.clip((u*v).sum(1),-1,1))
    G=inv[F]; order=np.argsort(G.ravel(),kind='stable'); gs=G.ravel()[order]
    st=np.r_[0,np.flatnonzero(np.diff(gs))+1,len(gs)]; CN=np.zeros((len(F)*3,3)); cs=math.cos(math.radians(deg))
    ff=order//3; w=ang.ravel()[order]
    for i in range(len(st)-1):
        q=ff[st[i]:st[i+1]]; f=fn[q]; D=(f@f.T)>cs
        CN[order[st[i]:st[i+1]]]=(D*w[st[i]:st[i+1]][None])@f
    return V[F].reshape(-1,3),np.arange(len(F)*3).reshape(-1,3),nrm(CN)

def quads(nu,nv,cu=False,cv=False,flip=False):
    I=np.arange(nu if cu else nu-1); J=np.arange(nv if cv else nv-1); I,J=np.meshgrid(I,J,indexing='ij'); I=I.ravel();J=J.ravel()
    a=I*nv+J; b=((I+1)%nu)*nv+J; c=((I+1)%nu)*nv+(J+1)%nv; d=I*nv+(J+1)%nv
    F=np.vstack([np.stack([a,b,c],1),np.stack([a,c,d],1)]); return F[:,::-1] if flip else F

def orient(V,F,outward_from=None):
    """flip whole mesh if signed volume negative"""
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; o=V.mean(0) if outward_from is None else np.asarray(outward_from)
    if np.einsum('ij,ij->',a-o,np.cross(b-o,c-o))<0: return F[:,::-1]
    return F

# ---------- primitives (return V,F,N) ----------
def rbox(size,r=.005,seg=3,c=(0,0,0),taper=None):
    """rounded box; analytic normals"""
    sx,sy,sz=[q/2 for q in size]; r=min(r,sx*.999,sy*.999,sz*.999); V=[];N=[];F=[];o=0
    n=2*seg+2
    ts=np.r_[-np.ones(1),np.ones(1)]
    # cube-sphere mapping per face
    a=np.linspace(-math.pi/4,math.pi/4,seg*2+1); 
    def axis(h):
        lo=[(-1,t) for t in np.linspace(-1,0,seg+1)]; hi=[(1,t) for t in np.linspace(0,1,seg+1)]
        return lo+hi
    A=axis(0)
    for ax in range(3):
        for sg in(-1,1):
            u,v=(ax+1)%3,(ax+2)%3; P=np.zeros((len(A),len(A),3)); M=np.zeros_like(P); hs=np.array([sx,sy,sz])-r
            for i,(su,tu) in enumerate(A):
                for j,(sv,tv) in enumerate(A):
                    d=np.zeros(3); d[ax]=sg; d[u]=math.tan(tu*math.pi/4); d[v]=math.tan(tv*math.pi/4); d/=np.linalg.norm(d)
                    q=np.zeros(3); q[ax]=sg*hs[ax]; q[u]=su*hs[u]; q[v]=sv*hs[v]
                    P[i,j]=q+d*r; M[i,j]=d
            f=quads(len(A),len(A),flip=sg<0); V.append(P.reshape(-1,3));N.append(M.reshape(-1,3));F.append(f+o);o+=len(A)**2
    V=np.vstack(V);N=np.vstack(N);F=np.vstack(F)
    if taper is not None:  # (tx,ty) scale of top relative to bottom
        k=(V[:,2:3]/(2*sz)+.5); V=np.hstack([V[:,:1]*(1+(taper[0]-1)*k),V[:,1:2]*(1+(taper[1]-1)*k),V[:,2:3]]); N=vnormals_soft(V,F)
    return V+np.asarray(c),F,N
def vnormals_soft(V,F):
    _,inv=np.unique(np.round(V,6),axis=0,return_inverse=True); inv=inv.ravel()
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; n=np.cross(b-a,c-a); N=np.zeros((inv.max()+1,3))
    for k in range(3): np.add.at(N,inv[F[:,k]],n)
    return nrm(N)[inv]

def frames(P,up=(0,0,1),closed=False):
    P=np.asarray(P,float)
    T=nrm(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else nrm(np.gradient(P,axis=0))
    n=np.cross(np.asarray(up,float),T[0]); 
    if np.linalg.norm(n)<1e-4: n=np.cross((1,0,0),T[0])
    n=nrm(n); A=[n]
    for i in range(1,len(P)):
        n=A[-1]-T[i]*(A[-1]@T[i]); A.append(nrm(n))
    A=np.array(A); return T,A,np.cross(T,A)

def sweep(P,prof,up=(0,0,1),closed=False,caps=True,scale=None,deg=35,fixed_up=False):
    """sweep closed 2D profile (a,b) along P. a along side vector, b along up-ish"""
    P=np.asarray(P,float); prof=np.asarray(prof,float); 
    if area2(prof)<0: prof=prof[::-1]
    T,A,B=frames(P,up,closed)
    if fixed_up: A=nrm(np.cross(np.asarray(up,float)[None],T)); B=np.cross(T,A)
    s=np.ones(len(P)) if scale is None else np.asarray(scale,float)
    if s.ndim==1: s=np.stack([s,s],1)
    V=P[:,None]+A[:,None]*(prof[None,:,:1]*s[:,None,:1])+B[:,None]*(prof[None,:,1:]*s[:,None,1:])
    n,m=len(P),len(prof); V=V.reshape(-1,3); F=quads(n,m,cu=closed,cv=True)
    if caps and not closed:
        t=np.array(mg.tessellate_polygon([[Vector((p[0],p[1],0)) for p in prof]]),int)
        if len(t):
            TT=prof[t]; ar=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]); t[ar<0]=t[ar<0][:,::-1]
            F=np.vstack([F,t[:,::-1],t+(n-1)*m])
    F=orient(V,F); return autosmooth(V,F,deg)

def circle(r,n=16,ry=None): a=np.arange(n)*2*math.pi/n; return np.stack([r*np.cos(a),(ry or r)*np.sin(a)],1)
def tube(P,r,n=12,**k): return sweep(P,circle(r,n),**k)

def lathe(prof,n=48,axis='y',deg=35,arc=(0,360)):
    """prof: (radius, axial) polyline"""
    prof=np.asarray(prof,float); full=abs(arc[1]-arc[0])>=360
    a=np.radians(np.linspace(arc[0],arc[1],n,endpoint=not full)); m=len(prof)
    c,s=np.cos(a)[:,None],np.sin(a)[:,None]; r,h=prof[:,0][None],prof[:,1][None]+0*c
    X,Z=r*c,r*s
    V=np.stack({'y':(X,h,Z),'x':(h,X,Z),'z':(X,Z,h)}[axis],-1).reshape(-1,3)
    F=quads(n,m,cu=full); a_,b_,c_=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    F=F[np.linalg.norm(np.cross(b_-a_,c_-a_),axis=1)>1e-12]; F=orient(V,F); return autosmooth(V,F,deg)

def extrude(loops,h,bevel=.001,seg=2,deg=30,back=True):
    """2D loops (outer, holes...) -> solid from z=0..h with rounded top edge. returns V,F,N"""
    if not isinstance(loops,(list,tuple)): loops=[loops]
    L=[]
    for i,l in enumerate(loops):
        l=np.asarray(l,float); a=area2(l); L.append(l if (a>0)==(i==0) else l[::-1])
    def inset(l,d):
        e=nrm(np.roll(l,-1,0)-l); n=np.stack([-e[:,1],e[:,0]],1); m=n+np.roll(n,1,0); m=nrm(m)
        k=np.clip((m*n).sum(1,keepdims=True),.45,1); return l+m*d/k
    rings=[[(l,0.),(l,h-bevel)]+[(inset(l,bevel*(1-math.cos(t))),h-bevel+bevel*math.sin(t)) for t in np.linspace(0,math.pi/2,seg+1)[1:]] for l in L]
    if bevel<=0: rings=[[(l,0.),(l,h)] for l in L]
    V=[];F=[];o=0
    for R in rings:
        n=len(R[0][0])
        for k,(l,z) in enumerate(R): V.append(np.c_[l,np.full(n,z)])
        for k in range(len(R)-1):
            i=np.arange(n); a=o+k*n+i; b=o+k*n+(i+1)%n; c=b+n; d=a+n
            F+=[np.stack([a,b,c],1),np.stack([a,c,d],1)]
        o+=n*len(R)
    top=[R[-1][0] for R in rings]; pts,f,_=cdt(top,[]); V.append(np.c_[pts,np.full(len(pts),h)]); F.append(f+o); o+=len(pts)
    if back:
        pts,f,_=cdt([R[0][0] for R in rings],[]); V.append(np.c_[pts,np.zeros(len(pts))]); F.append(f[:,::-1]+o)
    return autosmooth(np.vstack(V),np.vstack(F),deg)

def loft(secs,closed_v=True,caps=True,deg=40,closed_u=False):
    """secs: (n,m,3)"""
    S=np.asarray(secs,float); n,m,_=S.shape; V=S.reshape(-1,3); F=quads(n,m,cu=closed_u,cv=closed_v)
    if caps and closed_v and not closed_u:
        c0=len(V); V=np.vstack([V,S[0].mean(0),S[-1].mean(0)]); i=np.arange(m); j=(i+1)%m
        F=np.vstack([F,np.stack([np.full(m,c0),i,j],1),np.stack([np.full(m,c0+1),(n-1)*m+j,(n-1)*m+i],1)])
    F=orient(V,F); return autosmooth(V,F,deg)

def rrect(w,h,r,n=5):
    r=np.broadcast_to(r,(4,)); P=[]
    for k,(sx,sy) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
        cx,cy=sx*(w/2-r[k]),sy*(h/2-r[k]); a0=[-90,0,90,180][k]
        for t in np.linspace(0,90,n+1): a=math.radians(a0+t); P.append((cx+r[k]*math.cos(a),cy+r[k]*math.sin(a)))
    P=np.array(P); k=np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-7]; return P[k]
