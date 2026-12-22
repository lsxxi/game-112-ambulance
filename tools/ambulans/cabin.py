"""driver's cab after the reference sheet ON KABIN IC MEKAN: dashboard, steering wheel, radio, climate, emergency panel, gear console, seats, belts, overhead console"""
from geo import *; from surface import *; import glyphs as G; from inner import BX,TB,LT,EX,ofs,YZ,ceil_c,XP,ZF_C,wy; from wheels import star
DY=-.405
def dashsweep(M,prof,mat,ys,deg=40,k0=.10):
    """extrude an x-z profile across the car; the points next to the glass follow the curved windscreen"""
    S=[]; q=np.asarray(prof,float)
    for y in ys: k=k0*(abs(y)/.80)**2*smooth(.26,.0,q[:,0]); S.append(np.c_[q[:,0]+k,np.full(len(q),y),q[:,1]])
    V,F,N=loft(S,deg=deg); M.add(V,F,mat,N)
def octo(w,h,c): return np.array([(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)])
def face(o,tilt=0,yaw=0):
    """frame on the dash facing the occupants: local x = car right(+y), y up, z towards the rear"""
    a=math.radians(tilt); b=math.radians(yaw); z=np.array([math.cos(a)*math.cos(b),math.sin(b),math.sin(a)]); x=nrm(np.cross([0,0,1],z)); return G.frame(o,x,np.cross(z,x))
def quad(w,h,mat): V=np.array([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0.)]); return Mesh().add(V,[(0,1,2),(0,2,3)],mat,np.tile([0,0,1.],(4,1)),[(0,0),(1,0),(1,1),(0,1)])
def text(M,s,size,T,mat='icon',h=.0004):
    from wheels import text_mesh
    V,F=text_mesh(s,size,res=2); a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=np.where((a<0)[:,None],F[:,::-1],F); V=V-[0,(V[:,1].max()+V[:,1].min())/2]; M.merge(Mesh().add(np.c_[V,np.full(len(V),h)],F,mat,np.tile([0,0,1.],(len(V),1))),T)
def cushion(M,L,W0,W1,thick,bolster,mats,nseg=32,m=41,crown=.012,split=(),zones=(.60,.60),stitch='stitch',lines=()):
    """upholstered slab. local: u along length (0..L), v across, w up"""
    us=np.linspace(0,1,nseg); vs=np.linspace(-1,1,m)
    def top(u,v):
        w=(W0+(W1-W0)*u)*(1-.13*np.clip((u-.86)/.14,0,1)**2.5-.06*np.clip((.10-u)/.10,0,1)**2); a=np.abs(v); e=np.clip((a-.88)/.12,0,1); b=bolster*np.interp(u,[0,.2,.75,1],[.55,1,.9,.25])*smooth(.50,.84,a)
        end=np.clip((u-.88)/.12,0,1); st=np.clip((.10-u)/.10,0,1); z=thick+b+crown*(1-a*a)-(thick+b)*.62*(1-np.sqrt(np.clip(1-e*e,0,1)))-thick*.75*(1-np.sqrt(np.clip(1-end**2,0,1)))-thick*.6*(1-np.sqrt(np.clip(1-st**2,0,1)))
        gr=.006*np.exp(-((a-zones[0])/.022)**2)
        for s in split: gr=gr+.006*np.exp(-((u-s)/.012)**2)*(a<zones[0]+.02)
        return w,z-gr
    P=np.zeros((nseg,m,3))
    for i,u in enumerate(us): w,z=top(u,vs); P[i]=np.c_[np.full(m,u*L),vs*w/2,z]
    V=P.reshape(-1,3); F=quads(nseg,m)
    if np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])[2]<0: F=F[:,::-1]
    N=vnormals(V,F); ci=np.tile(np.tile(np.arange(m-1),nseg-1),2); a=np.abs((vs[:-1]+vs[1:])/2)[ci]; UV=np.c_[V[:,1]*8,V[:,0]*8]; zone=np.where(a<zones[0],0,1)
    for k in range(2): M.add(V,F[zone==k],mats[k],N,UV)
    lp=np.vstack([P[:,0],P[-1,1:],P[-2::-1,-1],P[0,-2:0:-1]]); V2=np.stack([lp,lp*[1,1,.45],lp*[.985,.93,0]+[L*.0075,0,0]],1).reshape(-1,3); F2=quads(len(lp),3,cu=True); F2=orient(V2,F2); V2,F2,N2=autosmooth(V2,F2,50); M.add(V2,F2,mats[1],N2)
    if stitch:
        for s in(1,-1): q=np.array([(u*L,s*zones[0]*top(u,np.array([zones[0]]))[0]/2,top(u,np.array([zones[0]]))[1][0]+.0004) for u in np.linspace(.03,.97,34)]); V3,F3,N3=tube(q,.0009,5); M.add(V3,F3,stitch,N3)
