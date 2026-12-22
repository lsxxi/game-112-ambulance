"""Leaf atlas + 4 procedural trees (raw vertex buffers) + impostor pictures -> res://world"""
import numpy as np, os, math, json
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../world'); rng=np.random.default_rng(3)
SS=3; A=512*SS
def leaf(d,x,y,a,l,w,col):
    t=np.linspace(0,1,9); wd=w*np.sin(np.pi*t**.8)*(1-.25*t); c,s=math.cos(a),math.sin(a); L=[(x+c*l*q-s*k,y+s*l*q+c*k) for q,k in zip(t,wd)]; R=[(x+c*l*q+s*k,y+s*l*q-c*k) for q,k in zip(t,wd)]
    d.polygon(L+R[::-1],fill=col); d.line([(x,y),(x+c*l*.92,y+s*l*.92)],fill=tuple(int(v*1.18) if i<3 else 255 for i,v in enumerate(col)),width=max(1,SS))
def decid():
    im=Image.new('RGBA',(A,A),(62,84,30,0)); d=ImageDraw.Draw(im)
    def twig(x,y,a,l,lev):
        n=9; px,py=x,y
        for i in range(n):
            a+=rng.normal(0,.10); nx,ny=px+math.cos(a)*l/n,py+math.sin(a)*l/n; d.line([(px,py),(nx,ny)],fill=(74,58,40,255),width=int(SS*(3.2-lev))); px,py=nx,ny
            if lev<1 and i>0: 
                for sg in(-1,1): twig(px,py,a+sg*rng.uniform(.6,1.05),l*rng.uniform(.38,.55)*(1-.35*i/n),lev+1)
            for sg in(-1,1):
                if rng.random()<.92:
                    g=rng.uniform(.62,1.12); c=(int(70*g),int(98*g),int(30*g),255); leaf(d,px,py,a+sg*rng.uniform(.5,1.2),A*rng.uniform(.075,.115),A*rng.uniform(.018,.028),c)
    twig(A*.5,A*.985,-math.pi/2,A*.70,0); return im
def needle():
    im=Image.new('RGBA',(A,A),(36,56,32,0)); d=ImageDraw.Draw(im)
    def spray(x,y,a,l,lev):
        n=int(26 if lev==0 else 15); px,py=x,y
        for i in range(n):
            a+=rng.normal(0,.02); nx,ny=px+math.cos(a)*l/n,py+math.sin(a)*l/n; d.line([(px,py),(nx,ny)],fill=(66,50,34,255),width=int(SS*(3-1.4*lev))); px,py=nx,ny
            if lev==0 and i>1:
                for sg in(-1,1): spray(px,py,a+sg*rng.uniform(.75,.95),l*.42*(1-.80*i/n)+A*.02,1)
            for q in range(5):
                g=rng.uniform(.65,1.2); b=a+rng.choice([-1,1])*rng.uniform(.35,1.0); ln=A*rng.uniform(.022,.038); d.line([(px,py),(px+math.cos(b)*ln,py+math.sin(b)*ln)],fill=(int(40*g),int(66*g),int(38*g),255),width=int(SS*1.5))
    spray(A*.5,A*.985,-math.pi/2,A*.84,0); return im
cl=[decid().resize((512,512),Image.LANCZOS),needle().resize((512,512),Image.LANCZOS)]
def bleed(im):       # colour under transparent texels, so mip maps do not get dark fringes
    a=np.array(im).astype(float); al=a[...,3:]/255; rgb=a[...,:3]*al; w=al.copy()
    for k in(2,6,18): b=np.array(Image.fromarray((np.dstack([rgb,w*255])).clip(0,255).astype(np.uint8),'RGBA').filter(ImageFilter.GaussianBlur(k))).astype(float); m=(w<.05); rgb=np.where(m,b[...,:3],rgb); w=np.where(m,b[...,3:]/255,w)
    out=rgb/np.maximum(w,1e-3); return Image.fromarray(np.dstack([out.clip(0,255),a[...,3]]).astype(np.uint8),'RGBA')
cl=[bleed(c) for c in cl]; at=Image.new('RGBA',(1024,512)); at.paste(cl[0],(0,0)); at.paste(cl[1],(512,0)); at.save('leaves.png')
class B:
    def __init__(s): s.V=[];s.N=[];s.U=[];s.C=[];s.I=[];s.n=0;s.cards=[]
    def add(s,V,N,U,C,I): s.V.append(V);s.N.append(N);s.U.append(U);s.C.append(C);s.I.append(np.asarray(I)+s.n);s.n+=len(V)
