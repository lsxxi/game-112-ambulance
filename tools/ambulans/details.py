"""mirrors, light bars, side flashers, hinges, stars, plates, wipers, antenna, step, flaps"""
from geo import *; from surface import *; import glyphs as G; from exterior import sd,fr,rr,rr_,SIDE,FC,RC,sx,sz_,full
from wheels import star,text_mesh
ARB='C:/Windows/Fonts/arialbd.ttf'
def P1(view,p,use='WHFR'): return hit(view,[p,(p[0]+.05,p[1])],use)[0]
def on(proj,u,v,use,o=0.):
    P=surf(proj,np.array([[u,v]]),use)[0]; n=grad(P[None],use)[0]; return P+n*o,n
def build():
    O={}; part=lambda n:O.setdefault(n,Mesh())
    B=lambda M,s,c,m,r=.004,T=None,seg=2:(lambda q:M.merge(Mesh().add(*q[:2],m,q[2]),np.eye(4) if T is None else T))(rbox(s,r,seg,c))
    # ================= exterior mirrors (right) =================
    MR=part('Mirror_R'); n=48; S=[]
    zs=1.296+(1.622-1.296)*(1-np.cos(np.linspace(0,math.pi,30)))/2
    def sec(z,g=0.):
        k=(z-1.296)/.326; e=min(k,1-k)*.326; rd=lambda r:r-math.sqrt(max(r*r-max(r-e,0)**2,0))
        yi=.983+rd(.030)+.004*(1-k); yo=1.156-rd(.045)-.004*k-.006*(1-k); xf_=pchip([0,.12,.5,.85,1],[.292,.281,.279,.300,.318],k)+rd(.040); xr=.430-rd(.018); return xf_+g,xr-g,yi+g,yo-g
    for z in zs:
        xf_,xr,yi,yo=sec(z); a=np.linspace(0,2*math.pi,n,endpoint=False); ca,sa=np.cos(a),np.sin(a); L=xr-xf_
        x=np.where(ca<0,xr-.022-(L-.022)*np.abs(ca)**.80,xr-.022+.022*np.abs(ca)**.35); y=(yi+yo)/2+(yo-yi)/2*np.sign(sa)*np.abs(sa)**.50; S.append(np.c_[x,y,np.full(n,z)])
    V,F,N=loft(S,deg=60); MR.add(V,F,'black',N)
    # seam between cover and bezel
    for q in(1.325,): pass
    ring=np.array([(.398,y,z) for y,z in fillet(np.array([(.984,1.298),(1.153,1.298),(1.153,1.620),(.984,1.620)]),.034)]); 
    rim=[]
    for g,x in((.0,.424),(.002,.4345),(.007,.4365),(.011,.434),(.013,.424)): q=resample(fillet(np.array([(.986+g,1.300+g),(1.150-g,1.300+g),(1.150-g,1.618-g),(.986+g,1.618-g)]),.034-g*.6),.009,True); rim.append(q)
    m_=min(map(len,rim)); rows=[np.c_[np.full(m_,x),resample(q,1,True)[:0] if 0 else q[np.linspace(0,len(q)-1e-6,m_,endpoint=False).astype(int)]] for q,x in zip(rim,(.424,.4345,.4365,.434,.424))]
    V,F,N=loft(np.stack(rows,1).transpose(0,1,2) if 0 else np.array(rows),caps=False,deg=50); MR.add(V,F,'black',N); MR.add(V,F[:,::-1],'black',-N)
    TX=lambda x:np.array([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])
    for z0,z1,mt in((1.408,1.603,'mirror'),(1.315,1.398,'mirror')):
        V,F,N=extrude(resample(fillet(np.array([(1.001,z0),(1.136,z0),(1.136,z1),(1.001,z1)]),.016),.008,True),.003,.0008,1); MR.merge(Mesh().add(V,F,mt,N),TX(.4295))
    B(MR,(.004,.150,.010),(.4300,1.068,1.403),'black',.001)
    # indicator window on the outer lower edge
    st=[]
    for k in np.linspace(0,1,14):
        z=1.324+.112*k; xf_,xr,yi,yo=sec(z); st.append((xr-.058+.012*k,yo-.0045+.0,z))
    lens=Mesh(); V,F,N=sweep(np.array(st),rrect(.016,.036,.006,3),up=(1,0,0),fixed_up=True,scale=np.c_[np.ones(14),np.linspace(1.,.62,14)]); lens.add(V,F,'lens',N); O['MirLens_R']=lens
    V,F,N=sweep(np.array(st)[1:-1]-[0,.003,0],rrect(.010,.022,.004,2),up=(1,0,0),fixed_up=True,scale=np.c_[np.ones(12),np.linspace(1.,.62,12)]); O['L_IndMirror_R']=Mesh().add(V,F,'ind',N)
    # arm
    arm=[]
    for t,(x,y,z,l,h) in zip(range(7),[(.118,.900,1.360,.150,.150),(.128,.918,1.362,.150,.142),(.160,.938,1.366,.142,.126),(.215,.958,1.370,.130,.115),(.275,.980,1.372,.120,.108),(.320,1.005,1.373,.110,.104),(.345,1.030,1.373,.10,.10)]):
        q=rrect(l,h,min(h*.4,.030),4); arm.append(np.c_[x+q[:,0]*.92,np.full(len(q),y)-q[:,0]*.10,z+q[:,1]+q[:,0]*.18])
    V,F,N=loft(arm,deg=50); MR.add(V,F,'black',N)
    # ================= light bars =================
    LB=part('Lightbars'); LL=part('Bar_Lens')
    for k,xc in enumerate((1.61,4.36)):
        zr=float(Hc(np.array([xc]),np.array([.0]))[0]); z0=zr+.020; hw=.17; 
        for s in(1,-1):
            yy=.505*s; zf=float(Hc(np.array([xc]),np.array([abs(yy)]))[0])
            for dx in(-.10,.10): V,F,N=loft([np.c_[xc+dx+q[:,0]*w,yy+q[:,1]*w,np.full(len(q),z)] for q in[rrect(.055,.070,.012,3)] for z,w in((zf-.004,1.25),(zf+.006,1.2),(zf+.014,.95),(z0+.004,.9))],deg=35); LB.add(V,F,'black',N)
        # base tray
        bs=[(-.187,0),(-.187,.012),(-.180,.018),(.180,.018),(.187,.012),(.187,0),(.170,-.006),(-.170,-.006)]
        V,F,N=sweep(np.array([(xc,y,z0) for y in np.linspace(-.640,.640,9)]),[(a,b) for a,b in bs],fixed_up=True,deg=30); LB.add(V,F,'clad',N)
        # lens section
        def prof(w,h,g=0): return fillet(np.array([(-w+g,.016+g*.4),(w-g,.016+g*.4),(w-.006-g,.040),(w-.034-g,h-g),(-w+.034+g,h-g),(-w+.006+g,.040)]),[.003,.003,.02,.022,.022,.02],n=4,minang=5)
        for y0,y1,mt,s in((-.652,-.146,'lens_blue',-1),(.146,.652,'lens_blue',1),(-.143,.143,'lens',0)):
            ys=np.linspace(y0,y1,24); end=y1 if s>0 else y0; sc=np.ones((24,2)); 
            if s: d=np.abs(ys-end); k_=np.clip(d/.055,0,1); sc=np.c_[.80+.20*np.sqrt(1-(1-k_)**2),.62+.38*np.sqrt(1-(1-k_)**2)]
            p=prof(.188,.096); V,F,N=sweep(np.array([(xc,y,z0) for y in ys]),p,fixed_up=True,scale=sc,deg=32); LL.add(V,F,mt,N)
            for y in(np.linspace(y0,y1,4)[1:-1] if s else(y0,y1)):      # joints between modules
                q=prof(.1895,.0975); V,F,N=sweep(np.array([(xc,y-.0035,z0),(xc,y+.0035,z0)]),q,fixed_up=True); LB.add(V,F,'gloss' if s else 'black',N)
            if s:
                for y in np.linspace(y0+.03,y1-.03,34):                 # vertical optic ribs moulded in the dome
                    if abs(y-end)<.05: continue
                    for dx in(-1,1): V,F,N=tube(np.array([(xc+dx*.1875,y,z0+.022),(xc+dx*.1830,y,z0+.040),(xc+dx*.1570,y,z0+.090)]),.0018,5); LL.add(V,F,mt,N)
        # inner optics
        nm='FR'[k]
        for s,sd_ in((1,'R'),(-1,'L')):
            for j,yc in enumerate((.235,.395,.545)):
                for dx in(-1,1):
                    T=G.frame((xc+dx*.138,s*yc,z0+.050),(0,-dx,0),(0,0,1.)); V,F,N=extrude(resample(rrect(.135,.050,.006,2),.02,True),.004,.001,1); LB.merge(Mesh().add(V,F,'refl_w',N),T@T_((0,0,-.006)))
                    for u in np.linspace(-.054,.054,6):
                        V,F,N=lathe([(.0088,0),(.0085,.006),(.0055,.011),(0,.0125)],12,'z'); part('L_Bcn%s%s'%('AB'[j%2],sd_)).merge(Mesh().add(V,F,'bcn',N),T@T_((u,0,-.001)))
                V,F,N=lathe([(.040,0),(.036,.020),(.012,.034),(0,.035)],20,'z',deg=20); LB.add(V+[xc,s*yc,z0+.030],F,'chrome',N)
        for dx in(-1,1):                                                # white grille lamp in the middle
            T=G.frame((xc+dx*.170,0,z0+.050),(0,-dx,0),(0,0,1.)); V,F,N=rbox((.278,.056,.004),.001,1); LB.merge(Mesh().add(V,F,'refl_w',N),T)
            for u in np.linspace(-.130,.130,27): B(LB,(.0045,.062,.008),(u,0,.005),'satin',.001,T,1)
            for u in(-.09,-.03,.03,.09): V,F,N=lathe([(.012,0),(.011,.004),(0,.006)],14,'z'); part('L_Alley'+nm).merge(Mesh().add(V,F,'rev',N),T@T_((u,0,.003)))
    # ================= side flashers (left side, reference picture 1) =================
    def flasher(x,z,name,use='W',w=.215,h=.120):
        c,nn=on(SIDE,x,z,use); up=nrm(np.array([0,0,1.])-nn*nn[2]); T=G.frame(c,np.cross(up,nn),up); m=part('Flash_'+name)
        q=resample(rrect(w,h,.020,4),.012,True)
        rows=[(1.0,-.010),(1.0,.008),(.985,.012),(.90,.0125),(.88,.010),(.87,.004)]; V,F,N=loft([np.c_[q[:,0]*(1-(1-k)*.62),q[:,1]*k,np.full(len(q),o)] for k,o in rows],caps=False,deg=35); m.merge(Mesh().add(V,F,'satin_l',N),T)
        L=Mesh(); d=resample(rrect(w*.915,h*.86,.015,4),.012,True); V,F,N=loft([np.c_[d[:,0]*k,d[:,1]*k,np.full(len(d),o)] for k,o in((1,.003),(1,.016),(.975,.022),(.93,.0255),(.5,.0275),(.02,.0278))],deg=40); L.add(V,F,'lens_blue',N)
        for u in np.linspace(-w*.40,w*.40,15): V,F,N=tube(np.array([(u,-h*.37,.0245),(u,-h*.2,.0272),(u,h*.2,.0272),(u,h*.37,.0245)]),.0016,5); L.add(V,F,'lens_blue',N)
        m.merge(L,T); V,F,N=extrude(resample(rrect(w*.88,h*.82,.012,3),.03,True),.002,.0005,1); m.merge(Mesh().add(V,F,'refl_w',N),T@T_((0,0,.003)))
        for i,u in enumerate(np.linspace(-w*.36,w*.36,6)):
            for v in(-h*.2,h*.2): V,F,N=lathe([(.0095,0),(.009,.006),(.006,.011),(0,.0125)],12,'z'); part('L_BcnS_'+name).merge(Mesh().add(V,F,'bcn',N),T@T_((u,v,.005)))
    tmp={}
    keep=O; O2={}
    for x,z,nm in((1.165,2.205,'FL'),(2.655,2.190,'SL'),(4.405,2.205,'RL'),(4.405,2.030,'RL2')): flasher(x,z,nm)
    for k in[k for k in O if k.startswith(('Flash_','L_BcnS_'))]: O[k]=O[k].mirrored()
    # ================= amber side markers in the rubbing strip (left) =================
    for x,nm in((1.283,'B'),(2.945,'M'),(4.585,'E')):
        c,nn=on(SIDE,x,.625,'WHR'); up=nrm(np.array([0,0,1.])-nn*nn[2]); T=G.frame(c+nn*.0125,np.cross(up,nn),up); m=Mesh()
        V,F,N=extrude(resample(rrect(.082,.046,.018,5),.006,True),.004,.0015,2); m.add(V,F,'black',N); V,F,N=extrude(resample(rrect(.062,.030,.012,5),.006,True),.0085,.004,3); Lm=Mesh().add(V,F,'marker',N); part('Markers').merge(m,T); part('L_Marker_L').merge(Lm,T)
    for k in('Markers','L_Marker_L'): O[k]=O[k].mirrored()
    # ================= rear door hinges =================
    for z,cut in((1.700,.822),(.640,.846)):
        for part_,y0,y1 in(('Hinges',cut+.003,cut+.082),('Door_BR_hw',cut-.034,cut-.002)):
            m=Mesh(); u0,u1=[RC.uv(surf(RC,RC.uv(np.array([[4.7,y,z]])),'WR'))[0,0] for y in(y0,y1)] if 0 else [RC.uv(rr_([(561+y*132,450-z*132),(561.05+y*132,450-z*132)]))[0,0] for y in(y0,min(y1,.935))]
            q=resample(fillet(np.array([(u0,z-.043),(u1,z-.043),(u1,z+.043),(u0,z+.043)]),.006),.008,True); OF=.034 if z<1 and part_=='Hinges' else .0095; m.merge(panel(q,RC,'chrome','WR',off=full(OF),gap=0,r=.002,depth=.016,h=.014))
            us=np.linspace(u0,u1,4)[1:-1] if part_=='Hinges' else[(u0+u1)/2]
            for u in(us[-1:] if part_=='Hinges' else us):
                for dz in(-.020,.020): c,nn=on(RC,u,z+dz,'WR',OF); V,F,N=lathe([(.0095,0),(.0095,.002),(.0075,.0055),(0,.006)],8,'z',deg=20); m.merge(Mesh().add(V,F,'black',N),G.frame(c,nrm(np.cross([0,0,1],nn)),[0,0,1]))
            if part_=='Hinges': 
                c,nn=on(RC,u0,z,'WR',.012); V,F,N=lathe([(0,-.046),(.0095,-.046),(.0095,.046),(0,.046)],18,'z'); m.add(V+c,F,'chrome',N)
            if part_=='Hinges': part('Hinges').merge(m).merge(m.mirrored())
            else: part('Door_BR_hw').merge(m); part('Door_BL_hw').merge(m.mirrored())
    # ================= rear door handle, star, plate, lamp bar =================
    hw=part('Door_BR_hw'); S=[]
    for t in np.linspace(-1,1,25):
        c,nn=on(Rear(),.188+.128*t,1.017,'WR'); b=.030*(1-abs(t)**3)+.006; k=(1-abs(t)**6)**.5*.6+.4; a=np.linspace(0,2*math.pi,20,endpoint=False)
        S.append(c+np.c_[b-.004+np.sign(np.cos(a))*np.abs(np.cos(a))**.75*.009,0*a,np.sign(np.sin(a))*np.abs(np.sin(a))**.8*.0175*k])
    V,F,N=loft(S,deg=60); hw.add(V,F,'clad',N); c,nn=on(Rear(),.10,.985,'WR'); V,F,N=lathe([(.0105,0),(.0105,.003),(.009,.0045),(0,.0045)],20,'x'); hw.add(V*[1,1,1]+c,F,'satin',N)
    c,nn=on(Rear(),.0005,1.180,'WR'); T=G.frame(c,(0,1,0),(0,0,1)); V,F,N=lathe([(.068,-.004),(.068,.006),(.064,.010),(.054,.011),(0,.011)],64,'z',deg=28); hw.merge(Mesh().add(V,F,'gloss',N),T); hw.merge(star(.058,'chrome',.07,.16),T@T_((0,0,.013)))
    def plate(T,M,w=.525,h=.112):
        V,F,N=extrude(resample(rrect(w+.014,h+.014,.008),.03,True),.007,.002,2); M.merge(Mesh().add(V,F,'black',N),T@T_((0,0,-.004))); V,F,N=extrude(resample(rrect(w,h,.006),.03,True),.0045,.0008,1); M.merge(Mesh().add(V,F,'satin',N),T)
        V,F,N=extrude(resample(rrect(w-.010,h-.010,.004),.03,True),.0050,.0004,1); M.merge(Mesh().add(V,F,'plate_k',N),T)
        V,F=text_mesh('16 LG 1817',.1,ARB); V=V-[(V[:,0].max()+V[:,0].min())/2,(V[:,1].max()+V[:,1].min())/2]; V=V*[(w*.835)/np.ptp(V[:,0]),.071/np.ptp(V[:,1])]
        V=np.c_[V,np.full(len(V),.0056)]; a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; F=np.where((np.cross(b-a,c-a)[:,2]<0)[:,None],F[:,::-1],F); M.merge(Mesh().add(V,F,'plate_w',np.tile([0,0,1.],(len(V),1))),T)
    hl=part('Door_BL_hw'); yc,zc=-.394,.562; c,nn=on(Rear(),yc,zc,'WR',.007); plate(G.frame(c,(0,1,0),nrm(np.array([0,0,1.])-nn*nn[2])),hl)
    c=hit('F',[(200,406),(200.05,406)],'WHF')[0]; plate(G.frame(c+[-.010,0,0],(0,-1,0),(0,0,1.)),part('Grille_star'))      # front plate (reference: ÖN)
    # moulded bar with the plate lamps
    S=[]
    for y in np.linspace(-.710,-.078,40):
        d=min(y+.712,-.076-y); k=min(1,d/.016)**.5; P,_=on(Rear(),y,.672,'WR'); S.append(P+np.c_[np.array([-.006,.008*k,.026*k,.031*k,.028*k,-.006]),np.zeros(6),np.array([.030,.029,.018,.000,-.024,-.026])*(.7+.3*k)])
    V,F,N=loft(S,deg=30); hl.add(V,F,'paint_d',N)
    for dy in(-.13,.13): c,_=on(Rear(),yc+dy,.648,'WR'); B(part('L_Plate'),(.016,.050,.006),tuple(c+[.012,0,-.003]),'rev',.002)
    # ================= star in the grille, badge on the bonnet =================
    c=hit('F',[(200,343.8),(200.05,343.8)],'WHF')[0]; T=G.frame(c+[-.034,0,0],(0,-1,0),(-.10,0,1.)); gs=part('Grille_star'); gs.merge(star(.103,'chrome',.062,.20),T); V,F,N=lathe([(.096,-.012),(.096,-.004),(0,-.004)],48,'z'); gs.merge(Mesh().add(V,F,'dark',N),T)
    c=hit('F',[(200,313),(200.05,313)],'WHF')[0]; nn=grad(c[None],'WHF')[0]; T=G.frame(c,(0,-1,0),nrm(np.array([-1.,0,1.])*0+np.cross(nn,(0,-1,0)))); hb=part('Hood_badge'); V,F,N=lathe([(.0245,-.002),(.0245,.002),(.022,.0035),(0,.0040)],40,'z'); hb.merge(Mesh().add(V,F,'satin',N),T); hb.merge(star(.0150,'chrome',.09,.10),T@T_((0,0,.0045)))
    # ================= third brake lamp =================
    ys=np.linspace(-.160,.160,36); S=[];S2=[]
    for y in ys:
        k=min(1,(.162-abs(y))/.022)**.55; P=hit('R',[(561+y*132,122),(561.05+y*132,122)],'WcR')[0]; nn=grad(P[None],'WcR')[0]; up=np.cross(nn,(0,1.,0)); up=up if up[2]>0 else -up
        q=np.array([(-.022*k-.001,-.004),(-.020*k,.010*k),(-.010*k,.017*k),(.010*k,.017*k),(.020*k,.010*k),(.022*k+.001,-.004)]); S.append(P+q[:,:1]*up+q[:,1:]*nn); S2.append(P+q[:,:1]*up*.7+(q[:,1:]*.55)*nn)
    V,F,N=loft(S,deg=45); part('Brake3_lens').add(V,F,'lens_red',N); V,F,N=loft(S2[2:-2],deg=45); part('L_Brake3').add(V,F,'brake3',N)
    # ================= antenna, roof vent =================
    x,y=1.30,-.50; z=float(Hc(np.array([x]),np.array([y]))[0]); an=part('Antenna'); V,F,N=loft([np.c_[x+q[:,0]*k,y+q[:,1]*k*.7,np.full(len(q),z+o)] for q in[circle(.026,20)] for k,o in((1.05,-.006),(1,.004),(.85,.012),(.45,.020),(.30,.030))],deg=45); an.add(V,F,'black',N)
    V,F,N=tube(np.array([(x,y,z+.02),(x+.012,y,z+.08),(x+.050,y,z+.36)]),.0024,8,scale=[1.6,1.,.6]); an.add(V,F,'black',N); V,F,N=lathe([(0,-.004),(.0035,-.003),(.0035,.003),(0,.004)],10,'z'); an.add(V+[x+.050,y,z+.36],F,'black',N)
    x=2.36; z=float(Hc(np.array([x]),np.array([0.]))[0]); V,F,N=lathe([(.085,-.006),(.085,.004),(.074,.008),(.070,.020),(.062,.027),(.030,.031),(0,.032)],48,'z',deg=30); part('Vent').add(V+[x,0,z],F,'white',N)
    # ================= wipers =================
    wb=lambda y:-.132+.205*y*y
    def ws(x,y): z=surf(Top(),np.array([[x,y]]),'WH')[0][2]; p=np.array([x,y,z]); return p,grad(p[None],'WH')[0]
    def wiper(py,y1,y0,name):
        m=Mesh(); b=wb(py)-.022; piv=np.array([b,py,ws(b,py)[0][2]-.018])
        pts=[ws(wb(y)+.040,y) for y in np.linspace(y0,y1,20)]; bl_=np.array([p+n*.014 for p,n in pts]); nr=pts[10][1]
        V,F,N=sweep(bl_,[(-.009,-.007),(.009,-.007),(.006,.006),(0,.016),(-.006,.006)],up=nr); m.add(V,F,'black',N)
        V,F,N=sweep(np.array([p+n*.0045 for p,n in pts]),rrect(.0035,.012,.001,1),up=nr); m.add(V,F,'dark',N)
        mid=bl_[10]+nr*.020; ar=catmull([piv+nr*.026,piv+(mid-piv)*.25+nr*.032,piv+(mid-piv)*.7+nr*.018,mid],6); V,F,N=sweep(ar,rrect(.024,.011,.004,2),up=nr,scale=np.linspace(1.15,.55,len(ar))); m.add(V,F,'black',N)
        T=G.frame(mid,nrm(np.cross(nr,bl_[11]-bl_[10])),bl_[11]-bl_[10]); V,F,N=rbox((.032,.06,.018),.005,2); m.merge(Mesh().add(V,F,'black',N),T)
        V,F,N=lathe([(.021,-.01),(.021,.026),(.016,.034),(0,.035)],22,'z'); m.merge(Mesh().add(V,F,'black',N),G.frame(piv,nrm(np.cross([0,1,0],nr)),[0,1,0])); m.piv=piv; m.axis=ws(wb(py)+.20,py)[1]; m.arm=bl_; O[name]=m
        for s in(-.0,): V,F,N=tube(np.array([piv+nr*.012+[.0,.0,0],piv+(mid-piv)*.5+nr*.012]),.0028,6); m.add(V,F,'black',N)
    wiper(-.02,.700,.060,'Wiper_1'); wiper(-.660,.030,-.610,'Wiper_2')
    # ================= rear step board =================
    sp=part('Step'); ys=np.linspace(-.80,.80,41); out=lambda y:5.128-.055*smooth(.62,.80,np.abs(y)); S=[]
    for y in ys: x1=float(out(np.array([y]))[0]); S.append([(4.905,y,.325),(4.905,y,.368),(4.92,y,.374),(x1-.012,y,.374),(x1,y,.366),(x1+.002,y,.345),(x1-.010,y,.322),(x1-.03,y,.318)])
    V,F,N=loft(np.array(S),deg=30); sp.add(V,F,'clad',N)
    for i,y in enumerate(np.linspace(-.755,.755,52)):                    # herringbone tread
        for x,s in((4.965,1),(5.045,-1)):
            if x+.03>out(np.array([y]))[0]-.012: continue
            V,F,N=rbox((.070,.0085,.006),.002,1); sp.merge(Mesh().add(V,F,'clad2',N),T_((x,y,.3755),(0,0,28*s)))
    for y in(-.52,.52): B(sp,(.36,.045,.030),(4.78,y,.335),'steel',.004); B(sp,(.03,.09,.06),(4.905,y,.345),'steel',.004)
    # ================= mud flaps =================
    mf=Mesh()
    for x,z0,z1,y0,y1 in((.500,.150,.480,.700,.945),(4.170,.150,.500,.700,.950)):
        q=resample(fillet(np.array([(y0,z0),(y1-.012,z0),(y1,z1),(y0,z1)]),.02),.03,True); V,F,N=extrude(q,.012,.003,2); mf.merge(Mesh().add(V,F,'black',N),TX(x)); 
        for z in np.linspace(z0+.06,z1-.12,5): B(mf,(.004,y1-y0-.07,.006),(x+.013,(y0+y1)/2-.004,z),'black',.0015)
    O['Flaps']=mf.merge(mf.mirrored())
    # warning beacon bases etc. mirrored parts
    for n_ in('Mirror_R','MirLens_R','L_IndMirror_R'): O[n_[:-1]+'L']=O[n_].mirrored()
    return O