def headrest(M,h,X,Z,mat,w0=.265,H=.20,d0=.085,rods=True):
    hr=[]
    for u in np.linspace(0,1,18): k=math.sqrt(max(0,1-max(0,(u-.84)/.16)**2)); b=math.sqrt(max(0,1-max(0,(.14-u)/.14)**2)); w=w0*(1-.16*u)*(k*.45+.55)*(b*.25+.75); d=d0*(k*.7+.3)*(b*.6+.4); q=rrect(w,d,d*.45,6); hr.append(h+X*u*H+Z*(.010*u)+q[:,:1]*np.array([[0,1,0]])+q[:,1:]*Z[None])
    V,F,N=loft(hr,deg=60); M.add(V,F,mat,N)
    if rods:
        for s in(1,-1): TB(M,[h-X*.06+[0,s*.060,0],h+X*.03+[0,s*.060,0]],.0065,'chrome',12,0)
def seat(mats=('fabric_g','fabric'),arm=0,back='trim',rec=14):
    """origin: floor point below the hip; facing -x"""
    M=Mesh(); c=Mesh(); cushion(c,.52,.52,.49,.125,.040,mats,split=(.66,)); T=T_((0,0,.300),(0,7,0))@np.array([[-1,0,0,.255],[0,1,0,0],[0,0,1,0],[0,0,0,1.]]); M.merge(c,T)
    a=math.radians(rec); X=np.array([math.sin(a),0,math.cos(a)]); Z=np.array([-math.cos(a),0,math.sin(a)]); T=np.eye(4); T[:3,0]=X; T[:3,2]=Z; T[:3,1]=np.cross(Z,X); T[:3,3]=(.265,0,.350); b=Mesh(); cushion(b,.68,.50,.44,.095,.045,mats,split=(.70,)); M.merge(b,T)
    sh=[]
    for u in np.linspace(0,1,14): w=.485-.065*u; t=.03*math.sin(math.pi*min(1,u*.9+.1))**.4; q=rrect(w,.05,.022,4); sh.append((T[:3,3]+X*(u*.665+.01)-Z*(.012+t*.3))+q[:,:1]*np.array([[0,1,0]])+q[:,1:]*Z[None])
    V,F,N=loft(sh,deg=50); M.add(V,F,back,N); headrest(M,T[:3,3]+X*.705+Z*.050,X,Z,mats[1],.27,.20)
    # base, height adjuster, recliner, rails
    BX(M,(.42,.42,.20),(.02,0,.130),'black',.025,seg=3,taper=(.92,.92)); BX(M,(.47,.46,.05),(.02,0,.265),'clad2',.012)
    for s in(1,-1): BX(M,(.54,.035,.028),(.02,s*.20,.014),'steel',.005); BX(M,(.48,.030,.075),(.03,s*.255,.300),'clad2',.014); LT(M,[(0,.016),(.036,.016),(.042,.006),(.042,0)],(.255,s*.262,.335),'clad2',28,'y',(0,0,0 if s>0 else 180)); [BX(M,(.36,.004,.008),(.02,s*.211,.09+.035*k),'dark',.002) for k in range(4)]
    s=arm or 1; TB(M,[(-.10,-s*.270,.245),(.02,-s*.278,.250),(.14,-s*.270,.245)],.011,'clad2',10,5)
    if arm:                                                              # folding arm rest on the inner side
        o=T[:3,3]+X*.235+[0,arm*.270,0]; LT(M,[(0,-.016),(.036,-.016),(.040,-.006),(.040,.016),(0,.020)],o,'clad2',26,'y'); S=[]
        for u in np.linspace(0,1,18): k=math.sqrt(max(0,1-max(0,(u-.86)/.14)**2)); q=rrect(.062*(.55+.45*k),(.066+.012*u)*(.45+.55*k),.022*(.5+.5*k),5); S.append(np.c_[np.full(len(q),o[0]+.02-.365*u),o[1]+arm*.022+q[:,0],o[2]+.022-.012*u+q[:,1]])
        V,F,N=loft(S,deg=60); M.add(V,F,mats[1],N)
    BX(M,(.045,.026,.085),(.215,(arm or 1)*.285,.420),'clad2',.008,(0,14,0)); BX(M,(.024,.022,.030),(.205,(arm or 1)*.285,.470),'red',.005,(0,14,0))
    return M
def belt(M,pts,w=.047,mat='belt',up=(1,0,0)): V,F,N=sweep(catmull(pts,8),rrect(.0026,w,.001,1),up=up); M.add(V,F,mat,N)
def coil(M,P,r,turns,rt,mat='black'):
    P=catmull(P,24); T,A,B=frames(P,(1,0,0)); s=np.linspace(0,1,turns*12); i=s*(len(P)-1); k=lambda Q:np.stack([np.interp(i,np.arange(len(P)),Q[:,j]) for j in range(3)],1); a=s*turns*2*math.pi; V,F,N=tube(k(P)+k(A)*(r*np.cos(a))[:,None]+k(B)*(r*np.sin(a))[:,None],rt,6); M.add(V,F,mat,N)
