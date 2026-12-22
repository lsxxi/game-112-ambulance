"""Procedural landscape: height field, road loop, tree positions, textures -> res://world  (numpy + PIL only)"""
import numpy as np, os, json
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../world'); rng=np.random.default_rng(7)
N=513; S=2.0; HALF=(N-1)*S/2; ax=np.arange(N)*S-HALF; X,Z=np.meshgrid(ax,ax,indexing='xy')      # H[z,x]
def noise(cell,seed):
    r=np.random.default_rng(seed); g=r.normal(size=(int(2*HALF/cell)+8,)*2); return map_coordinates(g,[(Z+HALF)/cell+3,(X+HALF)/cell+3],order=3)
H=20*noise(260,1)+7*noise(120,2)+3.0*noise(52,3)+1.0*noise(21,4)+.30*noise(9,5)
rad=np.hypot(X,Z); H+=55*np.clip((rad-380)/260,0,1)**1.6                                          # hills close the horizon
# ---------------- road centre line (closed) : starts beside the plaza heading -Z
P=np.array([(31,60),(31,0),(31,-70),(48,-150),(105,-215),(190,-240),(275,-205),(318,-130),(292,-50),(330,40),(318,140),(245,205),(165,190),(110,235),(40,300),(-60,318),(-150,280),(-205,205),(-190,120),(-250,40),(-300,-50),(-270,-150),(-190,-215),(-105,-190),(-80,-110),(-120,-30),(-105,60),(-45,120),(5,118)],float)
def loop(P,n):
    out=[];K=len(P)
    for i in range(K):
        p0,p1,p2,p3=P[i-1],P[i],P[(i+1)%K],P[(i+2)%K]; t=np.linspace(0,1,n,endpoint=False)[:,None]
        out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.vstack(out)