def frame(d): d=d/np.linalg.norm(d); u=np.cross(d,[0,1,0] if abs(d[1])<.95 else [1,0,0]); u/=np.linalg.norm(u); return d,u,np.cross(u,d)
def tube(b,P,R,sides=7):
    P=np.array(P,float); n=len(P); T=np.gradient(P,axis=0); V=[];N=[]; 
    d,u,v=frame(T[0])
    for p,t,r in zip(P,T,R): d,u,v=frame(t); a=np.arange(sides)*2*math.pi/sides; o=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v; V.append(p+o*r);N.append(o)
    I=[]
    for i in range(n-1):
        for j in range(sides): k=(j+1)%sides; a,c,e,f=i*sides+j,i*sides+k,(i+1)*sides+j,(i+1)*sides+k; I+=[a,c,e,c,f,e]
    V=np.vstack(V); hh=V[:,1]; b.add(V,np.vstack(N),np.full((len(V),2),-1.),np.c_[np.clip(hh/12,0,1)**2*.4,np.full(len(V),.8),np.zeros(len(V)),np.zeros(len(V))],I)
def card(b,p,d,up,w,l,k,cen,ao):
    d=d/np.linalg.norm(d); s=np.cross(d,up); s/=np.linalg.norm(s)+1e-9; nn=np.cross(s,d); u0=.0 if k==0 else .5
    q=np.array([p-s*w/2,p+s*w/2,p+s*w/2+d*l,p-s*w/2+d*l]); q[2:]+=nn*(-.10*l)*1
    uv=np.array([(u0+.004,.996),(u0+.496,.996),(u0+.496,.004),(u0+.004,.004)]); N=q-cen; N/=np.linalg.norm(N,axis=1)[:,None]; N=N*.8+nn*.35*np.sign(nn[1]+1e-6); N/=np.linalg.norm(N,axis=1)[:,None]
    h=rng.random(); b.add(q,N,uv,np.array([[.25+.3*0,ao,h,1],[.25,ao,h,1],[1,ao,h,1],[1,ao,h,1]],float),[0,1,2,0,2,3]); b.cards.append((q,k,ao,h))
def deciduous(H,spread,seed):
    global rng; rng=np.random.default_rng(seed); b=B(); tr=[np.array([0,0,0.])]; d=np.array([0,1,0.])
    for i in range(8): d=d+rng.normal(0,.09,3)*[1,0,1]; d/=np.linalg.norm(d); tr.append(tr[-1]+d*H*.085)
    tube(b,tr,np.linspace(.21,.09,9)*H/9*np.r_[1.5,1.1,np.ones(7)],9); cen=np.array([0,H*.60,0]); tips=[]
    def br(p,d,l,r,lev):
        P=[p]; 
        for i in range(5): d=d+rng.normal(0,.16,3)+[0,.05,0]; d/=np.linalg.norm(d); P.append(P[-1]+d*l/5)
        if lev<2: tube(b,P[::1] if lev==0 else P[::5],np.linspace(r,r*.4,6 if lev==0 else 2),6 if lev==0 else 3)
        for i in range(2,6):
            if lev<2:
                for _ in range(2 if lev==0 else 1): e=d+rng.normal(0,.75,3); br(P[i],e/np.linalg.norm(e),l*.52,r*.45,lev+1)
            else: tips.append((P[i],d))
    for i in range(3,9):
        for j in range(3): a=rng.uniform(0,6.28); e=np.array([math.cos(a),rng.uniform(.15,.9)+.12*(i-3),math.sin(a)]); br(tr[i],e/np.linalg.norm(e),H*spread*rng.uniform(.8,1.1)*(1-.06*(i-3)),.045*H/9,0)
    rng.shuffle(tips); 
    for p,d in tips[:620]:
        o=(p-cen); rr=np.linalg.norm(o/[H*.36,H*.42,H*.36]); e=d+rng.normal(0,.55,3)+o/np.linalg.norm(o)*.5; card(b,p,e,rng.normal(size=3),H*.115,H*.13,0,cen,float(np.clip(.35+.65*rr,.35,1)*(.75+.25*np.clip(p[1]/H,0,1))))
    return b
