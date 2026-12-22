"""structure behind the skin: door frames, liners, steps, floor, partition, ceilings, underbody, engine bay, inner sides of the doors and the bonnet"""
from geo import *; from surface import *; import glyphs as G; from exterior import *
def BX(M,size,c,mat,r=.006,rot=(0,0,0),seg=2,taper=None):
    V,F,N=rbox(size,r,seg,taper=taper); M.merge(Mesh().add(V,F,mat,N),T_(c,rot)); return M
def TB(M,P,r,mat,n=12,sm=6,**k):
    P=catmull(P,sm) if sm else np.asarray(P,float); V,F,N=tube(P,r,n,**k); M.add(V,F,mat,N); return M
def LT(M,prof,c,mat,n=32,axis='y',rot=(0,0,0),deg=35,arc=(0,360)):
    V,F,N=lathe(prof,n,axis,deg,arc); M.merge(Mesh().add(V,F,mat,N),T_(c,rot)); return M
def EX(M,loops,h,T,mat,bevel=.003,seg=2):
    V,F,N=extrude(loops,h,bevel,seg); M.merge(Mesh().add(V,F,mat,N),T); return M
def down(z): return np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,z],[0,0,0,1.]])
YZ=lambda x:np.array([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])                 # local (a,b,h) -> y,z,x
def ofs(L,d):
    """offset a closed loop, d>0 = outwards"""
    L=L if area2(L)>0 else L[::-1]; e=nrm(np.roll(L,-1,0)-L); n=np.c_[e[:,1],-e[:,0]]; m=nrm(n+np.roll(n,1,0)); k=np.clip((m*n).sum(1,keepdims=True),.5,1); return resample(L+m*d/k,.02,True)
ZF_P,ZF_C,ZS=.62,.60,.40                                                          # patient floor, cab floor, step
XP=1.385                                                                          # partition
ZTOPC=2.385                                                                       # patient ceiling
def wy(x,z,d=.095): return float(W(np.array([float(x)]),np.array([float(z)]))[0])-d
def ceil_c(x,y):
    """cab headliner height"""
    y=np.abs(y); return 2.015+.085*smooth(.62,.86,x)-.030*smooth(.50,.78,y)
def ceil_p(x,y): y=np.abs(y); return ZTOPC-.085*np.clip((y-.50)/.22,0,1.2)**2-.045*smooth(4.45,4.72,x)
def sheetz(M,x0,x1,y0,y1,fz,mat,nx=30,ny=31,up=False):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny),indexing='ij'); X,Y=X.ravel(),Y.ravel(); V=np.c_[X,Y,fz(X,Y)]; F=quads(nx,ny,flip=not up); M.add(V,F,mat); return M
def door_front(): return join(SIDE,*[sd([(236,678),(235.6,660),(236,640.5)]),sd([(236,640.5),(236,616)]),sd(DF_T,True)[::-1][1:],sd(DF_R)[::-1],sd([(332,738.5),(267,738.5)]),sd(DF_LO,True)[::-1]],r=.004)
def slider(): q=sd([(350.6,738.2),(350.6,yp(ZT)),(509.6,yp(ZT)),(509.6,738.2),(350.6,738.2)],use='W'); return resample(SP_.uv(q)[:-1],.02,True)
def rear_out(): return join(RC,rr(RD_L)[::-1],rr(RD,True)[1:],mir(rr(RD,True))[1:],mir(rr(RD_L)[::-1])[1:],mir(rr(RD_C,True)[::-1]),mir(rr(RD_B)[::-1])[1:],rr(RD_B)[::-1][1:],rr(RD_C,True)[::-1],r=.004)
def panelI(outline,proj,mat,use='WHFR',**k):
    """trim panel seen from inside the car: the visible face points into the room"""
    M=panel(outline,proj,mat,use,**k); ax={'W':1,'WR':0,'WHF':2}[use]; V=np.vstack(M.V); N=np.vstack(M.N); F=np.vstack(M.F); m=N[:,ax]>.3; N[m]*=-1
    g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); w=(g*N[F].sum(1)).sum(1)<0; F[w]=F[w][:,::-1]; O_=Mesh(); O_.V=[V]; O_.N=[N]; O_.F=[F]; O_.M=M.M; O_.UV=[np.vstack(M.UV)]; O_.n=M.n; return O_