def build():
    O={}; part=lambda n:O.setdefault(n,Mesh()); D=part('Dash'); ys=np.linspace(-.835,.835,49); yp_=np.linspace(.225,.835,19); yl=np.linspace(-.835,-.205,19)
    # ---------------- main volumes ----------------
    dashsweep(D,fillet([(-.07,1.335),(-.055,1.385),(.10,1.418),(.285,1.424),(.352,1.405),(.374,1.372),(.360,1.335)],.016),'dash',ys[ys<-.590])
    TP=[(-.07,1.335),(-.055,1.385),(.10,1.418),(.285,1.424),(.352,1.405),(.374,1.372),(.360,1.335)]; dashsweep(D,fillet(TP,.016),'dash',np.linspace(-.225,.835,32)); dashsweep(D,fillet([(-.07,1.335),(-.055,1.385),(.10,1.418),(.215,1.422),(.225,1.335)],.010),'dash',np.linspace(-.600,-.215,12))
    dashsweep(D,fillet([(.18,1.345),(.352,1.345),(.392,1.285),(.412,1.215),(.405,1.165),(.18,1.165)],.018),'dash',yp_)      # padded passenger panel
    dashsweep(D,fillet([(.18,1.175),(.405,1.172),(.412,1.140),(.392,1.000),(.350,.950),(.18,.950)],.022),'dash_g',yp_)          # glove box lid
    dashsweep(D,fillet([(.18,1.345),(.350,1.345),(.372,1.28),(.368,1.145),(.18,1.145)],.016),'dash',np.linspace(-.835,-.585,9)); dashsweep(D,fillet([(.18,1.222),(.364,1.222),(.370,1.19),(.368,1.145),(.18,1.145)],.010),'dash',np.linspace(-.60,-.205,12))
    dashsweep(D,fillet([(.18,1.155),(.375,1.152),(.380,1.115),(.345,.985),(.30,.930),(.18,.930)],.022),'dash_g',yl)
    for a in((.300,1.417),(.306,1.350)): pass
    TB(D,[(.4115,y,1.169) for y in(.235,.53,.825)],.0022,'dark',6,0); TB(D,[(.4145,.250,1.150),(.399,.250,1.01)],.0016,'dark',6,0); TB(D,[(.4145,.815,1.150),(.399,.815,1.01)],.0016,'dark',6,0)
    T=face((.402,.455,1.095),-9); EX(D,[rrect(.110,.046,.010)],.006,T,'clad2',.003); EX(D,[rrect(.090,.028,.007)],.0075,T@T_((0,-.003,0)),'black',.002); LT(D,[(0,.004),(.009,.004),(.011,0)],(.404,.345,1.095),'steel',18,'x')
    # storage recess on top (passenger) and centre
    for y0,y1 in((.27,.74),): BX(D,(.12,y1-y0,.006),(.215,(y0+y1)/2,1.4235),'rubber',.003)
    for k in range(46): BX(D,(.016,.013,.004),(.028+.055*((-.69+.0307*k)/.8)**2,-.69+.0307*k,1.4115-.0015),'dark',.0015)
    for s in(1,-1): LT(D,[(0,.004),(.032,.004),(.036,.0)],(.20,s*.70,1.4215),'trim',28,'z'); [BX(D,(.050,.003,.002),(.20,s*.70+.009*k,1.4262),'dark',.0008) for k in(-2,-1,0,1,2)]
    # ---------------- vents ----------------
    def vent(c,w,h,tilt=6,yaw=0,vert=False,n=5):
        T=face(c,tilt,yaw); m=Mesh(); o=resample(rrect(w,h,.012,4),.01,True); i=resample(rrect(w-.014,h-.014,.008,4),.01,True); EX(m,[o,i[::-1]],.014,T_((0,0,0)),'black',.004,2); EX(m,[rrect(w-.014,h-.014,.008)],.002,T_((0,0,-.030)),'dark',0)
        for k in range(n): BX(m,(w-.016,.003,.024),(0,(k-(n-1)/2)*(h-.02)/n,-.006),'clad2',.001,(-12,0,0))
        for x in np.linspace(-w*.30,w*.30,4): BX(m,(.0025,h-.016,.012),(x,0,-.020),'black',.001)
        BX(m,(.016,.016,.010),(0,0,.010),'gloss',.003); BX(m,(w*.5,.010,.006),(0,-h/2-.011,.004),'black',.002); [BX(m,(.002,.008,.002),(x,-h/2-.011,.0075),'clad',.0005) for x in np.linspace(-w*.2,w*.2,7)]; D.merge(m,T)
    for s in(1,-1): BX(D,(.10,.125,.165),(.345,s*.755,1.300),'dash',.022,seg=3); vent((.3965,s*.755,1.305),.100,.105,3,-5*s)
    # ---------------- centre stack ----------------
    yc=.010; S=[]
    for z,x,w in((1.405,.345,.196),(1.396,.385,.205),(1.36,.412,.209),(1.24,.432,.211),(1.12,.438,.209),(1.075,.420,.204),(1.060,.390,.198)): S.append([(.20,yc-w,z),(x-.018,yc-w,z),(x-.004,yc-w+.006,z),(x,yc-w+.022,z),(x,yc+w-.022,z),(x-.004,yc+w-.006,z),(x-.018,yc+w,z),(.20,yc+w,z)])
    V,F,N=loft(np.array(S),deg=32); D.add(V,F,'dash',N)
    tl=-9.; X=lambda z:float(np.interp(z,[1.06,1.075,1.12,1.24,1.36,1.396],[.390,.420,.438,.432,.412,.385])); fc=lambda y,z,t=None:face((X(z),yc+y,z),4 if t is None else t)
    for s in(1,-1): vent((X(1.315)+.002,yc+s*.160,1.315),.066,.118,8,0,n=6)
    # radio
    T=fc(0,1.322,8); EX(D,[resample(rrect(.212,.074,.006),.02,True)],.012,T,'black',.003,3); O['ScreenRadio']=Mesh().merge(quad(.092,.030,'screen'),T@T_((0,.008,.0127)))
    for s in(1,-1): m=Mesh(); LT(m,[(0,.020),(.012,.020),(.0135,.018),(.0145,.004),(.016,0)],(s*.082,.010,.011),'clad2',28,'z'); BX(m,(.0015,.007,.001),(s*.082,.018,.0312),'icon',.0003); [LT(m,[(.0175,0),(.0178,.0008),(.0186,.0008),(.0188,0)],(s*.082,.010,.0121),'satin',28,'z')]; D.merge(m,T)
    for k in range(8): BX(D,(.0165,.0085,.004),(0,0,0),'clad2',.0015) if 0 else D.merge(BX(BX(Mesh(),(.0165,.0085,.005),(-.0665+.019*k,-.024,.0125),'clad2',.0015),(.006,.0012,.0006),(-.0665+.019*k,-.024,.0153),'icon',.0002),T)
    for y in(.028,.016): 
        for s in(1,-1): D.merge(BX(Mesh(),(.010,.007,.004),(s*.056,y,.0125),'clad2',.001),T)
    # slot tray with two blanks
    T=fc(0,1.262,2); m=Mesh(); EX(m,[resample(rrect(.150,.040,.006),.02,True),resample(rrect(.138,.030,.004),.02,True)[::-1]],.008,T_((0,0,0)),'clad2',.002); EX(m,[rrect(.138,.030,.004)],.0015,T_((0,0,-.012)),'dark',0); BX(m,(.132,.003,.020),(0,.0,-.002),'black',.001); D.merge(m,T)
    for s in(1,-1): D.merge(BX(BX(Mesh(),(.032,.030,.006),(s*.098,0,.002),'black',.003),(.010,.0015,.0008),(s*.098,0,.0055),'icon',.0003),T)
    # climate: three knobs
    T=fc(0,1.192,0); EX(D,[resample(rrect(.232,.072,.008),.02,True)],.005,T,'trim',.002)
    for k,x in enumerate((-.080,0,.080)):
        m=Mesh(); LT(m,[(.026,.003),(.0275,.005),(.0275,.008),(.030,.008),(.0305,.003)],(x,0,.003),'black',40,'z')
        LT(m,[(0,.026),(.017,.026),(.0195,.024),(.0215,.006),(.0225,.004),(.0225,0)],(x,0,.004),'clad2',36,'z'); BX(m,(.0022,.013,.0014),(x,.012,.0304),'icon',.0005); [BX(m,(.0025,.003,.018),(x+.0212*math.cos(a),.0212*math.sin(a),.016),'black',.0008,(0,0,math.degrees(a))) for a in np.linspace(0,2*math.pi,19)[:-1]]
        for j,a in enumerate(np.radians(np.linspace(225,-45,11))):
            c_='box_b' if k==0 and j<5 else('red' if k==0 else 'icon'); BX(m,(.0045,.0013,.0006),(x+.0325*math.cos(a),.0325*math.sin(a),.0055),c_,.0002,(0,0,math.degrees(a)))
        D.merge(m,T)
    for x in(-.040,.040):
        for y in(.017,-.017): D.merge(BX(BX(Mesh(),(.015,.011,.006),(x,y,.006),'clad2',.002),(.005,.0012,.0006),(x,y,.0093),'icon',.0002),T)
    # switch row with hazard button
    T=fc(0,1.128,-4); EX(D,[resample(rrect(.250,.030,.005),.02,True)],.004,T,'black',.0015)
    for k in range(7):
        x=-.102+.034*k; m=BX(Mesh(),(.031,.024,.008),(x,0,.005),'clad2',.002)
        if k==3: tr=np.array([(-.0085,-.006),(.0085,-.006),(0,.0085)]); EX(m,[tr,(tr*.55)[::-1]],.0008,T_((x,0,.009)),'red',0,1)
        else: BX(m,(.008,.0014,.0006),(x,-.002,.0092),'icon',.0003); BX(m,(.003,.002,.0006),(x,.005,.0092),'icon',.0003)
        D.merge(m,T)
    O['BtnHazard']=Mesh()
    # ---------------- instrument binnacle ----------------
    S=[]; zc=1.312
    for t in np.linspace(0,1,10):
        x=.18+t*.205; w=.186-.006*t; hh=.095+.022*t-.010*(1-t); q=np.array([(-w,-.105),(-w-.010,.0),(-w*.80,hh*.86),(-w*.42,hh*1.03),(w*.42,hh*1.03),(w*.80,hh*.86),(w+.010,.0),(w,-.105)]); q=fillet(q,.05,n=6,minang=1); S.append(np.c_[np.full(len(q),x)-.035*np.clip(-q[:,1]/.1,0,1)*t,DY+q[:,0],zc+q[:,1]])
    V,F,N=loft(S,deg=50,caps=False); D.add(V,F,'dash',N); q=S[-1]; r=np.c_[q[:,0],DY+(q[:,1]-DY)*.95,zc+(q[:,2]-zc)*.92]; r2=np.c_[q[:,0]-.085,DY+(q[:,1]-DY)*.89,zc+(q[:,2]-zc)*.86]
    V,F,N=loft([q,q+[.007,0,0],r+[.007,0,0],r2],caps=False,deg=50); D.add(V,F,'dash',N); V,F,N=loft([r2,r2-[.03,0,0]],caps=True); D.add(V,F,'black',N)
    T=face((.311,DY,zc+.001),10); O['ScreenCluster']=Mesh().merge(quad(.300,.1406,'cluster'),T@T_((0,0,.004)))
    for x in(-.0935,.0935): D.merge(LT(Mesh(),[(.0605,0),(.0605,.006),(.0625,.0085),(.0650,.0085),(.0665,.006),(.0665,0)],(x,-.002,.003),'satin_d',56,'z'),T)
    # light switch, left buttons
    T=face((.374,-.690,1.215),2); m=Mesh(); LT(m,[(.021,.004),(.024,.006),(.026,.004),(.027,0)],(0,0,0),'black',32,'z'); LT(m,[(0,.022),(.013,.022),(.0155,.019),(.0165,.004),(.018,0)],(0,0,.002),'clad2',28,'z'); BX(m,(.004,.026,.012),(0,0,.022),'clad2',.0015); BX(m,(.0012,.010,.0008),(0,.007,.0283),'icon',.0003); D.merge(m,T)
    for k in range(4): D.merge(BX(BX(Mesh(),(.034,.024,.008),(0,0,.004),'clad2',.002),(.010,.0014,.0006),(0,0,.0083),'icon',.0003),face((.372,-.610+.0*k,1.255-.028*k),2))
    # ---------------- column and stalks ----------------
    tl=33.; A=np.array([math.cos(math.radians(tl)),0,math.sin(math.radians(tl))]); C=np.array([.528,DY,1.196]); up=np.cross(A,[0,1,0]); p=C-A*.06; V,F,N=loft([p-A*d+q[:,:1]*np.array([[0,1.,0]])+q[:,1:]*up[None] for q,d in((rrect(.105,.105,.035,5),.0),(rrect(.118,.120,.035,5),.03),(rrect(.125,.140,.035,5),.12),(rrect(.125,.140,.035,5),.24))],deg=45); D.add(V,F,'trim',N)
    for s in(1,-1):
        b=C-A*.095+[0,s*.05,0]+up*.018; e=b+np.array([0,s*.125,0])+up*.026+A*.01; TB(D,[b,b+(e-b)*.55,e],.0085,'clad2',14,4); TB(D,[b+(e-b)*.70,e+(e-b)*.03],.0125,'black',16,0); q=b+(e-b)*.86+A*.0125; BX(D,(.003,.022,.003),q,'icon',.0008)
    LT(D,[(0,.006),(.016,.006),(.019,.002),(.019,-.01)],(.383,-.232,1.105),'black',28,'x'); BX(D,(.030,.006,.022),(.400,-.232,1.105),'black',.003); TB(D,[(.415,-.232,1.092),(.420,-.232,1.06)],.002,'steel',8,0); BX(D,(.012,.030,.045),(.420,-.232,1.035),'black',.006)
    # ---------------- steering wheel ----------------
    SW=Mesh(); a=np.linspace(0,2*math.pi,97)[:-1]; Rw=.198; P=np.c_[Rw*np.cos(a),Rw*np.sin(a),0*a]
    V,F,N=sweep(P,circle(.0165,16,.0180),up=(0,0,1),closed=True,deg=70); SW.add(V,F,'leather',N); V,F,N=sweep(P*.918+[0,0,.0065],circle(.0011,6),up=(0,0,1),closed=True); SW.add(V,F,'stitch',N)
    S=[]
    for w,z,k in((.078,-.030,1.0),(.080,-.010,1.0),(.078,.006,.98),(.070,.018,.90),(.052,.0255,.68),(.022,.029,.30)): 
        pl=fillet(np.array([(-.050,-.070),(.050,-.070),(.080,-.020),(.084,.022),(.054,.058),(-.054,.058),(-.084,.022),(-.080,-.020)])*k,.022*k,n=6); S.append(np.c_[pl,np.full(len(pl),z)])
    V,F,N=loft(S,deg=40); SW.add(V,F,'dash',N); SW.merge(star(.0285,'chrome',.065,.12),T_((0,.002,.0305)))
    for s in(1,-1):
        L=np.diag([s,1,1,1.]); m=Mesh(); sp=fillet([(.070,.040),(.188,.030),(.192,.0),(.186,-.020),(.082,-.030)],.008); EX(m,[sp],.018,T_((0,0,-.022)),'clad',.004,3); EX(m,[fillet([(.086,.030),(.158,.024),(.160,.0),(.154,-.012),(.090,-.020)],.007)],.005,T_((0,0,-.0055)),'gloss',.0015)
        for x,y in((.104,.017),(.128,.016),(.104,-.004),(.128,-.002),(.146,.008)): BX(m,(.017,.013,.004),(x,y,.0005),'clad2',.002); BX(m,(.006,.0012,.0006),(x,y,.0027),'icon',.0003); BX(m,(.0012,.006,.0006),(x,y,.0027),'icon',.0003) if y>.01 else None
        V,F,N=sweep(catmull([(.048,-.052,-.006),(.050,-.085,-.004),(.066,-.130,-.004),(.090,-.176,-.004)],6),rrect(.024,.012,.004,3),up=(0,0,1),scale=np.linspace(1.1,.85,19)); m.add(V,F,'satin',N)
        SW.merge(m,L)
    TB(SW,[(0,0,-.075),(0,0,-.02)],.048,'trim',26,0); m=Mesh().merge(SW,G.frame(C,[0,1,0],up)); m.piv=C; m.axis=A; O['Steering']=m
    # ---------------- emergency control panel with hand microphone ----------------
    T=face((.330,.030,1.462),24); EP=part('EmPanel'); B2=np.array([(-.150,-.046),(.150,-.046),(.138,.046),(-.138,.046)]); S=[np.c_[fillet(B2*k,.012,n=4),np.full(len(fillet(B2*k,.012,n=4)),z)] for k,z in((1.03,-.070),(1.03,-.012),(1.0,-.002),(.975,.003),(.94,.0045))]; V,F,N=loft(S,deg=40); EP.merge(Mesh().add(V,F,'black',N),T); BX(D,(.13,.24,.03),(.265,.030,1.425),'black',.008)
    for k in range(5):
        x=-.104+.0505*k; m=Mesh(); EX(m,[resample(rrect(.044,.058,.005),.015,True)],.009,T_((x,-.004,.003)),'red' if k==1 else 'clad2',.003,3)
        if k==1: O['BtnSiren']=Mesh().merge(m,T); m=Mesh()
        if k==0:   # beacon pictogram
            EX(m,[fillet([(-.006,-.004),(.006,-.004),(.0045,.006),(-.0045,.006)],.002)],.0006,T_((x,-.002,.0122)),'icon',0,1); BX(m,(.018,.002,.0006),(x,-.009,.0125),'icon',.0003); [BX(m,(.005,.0011,.0006),(x+.0105*math.cos(a),.002+.0105*math.sin(a),.0125),'icon',.0003,(0,0,math.degrees(a))) for a in np.radians([20,55,90,125,160])]
        if k==1: EX(m,[fillet([(-.007,-.004),(.007,-.004),(.005,.007),(-.005,.007)],.002)],.0006,T_((x,-.002,.0122)),'icon',0,1); BX(m,(.020,.0022,.0006),(x,-.009,.0125),'icon',.0003); BX(m,(.003,.012,.0006),(x,.014,.0125),'icon',.0003)
        if k==2: EX(m,[np.array([(-.009,-.003),(-.003,-.003),(.006,-.009),(.006,.009),(-.003,.003),(-.009,.003)])],.0006,T_((x,-.004,.0122)),'icon',0,1); BX(m,(.0012,.010,.0006),(x+.010,-.004,.0125),'icon',.0003); text(m,'WAIL',.0075,T_((x,.017,.0122)),'needle')
        if k==3: [BX(m,(.013,.011,.0006),(x+d,-.006,.0125),'icon',.0003) for d in(-.0075,.0075)]; [BX(m,(.010,.008,.0006),(x+d,-.006,.0128),'clad2',.0003) for d in(-.0075,.0075)]; text(m,'YELP',.0075,T_((x,.017,.0122)),'needle')
        if k==4: [BX(m,(.013,.011,.0006),(x+d,-.006,.0125),'icon',.0003) for d in(-.0075,.0075)]
        EP.merge(m,T); part('L_PanelLed').merge(BX(Mesh(),(.010,.0022,.001),(x,.0215,.0122),'icon',.0004),T)
    # microphone: body, grille slots, button, coiled lead
    Tm=face((.392,.196,1.462),12,4); m=Mesh(); S=[]
    for y,w,d in((-.060,.036,.024),(-.050,.046,.030),(-.010,.050,.034),(.020,.066,.038),(.040,.070,.038),(.052,.062,.030),(.056,.048,.020)): q=rrect(w,d,min(w,d)*.32,4); S.append(np.c_[q[:,0],np.full(len(q),y),q[:,1]])
    V,F,N=loft(S,deg=45); m.add(V,F,'black',N); [BX(m,(.044,.0028,.004),(0,.006+.0068*k,.0185),'dark',.001) for k in range(6)]; BX(m,(.012,.040,.018),(-.030,-.018,.0),'clad2',.004); BX(m,(.030,.030,.020),(0,0,-.024),'black',.004); EP.merge(m,Tm)
    coil(EP,[(.392,.196,1.400),(.440,.205,1.340),(.460,.222,1.24),(.462,.224,1.13),(.445,.215,1.075),(.425,.200,1.10)],.0088,42,.0024)
    # ---------------- gear console ----------------
    K=part('Console'); S=[]
    for z,x0,x1,w in((ZF_C,.24,.585,.215),(.64,.24,.570,.205),(.86,.24,.560,.200),(.955,.24,.545,.196),(.985,.24,.520,.190),(1.075,.24,.425,.186)): S.append([(x0,yc-w,z),(x1-.03,yc-w,z),(x1-.008,yc-w+.010,z),(x1,yc-w+.034,z),(x1,yc+w-.034,z),(x1-.008,yc+w-.010,z),(x1-.03,yc+w,z),(x0,yc+w,z)])
    V,F,N=loft(np.array(S),deg=32); K.add(V,F,'dash_g',N)
    # gear pedestal (left half) and open cubby (right half)
    yg=yc-.070; T=G.frame((.500,yg,1.020),(0,1,0),(-.80,0,.60)); m=Mesh(); EX(m,[resample(fillet(np.array([(-.082,-.062),(.082,-.062),(.074,.080),(-.074,.080)]),.018),.02,True)],.030,T_((0,0,-.028)),'dash',.010,4); fr=fillet(np.array([(-.056,-.044),(.056,-.044),(.050,.058),(-.050,.058)]),.014); EX(m,[fr,ofs(fr,-.007)[::-1]],.004,T_((0,0,.001)),'satin_d',.0015); K.merge(m,T)
    o=np.array([.505,yg,1.025]); g=nrm(np.array([.42,0,1.])); S=[]
    for t in np.linspace(0,1,15):
        w=.049*(1-t)**.8+.0135; pl=.0045*math.sin(t*22)*(1-t*.6); q=circle(1,24); sq=np.sign(q)*np.abs(q)**(.55+.45*t); S.append(o+g*(.004+.105*t)+sq[:,:1]*(w+pl)*np.array([[0,1.,0]])+sq[:,1:]*(w+pl)*nrm(np.cross(g,[0,1.,0]))[None])
    V,F,N=loft(S,deg=60); K.add(V,F,'leather',N); TB(K,[o+g*.095,o+g*.165],.0085,'chrome',16,0); S=[]
    for t in np.linspace(0,1,14): r=.0175+.0095*math.sin(math.pi*min(1,t*.72+.12))**1.2 if t<.86 else .026*math.sqrt(max(.02,1-((t-.86)/.14)**2)); q=circle(r,22,r*1.12); S.append(o+g*(.150+.105*t)+q[:,:1]*np.array([[0,1.,0]])+q[:,1:]*nrm(np.cross(g,[0,1.,0]))[None]+np.array([.012*t,0,0]))
    V,F,N=loft(S,deg=60); K.add(V,F,'leather',N); e=o+g*.2553+[.012,0,0]; K.merge(LT(Mesh(),[(0,.0015),(.012,.0012),(.014,0)],(0,0,0),'satin',24,'z'),G.frame(e,(0,1,0),np.cross(g,(0,1.,0)))); [K.merge(BX(Mesh(),(.0011,.011,.0006),(x,0,.0018),'dark',.0003),G.frame(e,(0,1,0),np.cross(g,(0,1.,0)))) for x in(-.006,0,.006)]
    T=face((.5495,yc+.105,.925),0); m=Mesh(); ou=resample(rrect(.150,.115,.014),.02,True); EX(m,[ou,ofs(ou,-.010)[::-1]],.010,T_((0,0,0)),'clad2',.003); EX(m,[rrect(.130,.095,.008)],.0012,T_((0,0,-.006)),'dark',0); BX(m,(.128,.004,.030),(0,-.012,-.002),'trim',.001); K.merge(m,T)
    LT(K,[(0,.004),(.015,.004),(.018,.001),(.018,-.01)],(.557,yc-.070,.88),'black',24,'x'); BX(K,(.02,.30,.10),(.560,yc,.72),'trim',.008)
    # hand brake beside the driver's seat
    TB(K,[(.98,-.110,.70),(.90,-.110,.76),(.80,-.110,.80),(.72,-.110,.825)],.011,'black',14,6); TB(K,[(.80,-.110,.802),(.70,-.110,.832)],.0165,'leather',16,0); LT(K,[(0,.010),(.007,.009),(.008,0)],(.690,-.110,.836),'clad2',14,'x',(0,-160,0)); BX(K,(.30,.09,.12),(.98,-.110,.66),'trim',.025,seg=3)
    # pedals
    for y,w,h,z in((DY+.075,.070,.055,.76),(DY-.045,.070,.055,.76),(DY+.185,.050,.125,.72)): BX(K,(.014,w,h),(.335,y,z),'dark',.004,(0,-30,0)); TB(K,[(.330,y,z+.02),(.24,y,z+.22)],.008,'black',10,0); [BX(K,(.005,w*.8,.004),(.343+.0058*(k-1.5),y,z-h*.3+h*.2*k),'clad2',.001,(0,-30,0)) for k in range(4)]
    BX(K,(.02,.09,.22),(.30,DY-.19,.70),'dark',.006,(0,-35,0))
    # rubber mats
    for s in(1,-1): BX(K,(.60,.48,.010),(.66,s*.415,ZF_C+.010),'rubber',.004); [BX(K,(.52,.010,.005),(.66,s*.415+.048*k,ZF_C+.017),'trim',.002) for k in range(-4,5)]; TB(K,[(.37,s*.415-.23,ZF_C+.016),(.95,s*.415-.23,ZF_C+.016),(.95,s*.415+.23,ZF_C+.016),(.37,s*.415+.23,ZF_C+.016),(.37,s*.415-.23,ZF_C+.016)],.005,'trim',8,0)
    # ---------------- seats with belts ----------------
    FS=part('Seats')
    for s in(1,-1):
        FS.merge(seat(arm=-s),T_((.860,s*.425,ZF_C)))
        yb=wy(1.29,1.80)-.012; belt(FS,[(1.285,s*yb,1.80),(1.215,s*(yb-.055),1.62),(1.155,s*.655,1.30),(1.120,s*.690,.98),(1.09,s*.715,.72)]); BX(FS,(.035,.026,.09),(1.283,s*(yb+.002),1.815),'black',.010); BX(FS,(.012,.016,.36),(1.292,s*(yb+.014),1.80),'clad2',.005); BX(FS,(.020,.050,.030),(1.150,s*.660,1.27),'satin',.004); BX(FS,(.05,.03,.10),(1.10,s*.722,.68),'black',.010)
    # ---------------- roof: header shelf, overhead console, visors, mirror ----------------
    RB=part('RoofBits'); zz=lambda x,y=0.:float(ceil_c(np.array([x]),np.array([y]))[0]); S=[]
    for x,w,d in((.66,.110,.012),(.68,.150,.032),(.74,.172,.046),(.86,.172,.050),(.96,.160,.044),(1.02,.130,.018)): q=np.array([(-w,.02),(-w*.996,-.004),(-w*.96,-d*.6),(-w*.80,-d),(w*.80,-d),(w*.96,-d*.6),(w*.996,-.004),(w,.02)]); q[[0,7],1]=.003; S.append(np.c_[np.full(8,x),q[:,0],zz(x)+q[:,1]])
    V,F,N=loft(np.array(S),deg=38); RB.add(V,F,'headl',N); zb=zz(.80)-.050; Td=G.frame((.80,0,zb),(0,1,0),(-1,0,-.05)) # local z points down
    if Td[2,2]>0: Td=G.frame((.80,0,zb),(0,-1,0),(-1,0,0))
    EX(RB,[resample(rrect(.250,.120,.018),.02,True)],.004,Td,'satin_d',.0015); [RB.merge(BX(Mesh(),(.150,.004,.004),(0,.028+.009*k,.0045),'dark',.001),Td) for k in range(4)]
    for s in(1,-1): O.setdefault('L_Dome',Mesh()).merge(BX(Mesh(),(.060,.046,.008),(s*.082,-.026,.004),'dome',.004),Td)
    for x in(-.030,0,.030): RB.merge(BX(BX(Mesh(),(.026,.040,.007),(x,-.026,.004),'clad2',.003),(.008,.0014,.0006),(x,-.022,.0078),'icon',.0003),Td)
    for s in(1,-1):
        va=math.degrees(math.atan2(zz(.785,.455)-zz(.615,.455),.17)); c=np.array([.712,s*.440,min(zz(.70,.22),zz(.70,.66))-.034]); BX(RB,(.170,.440,.022),c,'headl',.010,(0,-va,0),seg=3); TB(RB,[c+[-.075,-s*.215,.012],c+[-.075,-s*.255,.012],c+[-.075,-s*.265,.030]],.006,'headl',10,4); BX(RB,(.05,.09,.004),c+[.02,-s*.02,-.0125],'headl',.002,(0,-va,0))
        TB(RB,[(1.08,s*.60,zz(1.08,.6)),(1.075,s*.585,zz(1.08,.6)-.040),(.90,s*.585,zz(.9,.6)-.040),(.895,s*.60,zz(.9,.6))],.0095,'headl',12,6)
    c=np.array([.712,.415,min(zz(.70,.22),zz(.70,.66))-.034-.0118]); ta=math.tan(math.radians(va)); T=G.frame(c,(0,1,0),(-1,0,-ta)); T=T if T[2,2]<0 else G.frame(c,(0,-1,0),(-1,0,-ta)); RB.merge(BX(BX(BX(Mesh(),(.115,.062,.0016),(0,0,.0015),'label',.0005),(.113,.014,.0006),(0,.0235,.0026),'yellow',.0002),(.060,.003,.0006),(.022,.004,.0026),'dark',.0002),T); [RB.merge(BX(Mesh(),(.060-.008*k,.0022,.0006),(.022,-.004-.007*k,.0026),'dark',.0002),T) for k in range(3)]; RB.merge(LT(Mesh(),[(.013,0),(.013,.0008),(.016,.0008),(.016,0)],(-.032,-.006,.0023),'red',28,'z'),T)
    TB(RB,[(.565,0,1.975),(.600,0,1.945),(.628,0,1.900)],.011,'black',14,5); BX(RB,(.030,.090,.060),(.560,0,1.980),'black',.012); BX(RB,(.034,.262,.082),(.642,0,1.872),'black',.020,(0,-8,0),seg=5); m=Mesh(); EX(m,[resample(rrect(.244,.066,.016),.02,True)],.0015,face((.6595,0,1.8695),-8),'mirror',.0005); O['MirrorIn']=m
    for n_,m_ in(('Dash',.012),('RoofBits',.012),('Console',.03)): tuck(O[n_],m_)
    O={k:v for k,v in O.items() if v.n}; return O
