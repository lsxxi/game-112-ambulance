"""T.C. Saglik Bakanligi livery as mask textures (R = red, G = turquoise, B = grey handle dish), every coordinate read from the reference sheet.
   python livery.py   ->  ../../textures/livery_{L,R,B,H,F}.png"""
import sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
OUT='../../textures/'
ARB,ARN='C:/Windows/Fonts/arialbd.ttf','C:/Windows/Fonts/ARIALNB.TTF'; SS=2
class Cv:
    """canvas addressed in reference pixels"""
    def __init__(s,x0,y0,x1,y1,w): s.x0,s.y0=x0,y0; s.k=w*SS/(x1-x0); s.w=w; s.h=int(round((y1-y0)*s.k/SS)); s.c=[Image.new('L',(w*SS,s.h*SS)) for _ in range(3)]
    def P(s,p): return [((a-s.x0)*s.k,(b-s.y0)*s.k) for a,b in p]
    def poly(s,ch,p,v=255): ImageDraw.Draw(s.c[ch]).polygon(s.P(p),fill=v)
    def circ(s,ch,x,y,r,v=255): (a,b),(c,d)=s.P([(x-r,y-r),(x+r,y+r)]); ImageDraw.Draw(s.c[ch]).ellipse((a,b,c,d),fill=v)
    def text(s,ch,t,x0,y0,x1,y1,font=ARB,bold=0,cap=None,mirror=False):
        """fit the capital height exactly into y0..y1 and the width into x0..x1"""
        f=ImageFont.truetype(font,600); st=int(bold); bx=f.getbbox(t,stroke_width=st); im=Image.new('L',(bx[2]-bx[0],bx[3]-bx[1])); ImageDraw.Draw(im).text((-bx[0],-bx[1]),t,fill=255,font=f,stroke_width=st)
        cb=f.getbbox(cap or 'H',stroke_width=st); ky=(y1-y0)*s.k/(cb[3]-cb[1]); w=max(1,round((x1-x0)*s.k)); h=max(1,round(im.height*ky)); im=im.resize((w,h),Image.LANCZOS)
        if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        X=round((x0-s.x0)*s.k); Y=round((y0-s.y0)*s.k-(cb[1]-bx[1])*ky); m=Image.new('L',s.c[ch].size); m.paste(im,(X,Y)); s.c[ch]=Image.fromarray(np.maximum(np.asarray(s.c[ch]),np.asarray(m)))
    def save(s,n): Image.merge('RGB',[c.resize((s.w,s.h),Image.LANCZOS) for c in s.c]).save(OUT+n+'.png'); print(n,s.w,s.h)
def logo(c,cx,cy,R,text=None,star_y=None,sq=1.):
    """ministry emblem: crescent opening upwards, star, figure with a raised arm"""
    k=R/337.; q=lambda p:[(cx+(a-387)*k,cy+(b-475)*k*sq) for a,b in p]
    big=Image.new('L',c.c[0].size); d=ImageDraw.Draw(big); e=lambda x,y,r:sum(c.P(q([(x-r,y-r),(x+r,y+r)])),()); d.ellipse(e(387,475,337),fill=255); d.ellipse(e(386.5,421,290.5),fill=0)
    c.c[0]=Image.fromarray(np.maximum(np.asarray(c.c[0]),np.asarray(big)))
    sy=125 if star_y is None else 475+(star_y-cy)/k/sq; S=[]
    for i in range(10): r=90 if i%2==0 else 37; a=np.pi/2+i*np.pi/5; S.append((386+r*np.cos(a),sy+r*np.sin(a)))
    c.poly(0,q(S))
    from numpy import array
    body=[(438,183),(470,232),(486,310),(488,400),(470,490),(440,560),(395,622),(338,680),(366,632),(385,588),(392,540),(385,490),(366,452),(342,434),(318,430),(283,442),(300,419),(325,402),(355,397),(385,408),(410,424),(430,427),(446,405),(456,368),(459,320),(453,255)]
    B=np.array(body,float); n=len(B); o=[]
    for i in range(n):                                              # Catmull-Rom, sharp at the three tips
        p0,p1,p2,p3=B[i-1],B[i],B[(i+1)%n],B[(i+2)%n]
        if i in(0,7,15): p0=p1
        if (i+1)%n in(0,7,15): p3=p2
        for t in np.linspace(0,1,8,endpoint=False): o.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    c.poly(1,q(o)); a=np.linspace(0,2*np.pi,60); c.poly(1,q([(392+43*np.cos(t)+(9*np.exp(-((t-1.0)/.5)**2)),361+43*np.sin(t)+(9*np.exp(-((t-1.1)/.5)**2))) for t in a]))
    if text: c.text(1,'T.C. Sağlık Bakanlığı',*text,font=ARB,cap='T')