def build():
    O={}; part=lambda n:O.setdefault(n,Mesh()); side=Mesh()
    # ================= side frames with the front and the sliding door apertures =================
    s2p=lambda uv,use='W':SP_.uv(surf(SIDE,uv,use))
    A1=resample(fillet(s2p(ofs(door_front(),-.030)),.03,minang=20),.02,True); A2=resample(fillet(ofs(slider(),-.034),.06,minang=20),.02,True)
    rg=[(263,744),(259.5,718.2),(251.6,702.5),(238,689.5),(228,680),(228,640),(230,612),(246,587),(260,572),(279,557),(300,551),(320,548.5),(341,547.5),(345,530),(348,519),(517,519),(517,744),(262,744)]
    RG=resample(SP_.uv(sd(rg,use='W'))[:-1],.02,True)
    side.merge(panel(RG,SP_,'paint','W',holes=[A1,A2],off=full(-.032),h=.05,gap=0,depth=.02,r=.004,hole_depth=.030))
    for A in(A1,A2): P=surf(SP_,A,'W'); P=P+grad(P,'W')*-.028; V,F,N=sweep(P,circle(.0075,8),closed=True); side.add(V,F,'dark',N)
    cabI=resample(SP_.uv(sd([(263,744),(259.5,718.2),(251.6,702.5),(238,689.5),(228,680),(228,640),(230,612),(246,587),(260,572),(279,557),(300,551),(320,548.5),(346,547.5),(346,744),(262,744)],use='W'))[:-1],.02,True)
    side.merge(panelI(cabI,SP_,'trim','W',holes=[A1],off=full(-.098),h=.05,gap=-.001,depth=.001,r=.0005,hole_depth=-.040))
    arc=[(594-50*math.cos(a),733-50*math.sin(a)) for a in np.linspace(.12,math.pi-.12,25)]; pI=resample(SP_.uv(sd([(347,744),(347,519),(692,519),(692,716),(646,724)]+arc[::-1]+[(530,727),(520,744),(347,744)],use='W'))[:-1],.03,True)
    side.merge(panelI(pI,SP_,'abs','W',holes=[A2],off=full(-.098),h=.06,gap=-.001,depth=.001,r=.0005,hole_depth=-.040))
    for x,z0,z1 in((1.335,1.05,1.75),(2.80,.95,1.5)):                             # grab handles beside the sliding door
        y=wy(x,1.3)-.004; TB(side,[(x,y,z0),(x,y-.040,z0+.03),(x,y-.045,(z0+z1)/2),(x,y-.040,z1-.03),(x,y,z1)],.0105,'black',12,6)
    # wheel arches
    for x,yi,r,z1,mt in((0,.52,.470,.90,'dark'),(WB,.62,.455,.86,'dark')):
        V,F,N=lathe([(r+.004,.925),(r,.86),(r-.004,yi+.03),(r-.03,yi),(.02,yi)],44,'y',arc=(-8,188)); side.add(V+[x,0,.375],F,mt,N)
        for dx in(-.485,.485): BX(side,(.006,.33,.56),(x+dx,.755,.60),'dark',.002)
        BX(side,(.97,.33,.006),(x,.755,z1),'dark',.002)
    BX(side,(1.03,.05,.31),(WB,.590,.74),'abs',.02,seg=3); BX(side,(1.03,.33,.03),(WB,.730,.880),'abs',.012,seg=3); [BX(side,(.03,.33,.31),(WB+a,.730,.74),'abs',.012) for a in(-.50,.50)]                          # wheel box inside the patient room
    # sill, steps
    BX(side,(2.62,.05,.17),(1.62,.875,.335),'paint',.010)
    # front step well
    BX(side,(.86,.26,.012),(.775,.785,ZS-.02),'rubber',.003); BX(side,(.86,.012,.22),(.775,.655,.49),'rubber',.003)
    for k in range(9): BX(side,(.78,.008,.005),(.775,.70+.021*k,ZS-.011),'trim',.002)
    for x in(.345,1.21): BX(side,(.012,.27,.24),(x,.785,.49),'trim',.003)
    BX(side,(.88,.030,.014),(.775,.660,ZF_C+.002),'satin',.004)
    # sliding door step well
    BX(side,(1.42,.30,.012),(2.105,.765,ZS),'rubber',.003); BX(side,(1.42,.012,.22),(2.105,.615,.51),'floor_g',.003)
    for k in range(11): BX(side,(1.34,.0085,.006),(2.105,.655+.021*k,ZS+.008),'trim',.002)
    for x in(1.392,2.820): BX(side,(.012,.30,.24),(x,.765,.50),'abs_g',.003)
    BX(side,(1.44,.036,.012),(2.105,.625,ZF_P+.004),'alu',.004); BX(side,(1.44,.016,.05),(2.105,.606,ZF_P-.02),'rail_y',.004)
    # guide rails of the sliding door : top and bottom
    BX(side,(1.52,.030,.035),(2.10,float(W(np.array([2.1]),np.array([2.36]))[0])-.075,2.352),'satin',.004); BX(side,(1.46,.035,.02),(2.10,.875,.372),'satin',.004)
    part('Struct').merge(side).merge(side.mirrored()); S=O['Struct']
    # ================= rear frame =================
    R0=rear_out(); hole=resample(fillet(ofs(R0,-.030),.03,minang=20),.02,True); out=ofs(R0,.055); lo=RC.uv(rr([(561,398),(561.1,398)]))[0,1]; out[:,1]=np.maximum(out[:,1],lo)
    S.merge(panel(out,RC,'paint','WR',holes=[hole],off=full(-.033),h=.018,gap=0,depth=.02,r=.004,hole_depth=.030)); P=surf(RC,hole,'WR'); P=P+grad(P,'WR')*-.028; V,F,N=sweep(P,circle(.0075,8),closed=True); S.add(V,F,'dark',N)
    S.merge(panelI(out,RC,'abs','WR',holes=[hole],off=full(-.100),h=.05,gap=-.001,depth=.001,r=.0005,hole_depth=-.042))
    # threshold : riser, chrome sill, latch plates
    BX(S,(.10,1.60,.17),(4.735,0,.525),'black',.012); BX(S,(.13,1.62,.016),(4.715,0,ZF_P+.006),'chrome',.005); BX(S,(.05,1.58,.010),(4.79,0,.515),'satin',.004)
    for y in(-.11,.11): BX(S,(.035,.16,.020),(4.735,y,ZF_P+.018),'black',.006); BX(S,(.02,.05,.012),(4.735,y,ZF_P+.030),'satin',.003)
    BX(S,(.06,.30,.05),(4.60,0,2.355),'black',.012); [BX(S,(.02,.09,.025),(4.615,y,2.335),'clad2',.006) for y in(-.08,.08)]
    # ================= ceilings =================
    sheetz(S,.60,XP+.01,-.80,.80,ceil_c,'headl',34,41); sheetz(S,XP-.01,4.72,-.80,.80,ceil_p,'abs',60,41)
    # header above the windscreen, A pillar trims
    ys=np.linspace(-.74,.74,41); q=np.array([(.585+.185*(y/.74)**2*.55,y,2.005-.012*(y/.74)**2) for y in ys]); V,F,N=sweep(q,rrect(.09,.045,.018),fixed_up=True); S.add(V,F,'headl',N); gl=np.array([hit('F',[(200-133.5*y,453-133.5*(1.984-.022*(y/.74)**2))]*2,'WH')[0] for y in ys]); gl=gl+grad(gl,'WH')*-.014; V,F,N=loft([[a+[.0,0,.004],b+[-.02,0,-.018],b+[-.02,0,.004],a+[.004,0,.014]] for a,b in zip(gl,q)],deg=40); S.add(V,F,'headl',N)
    # deck between the dashboard and the windscreen foot, water box under the cowl grille
    yy=np.linspace(-.80,.80,41); V,F,N=loft([[(-.012+.205*y*y,y,1.390),(-.030+.205*y*y,y,1.402),(-.094+.205*y*y,y,1.452),(-.100+.205*y*y,y,1.440),(-.016+.205*y*y,y,1.380)] for y in yy],deg=30); S.add(V,F,'trim',N)
    for s in(1,-1):
        wz=np.linspace(1.40,2.01,18); pp=[]
        for z in wz: p=hit('F',[(200-133.5*np.interp(z,[1.386,2.02],[.845,.752]),453-z*133.5)]*2,'WH')[0]; pp.append((p[0]+.050,p[1]-.045,p[2]-.012))
        V,F,N=sweep(np.array(pp)*[1,s,1],rrect(.085,.040,.016),up=(0,1,0),fixed_up=True); S.add(V,F,'headl',N)
        TB(S,[(.41,s*.735,1.62),(.445,s*.700,1.63),(.555,s*.680,1.77),(.61,s*.690,1.84),(.60,s*.715,1.85)],.0115,'trim',12,7)       # grab handle on the pillar
    # ================= floors, firewall =================
    fl=part('Floor'); BX(fl,(1.06,1.31,.03),(.86,0,ZF_C-.015),'rubber',.004)
    for k in range(24): BX(fl,(.72,.010,.005),(.80,-.62+.0539*k,ZF_C+.002),'trim',.002)
    BX(fl,(.50,.30,.010),(1.02,0,ZF_C+.003),'rubber',.004); [BX(fl,(.40,.018,.007),(1.02,-.10+.05*k,ZF_C+.009),'trim',.003) for k in range(5)]
    BX(fl,(3.36,1.23,.03),(XP+1.68,0,ZF_P-.015),'floor_g',.003); BX(fl,(1.92,.33,.03),(3.785,.76,ZF_P-.0155),'floor_g',.003); BX(fl,(1.92,.33,.03),(3.785,-.76,ZF_P-.0155),'floor_g',.003)
    fw=[(-.80,.42),(.80,.42),(.88,.80),(.84,1.22),(.70,1.30),(-.70,1.30),(-.84,1.22),(-.88,.80)]; EX(fl,[fillet(fw,.03)],.02,YZ(.14),'dark',.004,1); V,F,N=loft([[(.16,y,1.0),(.16,y,.80),(.36,y,ZF_C+.0),(.36,y,ZF_C-.03),(.15,y,.78)] for y in(-.80,.80)],deg=30); fl.add(V,F,'rubber',N)
    BX(fl,(.30,1.50,.02),(.27,0,.585),'dark',.004)
    # ================= partition with window =================
    def bulk(x,h,mat,d,M):
        zz=np.r_[np.linspace(ZF_P-.03,2.40,26)]; rt=np.array([(wy(x,z,d),z) for z in zz]); L=np.vstack([rt,(rt*[-1,1])[::-1]]); EX(M,[L,WIN[::-1]],h,YZ(x),mat,.001,1)
    WIN=resample(fillet(np.array([(-.40,1.46),(.40,1.46),(.40,1.80),(-.40,1.80)]),.045,n=6),.03,True); PT=part('Partition')
    bulk(XP-.020,.0195,'trim',.088,PT); bulk(XP,.0195,'abs',.088,PT)
    for x,h in((XP-.030,.011),(XP+.0185,.012)): EX(PT,[fillet(np.array([(-.435,1.425),(.435,1.425),(.435,1.835),(-.435,1.835)]),.06,n=6),WIN[::-1]],h,YZ(x),'black',.003,2)
    BX(PT,(.020,.016,.36),(XP,.02,1.63),'black',.003); EX(PT,[WIN],.005,YZ(XP-.003),'glass_c',.0005,1)
    for y in(-.72,.52): 
        for z in(1.05,1.45,1.95): BX(PT,(.004,.004,.36),(XP+.0205,y,z),'abs_g',.001)
    # low vent grille and round vents in the partition (patient side)
    EX(PT,[rrect(.24,.13,.008)],.008,YZ(XP+.018)@T_((.0,.86,0)),'satin_l',.002); [BX(PT,(.006,.21,.005),(XP+.028,0,.812+.0135*k),'dark',.001) for k in range(8)]
    # ================= underbody =================
    U=part('Under'); zf=.455
    V,F,N=loft([[(-.156+.205*y*y,y,1.392),(-.150+.205*y*y,y,1.300),(.150,y,1.235),(.150,y,1.228),(-.156+.205*y*y,y,1.292),(-.162+.205*y*y,y,1.392)] for y in np.linspace(-.78,.78,41)],deg=30); U.add(V,F,'black',N)
    BX(U,(4.05,1.20,.012),(2.62,0,zf),'under',.003); BX(U,(1.70,1.44,.012),(3.80,0,zf+.004),'under',.003); BX(U,(1.25,1.02,.012),(.05,0,zf-.02),'under',.003)
    for s in(1,-1):
        pth=catmull([(-.80,s*.46,.405),(-.30,s*.46,.400),(.42,s*.44,.395),(.80,s*.36,.390),(1.10,s*.34,.390),(3.05,s*.40,.390),(3.25,s*.46,.47),(3.90,s*.46,.47),(4.25,s*.44,.41),(4.72,s*.44,.41)],6); V,F,N=sweep(pth,rrect(.075,.105,.010,2),fixed_up=True,deg=30); U.add(V,F,'under',N)
        BX(U,(2.60,.08,.10),(1.78,s*.80,.335),'under',.01)
        for x in(.98,1.55,2.12,2.72): BX(U,(.06,.24,.075),(x,s*.48,.41),'under',.008); [LT(U,[(0,.006),(.012,.005),(.013,0)],(x,s*(.42+.055*k),.371),'dark',10,'z',(180,0,0)) for k in range(3)]
        for x0 in(1.02,1.60,2.17): [BX(U,(.44,.05,.010),(x0+.24,s*(.42+.06*k),zf-.010),'under',.004) for k in range(3)]
        # front suspension : wishbone, strut, shaft, tie rod
        V,F,N=sweep(catmull([(.30,s*.40,.31),(.17,s*.46,.285),(.05,s*.60,.255),(.0,s*.72,.250)],6),rrect(.095,.036,.012,2),fixed_up=True,scale=np.linspace(1.2,.65,19)); U.add(V,F,'black',N)
        V,F,N=sweep(catmull([(-.20,s*.40,.31),(-.08,s*.50,.285),(.0,s*.72,.250)],6),rrect(.06,.032,.012,2),fixed_up=True); U.add(V,F,'black',N)
        TB(U,[(.02,s*.70,.40),(.05,s*.62,.86)],.030,'black',sm=0); c=[(.035+.062*math.cos(a)+.0008*a,s*.655+.062*math.sin(a)-s*.0018*a,.56+.0078*a) for a in np.linspace(0,36,150)]; TB(U,c,.0075,'dark',8,0)
        TB(U,[(.16,s*.32,.36),(.15,s*.50,.36),(.13,s*.71,.37)],.011,'steel'); LT(U,[(.02,-.05),(.042,-.04),(.036,.0),(.028,.05),(.016,.06)],(0,s*.60,.369),'dark',20,'y'); TB(U,[(0,s*.2,.369),(0,s*.70,.369)],.016,'black',sm=0)
        # rear : leaf spring, damper, drum side
        V,F,N=sweep(catmull([(2.98,s*.56,.44),(3.30,s*.56,.33),(3.665,s*.56,.285),(4.03,s*.56,.33),(4.38,s*.56,.44)],7),rrect(.070,.016,.003,1),fixed_up=True); U.add(V,F,'black',N); V,F,N=sweep(catmull([(3.30,s*.56,.315),(3.665,s*.56,.268),(4.03,s*.56,.315)],7),rrect(.070,.014,.003,1),fixed_up=True); U.add(V,F,'black',N)
        BX(U,(.16,.085,.03),(WB,s*.56,.250),'dark',.006); [TB(U,[(WB+a,s*.56+b,.235),(WB+a,s*.56+b,.43)],.007,'steel',8,0) for a in(-.055,.055) for b in(-.04,.04)]
        BX(U,(.05,.09,.12),(2.96,s*.56,.44),'under',.008); BX(U,(.03,.08,.11),(4.40,s*.56,.44),'under',.008); TB(U,[(3.80,s*.50,.26),(3.92,s*.44,.56)],.026,'black',sm=0)
    for x in(.98,1.55,2.12,2.72,3.10,4.20,4.70): BX(U,(.06,.72,.06),(x,0,.42),'under',.008)
    for x0 in(1.02,1.60,2.17): [BX(U,(.44,.05,.010),(x0+.24,y,zf-.010),'under',.004) for y in(-.20,-.10,0,.10,.20)]
    # rear axle with differential, propeller shaft
    LT(U,[(0,-.74),(.055,-.74),(.055,-.70),(.040,-.66),(.040,-.16),(.075,-.10),(.075,.10),(.040,.16),(.040,.66),(.055,.70),(.055,.74),(0,.74)],(WB,0,.360),'black',28,'y'); V,F,N=lathe([(0,-.17),(.055,-.17),(.075,-.12),(.125,-.08),(.150,-.02),(.150,.03),(.125,.07),(.07,.105),(0,.115)],40,'x'); U.add(V+[WB,.03,.355],F,'black',N)
    for k in range(10): a=k*.628; LT(U,[(0,.012),(.010,.012),(.010,0)],(WB+.045,.03+.135*math.cos(a),.355+.135*math.sin(a)),'steel',8,'x')
    TB(U,[(.62,.03,.41),(1.86,.03,.385)],.036,'under',18,0); TB(U,[(1.92,.03,.385),(3.46,.03,.36)],.036,'under',18,0); BX(U,(.05,.30,.05),(1.89,.03,.41),'black',.01); [LT(U,[(0,-.04),(.050,-.035),(.050,.035),(0,.04)],(x,.03,z),'steel',18,'x') for x,z in((.64,.41),(1.90,.385),(3.45,.36))]
    # gearbox + sump
    LT(U,[(0,-.42),(.16,-.42),(.17,-.30),(.13,-.18),(.115,.10),(.08,.20),(0,.20)],(.38,.03,.50),'alu',28,'x'); BX(U,(.42,.34,.16),(-.22,.03,.40),'alu',.03,seg=3); BX(U,(.86,.92,.02),(-.45,0,.305),'under',.01); [BX(U,(.68,.018,.012),(-.45,-.36+.12*k,.292),'under',.004) for k in range(7)]
    BX(U,(.18,1.04,.10),(.02,0,.33),'black',.02)
    # exhaust : pipe, catalyst, silencer, tail
    TB(U,[(-.05,.30,.42),(.30,.27,.38),(.62,.24,.355),(1.02,.235,.345),(1.42,.235,.340)],.027,'rust',16,7); LT(U,[(.027,-.03),(.055,.02),(.068,.06),(.068,.26),(.055,.30),(.027,.35)],(.62,.24,.352),'steel',30,'x')
    V,F,N=sweep(np.array([(x,.25,.335) for x in(1.42,1.425,1.44,1.92,1.935,1.94)]),rrect(.24,.155,.07,6),fixed_up=True,scale=[.88,.97,1,1,.97,.88],deg=40); U.add(V,F,'alu',N); [BX(U,(.012,.248,.163),(x,.25,.335),'steel',.005) for x in(1.54,1.82)]
    TB(U,[(1.94,.28,.34),(2.20,.31,.34),(2.45,.40,.335),(2.85,.42,.335),(3.10,.45,.40),(3.40,.46,.46),(3.70,.46,.475),(3.98,.47,.44),(4.20,.60,.34),(4.40,.72,.315),(4.55,.80,.31)],.027,'alu',16,7); LT(U,[(.0275,0),(.030,.002),(.030,.06),(.027,.062),(.024,.06),(.024,0)],(4.50,.785,.311),'satin',24,'x',(0,0,22))
    # fuel tank, spare wheel carrier, ducts
    BX(U,(.86,.52,.19),(2.62,-.24,.335),'black',.05,seg=4); [BX(U,(.03,.56,.012),(x,-.24,.234),'steel',.003) for x in(2.40,2.84)]; [BX(U,(.70,.05,.010),(2.62,-.24+y,.236),'black',.004) for y in(-.14,0,.14)]
    BX(U,(.44,.24,.17),(2.02,-.26,.345),'black',.03,seg=3); LT(U,[(.02,-.10),(.20,-.10),(.335,-.085),(.355,-.02),(.340,.05),(.21,.075),(.02,.075)],(4.42-.05,0,.375),'tyre',56,'z'); LT(U,[(0,-.085),(.16,-.085),(.20,-.075),(.205,0)],(4.37,0,.375),'steel',40,'z'); BX(U,(.72,.05,.02),(4.37,0,.268),'under',.005)
    for k in range(3): TB(U,[(.40,-.30-.014*k,.385),(.90,-.28-.014*k,.375),(2.0,-.42-.014*k,.375),(3.0,-.33-.014*k,.400),(3.6,-.20-.014*k,.46)],.0045,'dark',8)
    # ================= engine bay =================
    E=part('Engine')
    for s in(1,-1):
        BX(E,(.86,.10,.12),(-.42,s*.56,.62),'paint',.02); BX(E,(.80,.014,.42),(-.40,s*.61,.80),'paint_d',.006); LT(E,[(.03,.03),(.095,.02),(.115,0),(.13,-.10)],(.04,s*.60,.93),'paint_d',32,'z'); LT(E,[(0,.052),(.020,.052),(.024,.040),(.062,.034),(.070,.02)],(.04,s*.60,.93),'black',28,'z')
        V,F,N=sweep(catmull([(-.80,s*.50,.86),(-.62,s*.655,.93),(-.36,s*.72,1.03),(-.05,s*.745,1.14)],5),rrect(.045,.018,.005,2),fixed_up=True); E.add(V,F,'paint_d',N)
    BX(E,(.10,1.08,.06),(-.80,0,.905),'black',.015); BX(E,(.05,.20,.03),(-.80,0,.945),'satin',.005); BX(E,(.05,1.00,.50),(-.76,0,.66),'black',.01); [BX(E,(.008,.96,.0035),(-.788,0,.46+.02*k),'dark',.001) for k in range(21)]
    LT(E,[(0,0),(.19,0),(.21,.012),(.215,.045),(.19,.05)],(-.735,-.14,.66),'black',40,'x'); [BX(E,(.012,.16,.035),(-.715,-.14+.10*math.cos(a),.66+.10*math.sin(a)),'black',.004,(math.degrees(a),18,0)) for a in np.linspace(0,2*math.pi,8)[:-1]]
    BX(E,(.56,.44,.36),(-.33,.02,.64),'alu',.04,seg=3); BX(E,(.60,.30,.14),(-.32,.02,.87),'alu',.03,seg=3)
    cv=fillet([(-.30,-.155),(.28,-.155),(.31,-.10),(.31,.10),(.28,.155),(-.30,.155),(-.34,.09),(-.34,-.09)],.03,n=5); EX(E,[cv],.050,T_((-.32,.02,.945)),'clad2',.016,4); [BX(E,(.50,.012,.008),(-.32,.02+d,.996),'black',.003) for d in(-.09,-.06,.06,.09)]
    from wheels import star,text_mesh
    E.merge(star(.034,'chrome',.07,.12),G.frame((-.46,.02,.999),(0,-1,0),(1,0,0))); V,F=text_mesh('CDI',.05,'C:/Windows/Fonts/arialbd.ttf'); a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=np.where((a<0)[:,None],F[:,::-1],F); E.merge(Mesh().add(np.c_[V,np.zeros(len(V))],F,'satin',np.tile([0,0,1.],(len(V),1))),G.frame((-.27,.02,.9985),(0,-1,0),(1,0,0)))
    LT(E,[(0,.024),(.026,.024),(.030,.016),(.030,0)],(-.10,.12,.985),'yellow',24,'z'); [LT(E,[(0,.055),(.013,.055),(.017,.03),(.017,0)],(-.54+.12*k,-.15,.92),'black',14,'z') for k in range(4)]; [TB(E,[(-.54+.12*k,-.15,.97),(-.54+.12*k,-.21,.965),(-.50+.10*k,-.25,.90)],.0055,'steel',8) for k in range(4)]
    # drive belt pulleys, turbo pipe, airbox
    for y,z,r in((.02,.56,.075),(.18,.70,.045),(-.15,.72,.050),(.03,.76,.040)): LT(E,[(0,.02),(r*.5,.02),(r*.55,.005),(r*.9,.005),(r,.018),(r,-.01),(0,-.01)],(-.63,y,z),'steel',28,'x',(0,0,180))
    pth=catmull([(-.12,.28,.86),(-.30,.33,.90),(-.52,.34,.88),(-.70,.30,.80)],12); V,F,N=sweep(pth,circle(.036,20),scale=1+.08*np.sin(np.arange(len(pth))*1.4)*(np.arange(len(pth))>14),deg=60); E.add(V,F,'black',N)
    BX(E,(.30,.24,.19),(-.40,.45,.87),'clad2',.025,seg=3,taper=(.9,.88)); BX(E,(.27,.21,.02),(-.40,.45,.965),'black',.008); TB(E,[(-.26,.42,.90),(-.12,.36,.93),(-.05,.24,.92),(-.08,.14,.90)],.034,'black',20)
    # battery, fluids, fuse box
    BX(E,(.26,.18,.19),(-.46,-.46,.83),'black',.010); BX(E,(.05,.05,.03),(-.36,-.42,.935),'red',.008); BX(E,(.12,.10,.003),(-.48,-.46,.927),'white',.001); BX(E,(.24,.17,.10),(-.14,-.50,.96),'clad2',.02,seg=3)
    BX(E,(.13,.12,.10),(.035,-.40,1.10),'clear_pl',.02,seg=4); LT(E,[(0,.035),(.028,.035),(.030,.03),(.030,0)],(.035,-.40,1.145),'yellow',24,'z'); BX(E,(.20,.17,.14),(-.10,.47,.96),'clear_pl',.05,seg=5); LT(E,[(0,.035),(.032,.035),(.036,.028),(.036,0)],(-.08,.47,1.02),'black',24,'z')
    TB(E,[(-.62,.48,.70),(-.62,.48,.92)],.022,'clear_pl',18,0); LT(E,[(0,.018),(.036,.016),(.040,.006),(.036,0)],(-.62,.48,.92),'box_b',28,'z')
    for p,r,m in(([(.10,.40,1.02),(-.02,.30,.98),(-.06,.18,.97),(-.02,.05,.99)],.013,'alu'),([(.12,-.12,1.02),(-.02,-.22,1.0),(-.10,-.36,1.02),(-.10,-.46,1.01)],.010,'dark'),([(-.72,-.30,.90),(-.60,-.28,.93),(-.52,-.22,.92),(-.50,-.14,.94)],.018,'black'),([(-.72,.10,.88),(-.60,.12,.95),(-.45,.22,.93),(-.30,.24,.90)],.011,'dark')): TB(E,p,r,m)
    BX(E,(.60,1.10,.03),(-.42,0,.42),'dark',.01); BX(E,(.03,1.46,.20),(.12,0,1.10),'black',.01)
    # ================= bonnet inner =================
    H=part('Hood_in'); hin=[(-.90,0),(-.885,.30),(-.83,.48),(-.70,.60),(-.45,.70),(-.12,.775),(.02,.785),(-.03,.60),(-.10,.35),(-.13,0)]; hp=np.array(hin); hp=np.vstack([hp,(hp*[1,-1])[::-1][1:-1]]); hp=hp if area2(hp)>0 else hp[::-1]
    pad=np.array([(-.74,0),(-.73,.30),(-.62,.46),(-.40,.56),(-.16,.62),(-.12,.55),(-.19,.30),(-.21,0)]); pad=np.vstack([pad,(pad*[1,-1])[::-1][1:-1]]); pad=pad if area2(pad)>0 else pad[::-1]; pdR=resample(fillet(pad,.05,n=6),.025,True); HT=Top()
    def hoff(P): d=pdist(P[:,:2],pdR); ins=pip(P[:,:2],pdR); return -np.where(ins,.020,.034-.012*smooth(.0,.03,d)+.012*smooth(.04,.075,d)*(1-smooth(.09,.12,d)))
    H.merge(panelI(resample(fillet(hp,.03),.02,True),HT,'paint_d','WHF',off=hoff,h=.02,gap=.004,depth=-.012,r=.001)); H.merge(panelI(pdR,HT,'dark','WHF',off=lambda P:-.038-.006*np.sin(P[:,1]*22)**8,h=.03,gap=0,depth=-.014,r=.006))
    BX(H,(.06,.12,.02),(-.86,0,.985),'satin',.005); LT(H,[(0,-.07),(.005,-.07),(.005,0)],(-.86,0,.985),'steel',10,'z')
    # ================= front door inner side =================
    uv=lambda p,r=.02,use='W':resample(fillet(SIDE.uv(sd(p+p[:1],use=use))[:-1],r,minang=20),.02,True)
    D=part('Door_FR_in'); lowp=[(241,644),(280,634.8),(318,626.4),(339.5,619),(339.5,645),(337,690),(331,735),(269,735),(264,717),(258,701),(249,690),(241,682)]
    D.merge(panelI(uv(lowp),SIDE,'dash','W',off=full(-.074),h=.045,gap=.002,r=.001,depth=-.066,rim_mat='paint'))
    frp=[(240,639),(243.5,604.5),(252,593),(266.5,579.5),(282.5,566),(300,560),(320,557.6),(340.5,556),(340.2,600),(339.5,617),(318,623.6),(280,632.2)]; wp=[(252.5,607),(264,592),(276.5,576.5),(285,571.6),(300,567.8),(326,565.8),(331,573.4),(328,597),(324,611),(317.5,617),(284,624.8),(249,633.5)]
    
    def chaikin(p,n=4,c=.24):
        p=np.array(p,float)
        for _ in range(n): q=np.roll(p,-1,0); p=np.stack([p*(1-c)+q*c,p*c+q*(1-c)],1).reshape(-1,2)
        return [tuple(v) for v in p]
    wo=resample(SIDE.uv(sd(chaikin(wp)+chaikin(wp)[:1],use='W'))[:-1],.02,True); D.merge(panelI(uv(frp,.035),SIDE,'trim','W',holes=[wo],off=full(-.044),h=.03,gap=.002,r=.001,depth=-.036,hole_depth=-.038)); Q=surf(SIDE,wo,'W'); Q=Q+grad(Q,'W')*-.043; V,F,N=sweep(Q,rrect(.016,.014,.005,3),closed=True); D.add(V,F,'black',N)
    P=sd([(280.5,574),(280.5,624)],use='W'); P=P+grad(P,'W')*-.024; V,F,N=sweep(P,rrect(.040,.030,.008),up=(1,0,0)); D.add(V,F,'black',N)
    P=sd([(242,641.6),(280,632.8),(318,624.4),(339,617.6)],True,'W'); P=P+grad(P,'W')*-.056+[0,0,-.004]; V,F,N=sweep(P,rrect(.062,.026,.009),fixed_up=True); D.add(V,F,'dash',N)
    yb=lambda x,z:float(W(np.array([x]),np.array([z]))[0])-.074
    # moulded upper panel, arm rest with grip recess, inner lever, switches, pocket, speaker (reference: KAPI IC TRIMI)
    P=np.array([(x,yb(x,1.18)-.008,1.185-.055*(x-.30)) for x in np.linspace(.33,1.16,12)]); V,F,N=sweep(P,rrect(.030,.13,.014),fixed_up=True); D.add(V,F,'dash_g',N)
    P=catmull(np.array([(x,yb(x,1.0)-o,z) for x,z,o in((.405,1.215,.014),(.43,1.165,.026),(.50,1.085,.036),(.62,1.040,.040),(.80,1.018,.040),(1.00,1.005,.038),(1.13,1.000,.026))]),5); V,F,N=sweep(P,rrect(.078,.064,.022),fixed_up=True,scale=np.interp(np.linspace(0,1,len(P)),[0,.10,.30,.9,1],[.35,.55,1,1,.6])); D.add(V,F,'dash',N)
    x0,z0=.52,1.165; q=resample(fillet(np.array([(x0-.105,z0-.045),(x0+.075,z0-.055),(x0+.115,z0+.045),(x0-.045,z0+.058)]),.022,n=5),.015,True); T=np.array([[1,0,0,0],[0,0,-1,yb(x0,z0)-.006],[0,1,0,0],[0,0,0,1.]]); EX(D,[q,(ofs(q,-.016))[::-1]],.018,T,'trim',.005,3); EX(D,[ofs(q,-.016)],.004,T,'black',.001)
    V,F,N=sweep(catmull([(x0-.055,yb(x0,z0)-.020,z0+.018),(x0,yb(x0,z0)-.034,z0+.010),(x0+.070,yb(x0,z0)-.030,z0-.012)],5),rrect(.014,.030,.006),fixed_up=True); D.add(V,F,'satin',N)
    for k in range(4): BX(D,(.026,.020,.006),(.60+.036*(k//2),yb(.6,1.02)-.040+.026*(k%2),1.078+.002),'black',.003); BX(D,(.006,.010,.002),(.60+.036*(k//2),yb(.6,1.02)-.040+.026*(k%2),1.0835),'icon',.0005)
    P=np.array([(x,yb(x,.62)-.032,.60) for x in np.linspace(.62,1.02,12)]); V,F,N=sweep(P,rrect(.066,.21,.022),fixed_up=True,scale=np.c_[np.ones(12),np.interp(np.linspace(0,1,12),[0,.12,1],[.6,1,1])]); D.add(V,F,'trim',N); V,F,N=sweep(P+[0,-.002,.104],rrect(.040,.006,.002),fixed_up=True); D.add(V,F,'dark',N)
    for r,m_,o in((.088,'trim',-.012),(.074,'dark',-.0135)): LT(D,[(0,o),(r*.92,o),(r,0)],(1.105,yb(1.1,.80),.80),m_,36,'y')
    for a in range(5): LT(D,[(.012+.014*a,-.0142),(.013+.014*a,-.0152),(.015+.014*a,-.0152),(.016+.014*a,-.0142)],(1.105,yb(1.1,.80),.80),'trim',32,'y')
    BX(D,(.05,.03,.012),(.40,yb(.4,1.27)-.004,1.292),'black',.004)
    BX(D,(.018,.03,.11),(sx(337),yb(1.2,1.1)+.050,1.08),'satin',.004); O['Door_FL_in']=D.mirrored()
    # ================= sliding door inner side =================
    D=part('Slide_R_in'); sl=ofs(slider(),-.012); w=[(364.5,565.5),(400,564.3),(505,564),(505,631.5),(379,631.5),(370.5,629.5),(367.5,624),(364.8,604)]; wh=resample(fillet(SP_.uv(sd(w+w[:1],use='W'))[:-1],.02,minang=20),.02,True)
    D.merge(panelI(sl,SP_,'abs_d','W',holes=[wh],off=lambda P:-.052-.008*smooth(1.31,1.28,P[:,2])*smooth(.36,.40,P[:,2]),h=.04,gap=.001,r=.001,depth=-.044,rim_mat='paint',hole_depth=-.042)); 
    P=surf(SP_,wh,'W'); P=P+grad(P,'W')*-.054; V,F,N=sweep(P,rrect(.022,.012,.004,2),closed=True,up=(0,1,0)); D.add(V,F,'black',N)
    g=[(364,662),(496,662),(496,726),(364,726)]; D.merge(panelI(resample(fillet(SP_.uv(sd(g+g[:1],use='W'))[:-1],.05,minang=20),.02,True),SP_,'abs_g','W',off=full(-.066),h=.05,gap=0,r=.003,depth=-.008))
    y=float(W(np.array([1.62]),np.array([1.19]))[0])-.062; BX(D,(.16,.016,.075),(1.60,y,1.185),'black',.008); V,F,N=sweep(catmull([(1.55,y-.012,1.205),(1.60,y-.030,1.195),(1.665,y-.028,1.175)],5),rrect(.014,.034,.006),fixed_up=True); D.add(V,F,'satin',N)
    y=float(W(np.array([2.72]),np.array([1.1]))[0])-.060; TB(D,[(2.76,y,.92),(2.76,y-.045,.95),(2.76,y-.050,1.08),(2.76,y-.045,1.21),(2.76,y,1.24)],.0125,'black',12,6)
    for x in(1.42,2.78): BX(D,(.05,.05,.05),(x,float(W(np.array([x]),np.array([.40]))[0])-.052,.40),'steel',.008)
    BX(D,(.045,.035,.045),(2.815,float(W(np.array([2.8]),np.array([1.372]))[0])-.035,1.372),'steel',.008); O['Slide_L_in']=D.mirrored()
    # ================= rear doors inner side (reference: ARKA KAPILAR) =================
    D=part('Door_BR_in'); cn=[rr(RD_L)[::-1],rr(RD,True)[1:],rr([(561,126.5),(561,391.5)]),rr(RD_B)[::-1][1:],rr(RD_C,True)[::-1]]; do=ofs(join(RC,*cn,r=.004),-.012)
    wh=[rr([(556,191),(485,191.2)]),rr([(476,193),(471.5,198)]),rr([(468,225),(465.8,262)]),rr([(468.5,268),(480,271),(500,273.5),(556,274.8)]),rr([(556,274.8),(556,191)])]; wh=resample(fillet(join(RC,*wh,r=0),.04,minang=20),.02,True)
    D.merge(panelI(do,RC,'paint_in','WR',holes=[wh],off=full(-.050),h=.04,gap=.001,r=.001,depth=-.042,rim_mat='paint',hole_depth=-.041)); P=surf(RC,wh,'WR'); P=P+grad(P,'WR')*-.052; V,F,N=sweep(P,rrect(.012,.022,.004,2),closed=True,up=(1,0,0)); D.add(V,F,'black',N)
    rp=lambda p,r=.03:resample(fillet(RC.uv(rr(p+p[:1]))[:-1],r,minang=20),.02,True)
    D.merge(panelI(rp([(552,286),(470,283),(464,300),(464,372),(552,374)],.05),RC,'abs_g','WR',off=full(-.064),h=.05,gap=0,r=.004,depth=-.012)); D.merge(panelI(rp([(550,140),(492,141),(484,150),(478,178),(550,178)],.03),RC,'abs_g','WR',off=full(-.062),h=.05,gap=0,r=.004,depth=-.010))
    # net pocket with orange cords
    pk=[(540,328),(478,328),(476,366),(540,367)]; D.merge(panelI(rp(pk,.012),RC,'dark','WR',off=full(-.070),h=.05,gap=0,r=.002,depth=-.006)); L=rp(pk,.012); P=surf(RC,L,'WR'); P=P+grad(P,'WR')*-.090; V,F,N=sweep(P,circle(.0065,8),closed=True); D.add(V,F,'net',N)
    u0,u1,v0,v1=L[:,0].min(),L[:,0].max(),L[:,1].min(),L[:,1].max()
    for sg in(1,-1):
        for c in np.arange(-.30,.75,.042):
            t=np.linspace(0,1,24); q=np.c_[u0+c+t*(v1-v0) if sg>0 else u0+c+(1-t)*(v1-v0),v0+t*(v1-v0)]; q=q[(q[:,0]>u0)&(q[:,0]<u1)]
            if len(q)>2: P=surf(RC,q,'WR'); d=np.minimum(np.minimum(q[:,0]-u0,u1-q[:,0]),np.minimum(q[:,1]-v0,v1-q[:,1])); P=P+grad(P,'WR')*(-.090-.030*np.sqrt(np.clip(d/.08,0,1)))[:,None]; V,F,N=tube(P,.0024,5); D.add(V,F,'net',N)
    c=rr([(549,300),(549.1,300)])[0]+[-.066,0,0]; BX(D,(.030,.055,.16),c,'black',.010); V,F,N=sweep(catmull([c+[-.018,-.0,.045],c+[-.045,.0,.02],c+[-.045,0,-.045]],5),rrect(.026,.014,.005),up=(0,1,0)); D.add(V,F,'black',N)
    TB(D,[rr([(474,300),(474.1,300)])[0]+[-.062,0,0],rr([(474,302),(474.1,302)])[0]+[-.105,0,0],rr([(474,322),(474.1,322)])[0]+[-.105,0,0],rr([(474,324),(474.1,324)])[0]+[-.062,0,0]],.012,'rail_y',12,6)
    for z in(130.5,386): BX(D,(.03,.05,.03),rr([(553,z),(553.1,z)])[0]+[-.050,0,0],'satin',.005)
    O['Door_BL_in']=D.mirrored()
    for n_,m_ in(('Struct',.026),('Floor',.04),('Partition',.04),('Under',.03),('Door_FR_in',.010),('Door_FL_in',.010),('Slide_R_in',.008),('Slide_L_in',.008),('Door_BR_in',.008),('Door_BL_in',.008)): tuck(O[n_],m_)
    return O