def conifer(H,w,seed):
    global rng; rng=np.random.default_rng(seed); b=B(); tube(b,[(0,0,0),(0,H*.3,0),(.03,H*.65,.02),(0,H*.99,0)],[.020*H,.014*H,.008*H,.002*H],8); y=H*.10; k=0
    while y<H*.985:
        t=y/H; R=w*(1-t)**.82*rng.uniform(.88,1.1)+.12; n=int(6+R*3.0)
        for j in range(n):
            a=k*.7+j*2*math.pi/n+rng.normal(0,.12); dr=-.28+.75*t+rng.normal(0,.06); d=np.array([math.cos(a),dr,math.sin(a)]); p=np.array([0,y+rng.normal(0,.05),0]); sd=np.cross(d,[0,1,0]); sd/=np.linalg.norm(sd); ro=rng.choice([-1,1])*rng.uniform(.35,1.05); up=np.array([0,1,0])*math.cos(ro)+sd*math.sin(ro)
            card(b,p+d*R*.05,d,up,R*.80,R*1.08,1,np.array([0,y-R*.6,0]),float(np.clip(.55+.45*t,0,1)))
            if R>1.3: card(b,p+d*R*.42+[0,-.05,0],d+rng.normal(0,.12,3),up,R*.55,R*.66,1,np.array([0,y-R*.6,0]),float(np.clip(.60+.4*t,0,1)))
        y+=H*(.020+.013*(1-t)); k+=1
    return b
meta=[]; imp=Image.new('RGBA',(1024,512),(60,80,34,0))
for i,(b,H) in enumerate([(deciduous(9.5,.30,5),9.5),(deciduous(7.5,.36,9),7.5),(conifer(13,2.5,2),13),(conifer(10,2.2,4),10)]):
    V,N,U,C,I=np.vstack(b.V),np.vstack(b.N),np.vstack(b.U),np.vstack(b.C),np.concatenate(b.I)
    for nm,a,t in(('v',V,'<f4'),('n',N,'<f4'),('u',U,'<f4'),('c',C,'<f4'),('i',I,'<i4')): a.astype(t).tofile(f'tree{i}_{nm}.bin')
    # impostor: painter's algorithm, orthographic front view, 256x512 cell
    hw=max(np.abs(V[:,[0,2]]).max(),H*.25); top=V[:,1].max(); sx=512/(2*hw); sy=1024/top; im=Image.new('RGBA',(512,1024),(0,0,0,0)); d=ImageDraw.Draw(im)
    for S_ in b.V:
        if len(S_)>4: 
            k_=8 if len(S_)<40 else 9; r0,r1=np.ptp(S_[:k_,0])/2,np.ptp(S_[-k_:,0])/2; c0,c1=S_[:k_].mean(0),S_[-k_:].mean(0); d.polygon([((c0[0]-r0+hw)*sx,1024-c0[1]*sy),((c0[0]+r0+hw)*sx,1024-c0[1]*sy),((c1[0]+r1+hw)*sx,1024-c1[1]*sy),((c1[0]-r1+hw)*sx,1024-c1[1]*sy)],fill=(70,58,46,255))
    for q,k,ao,h in sorted(b.cards,key=lambda c:c[0][:,2].mean()):
        p=np.c_[(q[:,0]+hw)*sx,1024-q[:,1]*sy]; o,ex,ey=p[3],p[2]-p[3],p[0]-p[3]; det=ex[0]*ey[1]-ex[1]*ey[0]
        if abs(det)<30: continue
        x0,y0=np.floor(p.min(0)).astype(int)-1; x1,y1=np.ceil(p.max(0)).astype(int)+1; w,h_=x1-x0,y1-y0
        M=np.linalg.inv(np.array([[ex[0],ey[0]],[ex[1],ey[1]]])/512); off=M@(np.array([x0,y0])-o); t=cl[k].transform((w,h_),Image.AFFINE,(M[0,0],M[0,1],off[0],M[1,0],M[1,1],off[1]),Image.BILINEAR)
        a=np.array(t).astype(float); g=(.45+.55*ao)*(.88+.24*h); a[...,:3]=(a[...,:3]*g).clip(0,255); t=Image.fromarray(a.astype(np.uint8),'RGBA'); im.alpha_composite(t,(max(x0,0),max(y0,0)),(max(-x0,0),max(-y0,0)))
    imp.paste(bleed(im.resize((256,512),Image.LANCZOS)),(256*i,0)); meta.append(dict(h=float(top),w=float(2*hw),tris=len(I)//3)); print(i,meta[-1])
imp.save('impostor.png'); json.dump(meta,open('trees.json','w'))
