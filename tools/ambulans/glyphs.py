"""Dacia / Duster lettering drawn as polygons (unit height, origin at left-bottom)"""
import numpy as np, math
from geo import *
def stroke(P,w,closed=False,rnd=0):
    """thick polyline with mitred joints -> polygon"""
    P=np.asarray(P,float); n=len(P); L=[];R=[]
    for i in range(n):
        a=P[i]-P[i-1] if i>0 else P[1]-P[0]; b=P[i+1]-P[i] if i<n-1 else P[-1]-P[-2]
        a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); na=np.array([-a[1],a[0]]); nb=np.array([-b[1],b[0]]); m=na+nb; m/=np.linalg.norm(m); k=1/max(m@na,.5)
        L.append(P[i]+m*w/2*k); R.append(P[i]-m*w/2*k)
    return np.array(L+R[::-1])
def arcpts(P,r,n=4): return fillet(P,r,closed=False,n=n)
W=1.06; t=.205
def duster():
    """list of (loops) per letter, wide techno letters"""
    out=[]; x=0; h=1-t; o=t/2; w=W-t; g=.235
    def add(ls,ww): 
        nonlocal x
        for l in ls: out.append([q+[x,0] for q in l])
        x+=ww+g
    outer=fillet([(0,0),(W,0),(W,1),(0,1)],[0,.32,.32,0]); inner=fillet([(t,t),(W-t,t),(W-t,1-t),(t,1-t)],[0,.14,.14,0]); add([[outer,inner[::-1]]],W)
    add([[stroke(arcpts([(o,1),(o,o),(W-o,o),(W-o,1)],.24),t)]],W)
    add([[stroke(arcpts([(W-.05,1-o),(o,1-o),(o,.5),(W-o,.5),(W-o,o),(.05,o)],.17),t)]],W)
    add([[np.array([(0,1),(0,1-t),(W/2-t/2,1-t),(W/2-t/2,0),(W/2+t/2,0),(W/2+t/2,1-t),(W,1-t),(W,1)])[::-1]]],W)
    add([[stroke(arcpts([(W-.03,1-o),(o,1-o),(o,o),(W-.03,o)],.17),t)],[rect2(t*.8,.5-o,W-.12,.5+o)]],W)
    add([[stroke(arcpts([(o,0),(o,1-o),(W-o,1-o),(W-o,.40),(o,.40)],.17),t)],[np.array([(W*.62,.42),(W*.62+t*1.35,.42),(W,0),(W-t*1.4,0)])]],W)
    return out,x-g
def rect2(x0,y0,x1,y1): return np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def dacia():
    out=[]; t=.27; o=t/2
    # D : open left, pointed right
    out.append([stroke([(0,1-o),(1.15,1-o),(1.62,.5),(1.15,o),(0,o)],t)])
    out.append([stroke([(2.05,0),(2.80,.93),(3.55,0)],t*1.15)])
    out.append([stroke([(5.55,1-o),(4.40,1-o),(3.93,.5),(4.40,o),(5.55,o)],t)])
    out.append([rect2(6.0,0,6.27,1)])
    out.append([stroke([(6.75,0),(7.50,.93),(8.25,0)],t*1.15)])
    return out,8.3
def dclogo():
    """interlocked DC mark, width 3.4 x height 1, centred"""
    a=.36; W2=1.72; k=.50
    r=np.array([(W2,.5),(k,.5),(0.0,.05),(0.0,-.05),(k,-.5),(W2,-.5),(W2,-.5+a),(k+.22,-.5+a),(k+.22,.5-a),(W2,.5-a)])
    c=np.array([(W2,.5),(.52,.5),(.0,.02),(.0,-.02),(.52,-.5),(W2,-.5),(W2,-.14),(.62,-.14),(.62,.14),(W2,.14)])
    l=c*[-1,1]
    return [[c if area2(c)>0 else c[::-1]],[l if area2(l)>0 else l[::-1]]]
def solid(gl,h,T,mat,bevel=None,M=None):
    """extruded glyph list placed with 4x4 T"""
    M=M or Mesh()
    for loops in gl:
        V,F,N=extrude([np.asarray(q) for q in loops],1,0 if not bevel else bevel,1)
        S=np.diag([1,1,h,1.]); m=Mesh().add(V,F,mat,N); M.merge(m,T@S)
    return M
def frame(o,x,y,s=1.):
    """matrix: local x along x, y along y, z = x cross y"""
    x=nrm(np.asarray(x,float)); y=np.asarray(y,float); y=nrm(y-x*(x@y)); M=np.eye(4); M[:3,0]=x*s; M[:3,1]=y*s; M[:3,2]=np.cross(x,y); M[:3,3]=o; return M