from scipy.interpolate import PchipInterpolator as PC
KX=[142,165,200,240,270,300,340,400,500,735]
EDGE=[PC(KX,v) for v in([667.2,662,656,650,645.2,641.6,639.4,638,637,637],[680.2,675,669,663,659,656,653,651,650,650],[686.1,680,674,668,665,662,659.6,657,655,655],[691.2,686,680,673.6,670,666.6,664,662,660,660])]
def crescent(c,cx,cy,R,sgn):
    """big crescent, sgn=+1 opens to the left (left side), -1 opens to the right"""
    m=Image.new('L',c.c[0].size); d=ImageDraw.Draw(m); e=lambda x,y,r:sum(c.P([(x-r,y-r),(x+r,y+r)]),()); d.ellipse(e(cx,cy,R),fill=255); d.ellipse(e(cx-sgn*R*.2465,cy,R*.838),fill=0); c.c[0]=Image.fromarray(np.maximum(np.asarray(c.c[0]),np.asarray(m)))
def side(right):
    c=Cv(95,498,735,708,4096); x=np.linspace(142,703.6,900); mx=(lambda p:[(830-a,b) for a,b in p]) if right else (lambda p:p)
    up=[(a,EDGE[0](a)) for a in x if a>163]+[(a,EDGE[1](a)) for a in x[::-1] if a>152]; lo=[(a,EDGE[2](a)) for a in x if a>142.5]+[(a,EDGE[3](a)) for a in x[::-1] if a>145.2]
    c.poly(0,mx(up)); c.poly(0,mx(lo)); a=np.linspace(0,2*np.pi,240)
    for cx,r in((212,60.8),): c.poly(0,mx([(cx+r*np.cos(t),733.5+r*np.sin(t)) for t in a]),0)
    for hx,hy in((321.5,647),(370,647.5)): c.poly(2,mx([(hx+7.9*np.cos(t),hy+7.9*np.sin(t)) for t in a])); c.poly(0,mx([(hx+7.9*np.cos(t),hy+7.9*np.sin(t)) for t in a]),0)
    q=(lambda a,b:(830-b,830-a)) if right else (lambda a,b:(a,b))
    lx=(467,402.5) if right else (400,466.2)                      # emblem and 112 change places on the right hand side
    lc,tc=lx; X=(lambda v:830-v) if right else (lambda v:v)
    L=X(lc); tw=30.6 if right else 32.2; logo(c,L,597,20,(L-29.6,620.6,L+29.8,625.3),star_y=573); T=X(tc); c.text(0,'112',T-tw,580.4,T+tw,617,bold=14,cap='1')
    m=X(571.7 if right else 581.7); c.text(0,'T.C',m-9.2,560.3,m+9.2,571.2,bold=8); w=54.5 if right else 51.8; c.text(0,'SAĞLIK BAKANLIĞI',m-w,578.8,m+w,590.2,font=ARN,bold=6); m=m if right else 585.2; c.text(0,'112',m-27,598.0,m+27,627.0,bold=14,cap='1')
    if right: crescent(c,X(648.8),593,28.0,-1)
    else: crescent(c,660.6,593,28.4,1)
    c.save('livery_R' if right else 'livery_L')
def rear():
    c=Cv(437,140,685,388,2048); c.text(0,'AMBULANS',482.6,154.8,638.9,177.2,bold=10); logo(c,511.4,230.3,25.3,(472,261.2,548.5,267.0),star_y=202.9); c.text(0,'112',580.6,215,648.8,255.8,bold=14,cap='1')
    c.poly(0,[(430,314.5),(690,314.5),(690,333),(430,333)]); c.poly(0,[(430,339),(690,339),(690,345.6),(430,345.6)]); c.circ(0,589,316,10.2,0); c.circ(2,589,316,10.2); c.save('livery_B')
def front():
    c=Cv(100,107,300,182,2048); c.text(0,'112',125.3,139,192.4,163.2,bold=22,cap='1'); logo(c,244.4,146.4,21.2,(209.4,165.6,279.8,170.4),star_y=129.2,sq=.70); c.save('livery_F')
def hood():
    c=Cv(100,288,300,322,2048); c.text(0,'AMBULANS',121,297.2,280,313.2,bold=10,mirror=True); c.save('livery_H')
if __name__=='__main__':
    for f in(lambda:side(False),lambda:side(True),rear,front,hood): f()