C=loop(P,60); 
for k in range(2): C[:,k]=gaussian_filter1d(C[:,k],14,mode='wrap')
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([C,C[:1]]),axis=0),axis=1))]; n=int(L[-1]/2); s=np.linspace(0,L[-1],n,endpoint=False); C=np.c_[[np.interp(s,L,np.r_[C[:,k],C[0,k]]) for k in range(2)]].T
samp=lambda A,p:map_coordinates(A,[(p[:,1]+HALF)/S,(p[:,0]+HALF)/S],order=1,mode='nearest')
Hs=gaussian_filter(H,16); y=samp(Hs,C); d0=np.hypot(C[:,0]-31,np.clip(np.abs(C[:,1])-45,0,None)); 
y0=0.; w=np.clip(1-(d0-0)/160,0,1); w=w*w*(3-2*w); y=y*(1-w)+y0*w; y=gaussian_filter1d(y,26,mode="wrap"); w=np.clip(1-d0/45,0,1); w=w*w*(3-2*w); y=y*(1-w)+y0*w; y=gaussian_filter1d(y,12,mode="wrap")
slope=np.gradient(y)/2; print('road length %.0f m  max slope %.1f%%  height %.1f..%.1f'%(L[-1],np.abs(slope).max()*100,y.min(),y.max()))
T=np.roll(C,-1,0)-np.roll(C,1,0); T/=np.linalg.norm(T,axis=1)[:,None]; side=np.c_[-T[:,1],T[:,0]]           # right hand side for (x,z) with y up: dir x up
curv=np.gradient(np.unwrap(np.arctan2(T[:,1],T[:,0])))/2; bank=np.clip(gaussian_filter1d(curv,8,mode='wrap')*2.2,-.07,.07)   # superelevation
print('min radius %.0f m'%(1/np.abs(gaussian_filter1d(curv,3,mode='wrap')).max()))
kd=cKDTree(C); D,I=kd.query(np.c_[X.ravel(),Z.ravel()]); rel=np.c_[X.ravel(),Z.ravel()]-C[I]; lat=(rel*side[I]).sum(1); D=D.reshape(N,N); lat=lat.reshape(N,N); I=I.reshape(N,N)
yr=y[I]+np.clip(lat,-7,7)*(bank[I]); 
def blend(A,B,d,a,b): t=np.clip((d-a)/(b-a),0,1); t=t*t*(3-2*t); return B*(1-t)+A*t
H=blend(H,yr-.10-.45*np.clip((D-5.2)/2.5,0,1)*np.clip((11-D)/3,0,1),D,6.0,34.)
# plaza (flat, x -36..27, z -30..30)
pd=np.hypot(np.clip(np.abs(X+4.5)-31.5,0,None),np.clip(np.abs(Z)-30,0,None)); H=blend(H,np.full_like(H,-.06),pd,3.,26.); 
near=D<5; H=np.where(near,np.minimum(H,yr-.08),H)
H.astype('<f4').tofile('height.bin')
# normals + chunk meshes are built in Godot from this buffer
gy,gx=np.gradient(H,S); nrmy=1/np.sqrt(1+gx**2+gy**2)
# ---------------- masks: R grass density, G dirt, B forest shade, A free
f1=noise(38,11); f2=noise(14,12); slope_=1-nrmy
clear=np.minimum(D-6.5,pd-1.5); grass=np.clip(clear/3,0,1)*np.clip(1-slope_*9,0,1); dirt=np.clip(.5*f2+.25*f1-.55,0,1)*.9
trk=np.array([(-36,8),(-62,14),(-70,55),(-20,80),(60,150),(150,120),(215,60),(170,-40),(90,-60),(60,-20)],float)      # off-road track
Tk=loop(trk,40)[:-40]; td,_=cKDTree(Tk).query(np.c_[X.ravel(),Z.ravel()]); td=td.reshape(N,N)+.35*f2; tr=np.clip(1-(td-1.6)/1.4,0,1)*np.clip((D-3)/3,0,1); dirt=np.maximum(dirt,tr); grass*=1-tr
forest=np.clip(noise(95,21)*.9+.35*noise(40,22)+.10,0,1)
Image.fromarray((np.stack([grass,np.clip(dirt,0,1),forest],-1)*255).astype(np.uint8)).save('mask.png')
# ---------------- road ribbon
U=np.array([-5.0,-4.05,-3.75,-1.9,0,1.9,3.75,4.05,5.0]); dy=np.array([-.32,-.02,0,.02,.035,.02,0,-.02,-.32]); m=len(U); k=np.r_[np.arange(n),0]
V=np.zeros((n+1,m,3)); V[...,0]=C[k,None,0]+side[k,None,0]*U; V[...,2]=C[k,None,1]+side[k,None,1]*U; V[...,1]=y[k,None]+U*bank[k,None]+dy
du=np.gradient(V,axis=1); dv=np.gradient(V,axis=0); dv[0]=dv[-1]=(V[1]-V[-2])/2; nn=np.cross(du,dv); nn/=np.linalg.norm(nn,axis=2)[...,None]; nn*=np.sign(nn[...,1:2])
uv=np.zeros((n+1,m,2)); uv[...,0]=U; uv[...,1]=(np.arange(n+1)*L[-1]/n)[:,None]
a=(np.arange(n)[:,None]*m+np.arange(m-1)).ravel(); F=np.c_[a,a+1,a+m,a+1,a+m+1,a+m]
P0=V.reshape(-1,3); q=F.reshape(-1,3); fn=np.cross(P0[q[:,1]]-P0[q[:,0]],P0[q[:,2]]-P0[q[:,0]]); 
if fn[:,1].mean()>0: q=q[:,::-1]                                                   # Godot front faces are clockwise
P0.astype('<f4').tofile('road_v.bin'); nn.reshape(-1,3).astype('<f4').tofile('road_n.bin'); uv.reshape(-1,2).astype('<f4').tofile('road_uv.bin'); q.astype('<i4').tofile('road_i.bin')
np.c_[C[:,0],y,C[:,1],side[:,0],bank,side[:,1]].astype('<f4').tofile('road_c.bin')
# ---------------- trees
cand=rng.uniform(-HALF+8,HALF-8,(60000,2)); fo=samp(forest,cand); ok=(rng.random(len(cand))<np.clip(fo*1.1-.12,0.004,1)**1.3)&(samp(D,cand)>9.5)&(samp(pd,cand)>7)&(samp(td,cand)>5)&(samp(slope_,cand)<.16); cand=cand[ok]
keep=[]; cell={}
for i,p in enumerate(cand):
    c=(int(p[0]//4.6),int(p[1]//4.6))
    if any(np.hypot(*(p-cand[j]))<4.6 for dx in(-1,0,1) for dz in(-1,0,1) for j in cell.get((c[0]+dx,c[1]+dz),())): continue
    cell.setdefault(c,[]).append(i); keep.append(i)
cand=cand[keep]; con=np.clip(samp(noise(70,31),cand)*.8+.45+samp(H,cand)*.008,0,1); ty=np.where(rng.random(len(cand))<con,rng.integers(2,4,len(cand)),rng.integers(0,2,len(cand)))
np.c_[cand[:,0],samp(H,cand)-.12,cand[:,1],rng.uniform(.72,1.30,len(cand)),rng.uniform(0,6.283,len(cand)),ty].astype('<f4').tofile('trees.bin'); print('trees',len(cand))
json.dump(dict(n=N,cell=S,half=HALF,road_n=n,road_len=float(L[-1])),open('world.json','w'))
# ---------------- tileable noise texture (four independent bands)
def tile(n,lo,hi,seed):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.normal(size=(n,n))); k=np.fft.fftfreq(n)*n; kr=np.hypot(*np.meshgrid(k,k)); f*=np.where((kr>=lo)&(kr<=hi),1/np.maximum(kr,1)**1.15,0); a=np.fft.ifft2(f).real; a=a/a.std(); return np.clip(.5+a*.19,0,1)
Image.fromarray((np.stack([tile(512,2,60,41),tile(512,6,140,42),tile(512,24,250,43),tile(512,3,250,44)],-1)*255).astype(np.uint8),'RGBA').save('noise.png')
