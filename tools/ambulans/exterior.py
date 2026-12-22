"""outer skin of the Sprinter: every cut line is traced from the reference sheet (side px 'sd', front px 'fr', rear px 'rr')"""
from geo import *; from surface import *; import glyphs as G
sd=lambda p,sm=False,use='WHFR',**k: hit('S',p,use,sm,**k)
fr=lambda p,sm=False,use='WHFR',**k: hit('F',p,use,sm,**k)
rr_=lambda p,sm=False,use='WR',**k: hit('R',p,use,sm,**k)
rr=lambda p,sm=False,use='WR',**k: rr_([(1122-a,b) for a,b in p],sm,use,**k)        # traced on the picture's left half -> +y
mir=lambda P: (P*[1,-1,1])[::-1]
SIDE=Side(); SP_=SideP(); HP=HoodP(); WP=HoodP(.9,.6,.9,2.3,.5); FC=Cyl(.15,-1); RC=Cyl(3.75,1); SF=Sph((.45,0,.55),-1); SQ=Sph((3.7,0,1.35),1); HD=RearP(3.9,1.55,1.)
full=lambda d:(lambda P:np.full(len(P),float(d)))
# ---- traced curves ----
ARCH_FO=[(236,678),(246,685),(254,696)]                       # flare outline used by the door
OPEN_F=[(259.5,745),(257.5,733),(253,720),(247,708.5),(238,697.5),(226,690),(212,686.7),(197,687.4),(187,692),(179,700)]
OPEN_F2=[(179,700),(171,712),(166.5,727),(163.5,746)]
OPEN_R=[(548,739),(550.5,725),(556.5,712),(565,700.5),(575,691.8),(590,686.4),(603,686.6),(618,692.2),(630,702),(638,713),(642,725),(644,738)]
DF_LO=[(236,678),(246,685),(254,696),(259,707),(262.5,717),(267,738.5)]
DF_R=[(332,738.5),(336,716),(338.5,672),(341,662),(342.3,640),(342.8,600),(343,553.5)]
DF_T=[(343,553.5),(320,555),(300,557.3),(281,563.4),(264.5,577),(250,591),(240.5,602.5),(236,616)]
BW_LO=[(236,640),(280,630.8),(312,623.8),(321,620.5),(327,613)]; BW_R=[(327,613),(331,602),(334,585),(336.6,568)]; BW_T=[(336.6,568),(335,562.5),(328,560.5),(310,561.2),(290,563.8),(277,569.3),(265,581),(250,600),(236,616)]
CS=[(692,515.5),(694.5,535),(697.5,560),(700.5,600),(703,637)]
LAMP_T,LAMP_B=637,692
RD=[(449,284.5),(450.5,265),(453,235),(457,205),(463,165),(467,143),(473,131.5),(486,128),(520,127),(561,126.5)]
RD_L=[(449,284.5),(449,330),(449,368)]; RD_C=[(449,368),(450.5,377),(455,385),(462,390),(470,391.3)]; RD_B=[(470,391.3),(561,391.5)]
RW_T=[(561,185.5),(480,185.7),(470,188),(465.5,194)]; RW_L=[(465.5,194),(462.5,225),(460,262),(461,268)]; RW_B=[(461,268),(466,273),(478,276.2),(500,279),(561,280.3)]
ZT=2.385                                                       # top of the sliding door
yp=lambda z:G0-z*KS                                            # height -> side view pixel

def uvl(proj,A,B,use,n=14):
    '''straight line on the unrolled surface between two 3D points'''
    a,b=proj.uv(np.asarray(A)[None])[0],proj.uv(np.asarray(B)[None])[0]; return surf(proj,a+(b-a)*np.linspace(0,1,n)[:,None],use)
def wall(outline,proj,use,d0,d1,mat):
    '''side wall of a recess: from depth d0 to d1 below the skin along an outline'''
    P=surf(proj,resample(outline,.01,True),use); P=P[~np.isnan(P[:,0])]; N=grad(P,use); n=len(P); V=np.vstack([P-N*d0,P-N*d1]); i=np.arange(n); j=(i+1)%n
    F=np.vstack([np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)]); c=P.mean(0); f0=V[F].mean(1); a,b,d=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    s=np.einsum('ij,ij->i',np.cross(b-a,d-a),c-f0); F=np.where((s<0)[:,None],F[:,::-1],F); return Mesh().add(V,F,mat)
def build():
    O={}; part=lambda n:O.setdefault(n,Mesh()); both=Mesh()
    dist=lambda proj,c3,pd,po,closed=False:(lambda P,uvc=proj.uv(c3):pchip(pd,po,pdist(proj.uv(P),uvc,closed)))
    el=lambda cam,p,mat,o,d,use,proj,h=.012,r=.003,sm=False: panel(resample(fillet(proj.uv(cam(p+p[:1],sm))[:-1],r,minang=30),.006,True),proj,mat,use,off=full(o),gap=0,r=.0015,depth=d,h=h)
    # ================= shared curves =================
    hoodF=fr([(200,326.6),(160,326.9),(135,327.6),(130,329.5),(128,333)]); hoodF2=fr([(128,333),(115,331)])
    lampT=fr([(115,331),(109.5,325),(103,319),(97,315.4),(92,313.4)],True); 
    hcut=np.vstack([fr([(92,313.4),(90.3,313)]),fr([(89.6,303),(88,290),(86.6,275)],True)]); p0=topxy([(.0,.852),(.004,.853)],sm=False)[:1]
    hcut=np.vstack([hcut[hcut[:,0]<-.03],p0])
    hy=np.linspace(.852,0,24); hrear=topxy(np.c_[-.168+.205*hy**2,hy],sm=False); hrear=np.vstack([p0,hrear[1:]])
    wb=np.c_[-.132+.205*hy**2,hy]; wsB=topxy(np.vstack([wb[1:]]),use='WH',sm=False)[::-1]                       # centre -> side
    wsS=fr([(86.5,268),(89,250),(92,228),(95,205),(98.2,184)],True,'WH'); wsT=fr([(101,182.6),(130,182.3),(200,182)],False,'WH')
    lampO=fr([(80.5,317),(80.8,325),(83,338),(87.5,349),(93.5,356.8)],True); lampO2=fr([(80.5,317),(82.5,314.6),(86.5,313.4),(92,313.4)],True); lampB=fr([(127,358),(110,358.6),(93.5,356.8)],True)
    lampI=fr([(115,331),(122,345),(127,358)],True); 
    Pb=np.vstack([fr([(93,366.9),(87,365.8)]),sd([(163,699.3),(179,700)])]); 
    bumpT=fr([(93,366.9),(110,367.8),(150,371),(200,374)],True)
    griB=fr([(128,333),(131,342),(138,353.5),(146,359.8),(160,363.8),(180,366),(200,366.6)],True)
    # ================= hood =================
    h_=[hoodF,hoodF2[1:],lampT[1:],hcut[1:],hrear[1:]]
    vent=resample(fillet(HP.uv(fr([(102,274.5),(159,276.2),(162,284),(110,284),(102,274.5)]))[:-1],.006,minang=25),.01,True); vm=(vent*[1,-1])[::-1]
    ol=join(HP,*h_,*[mir(q) for q in h_[::-1]],r=.006)
    crx=np.linspace(-.86,-.12,40); cr=topxy(np.c_[crx,crest(crx)],sm=False); crl=[HP.uv(topxy(np.c_[crx,crest(crx)+d],sm=False)) for d in(-.014,.004,.022)]
    O['Hood']=panel(ol,HP,'paint','WHF',holes=[vent,vm],h=.02,depth=.018,r=.003,loops=crl+[c*[1,-1] for c in crl],hole_depth=.02)
    for v in(vent,vm):
        O['Hood'].merge(panel(v,HP,'dark','WHF',off=full(-.014),gap=-.003,h=.03,depth=.001))
        lo,hi=v.min(0),v.max(0)
        for k in range(26):                                                                             # louvre bars
            y=lo[1]+(hi[1]-lo[1])*(k+.5)/26; q=np.c_[np.linspace(lo[0],hi[0],14),np.full(14,y)]; q=q[pip(q,v)&(pdist(q,v)>.004)]
            if len(q)<3: continue
            P=surf(HP,q,'WHF'); P=P+grad(P,'WHF')*-.004; V,F,N=sweep(P,rrect(.009,.006,.002,2),fixed_up=True); O['Hood'].add(V,F,'black',N)
    # ================= front fascia, grille =================
    fa_=[lampI,lampB[1:],bumpT]; fi_=[griB[::-1],hoodF2[1:]]
    O['Fascia']=panel(join(FC,*fa_,*[mir(q) for q in fa_[::-1]],*[mir(q) for q in fi_[::-1]],*fi_,r=.003),FC,'paint','WHF',h=.014,depth=.022)
    gp=[hoodF,griB]; gol=join(FC,*gp,*[mir(q) for q in gp[::-1]],r=.004); g=part('Grille')
    g.merge(panel(gol,FC,'dark','WHF',off=full(-.060),h=.03,gap=-.006,depth=.001))
    gmin,gmax=gol.min(0),gol.max(0)
    ring=resample(gol,.012,True); P=surf(FC,ring,'WHF'); P=P+grad(P,'WHF')*-.010; V,F,N=sweep(P,rrect(.030,.010,.004,3),closed=True,up=(1,0,0)); g.add(V,F,'black',N)
    def gbar(z,o,prof,mt,inset=.010,up=(0,0,1)):
        u=np.linspace(-.62,.62,180); q=np.c_[u,np.full(180,z)]; q=q[pip(q,gol)]; q=q[(pdist(q,gol)>inset)]
        if len(q)<4: return
        P=surf(FC,q,'WHF'); N_=grad(P,'WHF'); N_[:,2]=0; N_=nrm(N_); P=P+N_*o; V,F,N=sweep(P,prof,up=up,fixed_up=True,deg=40); g.add(V,F,mt,N)
    lam=fillet([(-.030,-.017),(.016,-.012),(.022,.002),(.010,.013),(-.030,.017)],.005)*[-1,1]
    for z in(.905,.815,.735): gbar(z,-.030,lam,'grille',.004)
    for z in(.905,.815,.735): gbar(z+.0145,-.022,rrect(.012,.003,.001,1),'satin_d',.006)
    for k in range(38):                                                                                # honeycomb mesh behind the bars
        u=-.50+.027*k
        for o,s in((-.050,1),(-.050,-1)):
            q=np.array([(u+s*.0135*(i%2)*0+s*(t-.5)*.16,.66+t*.30) for i,t in enumerate(np.linspace(0,1,14))]); q=q[pip(q,gol)]
            if len(q)<3: continue
            P=surf(FC,q,'WHF'); P=P+grad(P,'WHF')*o; V,F,N=tube(P,.0028,5); g.add(V,F,'black',N)
    # ================= fender =================
    t0=sd([(213.5,644),(214,644)])[:1]; t1=sd([(236,640),(236,640.5)])[:1]; t2=sd([(236,616),(236,616.5)])[:1]
    opF=sd(OPEN_F,True); opF2=sd(OPEN_F2,True)
    pt=uvl(SF,p0[0],t0[0],'WH')
    fo=[hcut,pt[1:],t1,sd([(236,640.5),(235.6,660),(236,678)]),sd(DF_LO,True)[1:],sd([(267,738.5),(268,744),(259.5,745)]),opF[1:],Pb[::-1],lampO[::-1],lampO2[1:]]
    fl=[SF.uv(sd([(a,b) for a,b in zip(212+R_*KS*np.cos(t_),733.5-R_*KS*np.sin(t_)) if a<262 and b<698])) for R_ in(.590,.580,.572,.564,.555) for t_ in[np.linspace(.35,2.8,60)]]
    both.merge(panel(join(SF,*fo,r=.003),SF,'paint','WHF',h=.018,loops=fl,depth=.022))
    both.merge(panel(join(SIDE,t0,t1,t2,r=.003),SIDE,'black','WH',off=full(-.002),h=.012))
    V,F,N=sweep(opF+[0,-.008,0],rrect(.012,.030,.004,2),up=(0,1,0)); both.add(V,F,'dark',N)
    # ================= A pillar, cap side, B pillar =================
    sf=sd([(350,740),(350,yp(ZT))]) ; xs_=sx(350)
    sfu=topxy(np.c_[np.full(8,xs_),np.linspace(.76,.60,8)],sm=False,use='Wc'); wsTc=fr([(101,182.6),(110,182.5),(120,182.4)],False,'WH')
    yl=topxy(np.c_[np.linspace(xs_,.62,22),np.full(22,.60)],sm=False,use='Wc'); yl=yl[yl[:,2]>wsTc[-1,2]+.004]
    tq=sd([(236,616),(213.5,644)]); pe=wsB[-1:]; ap=[pe,wsS[wsS[:,2]>pe[0,2]+.004],wsTc,yl[::-1],sfu[::-1][1:],sf[::-1],sd([(332,740),(332,738.5)]),sd(DF_R),sd(DF_T,True)[1:],t2,tq[1:-1],pt[::-1]]
    both.merge(panel(join(SP_,*ap,r=.003),SP_,'paint','WH',h=.018,depth=.022))
    # ================= front cap over the windscreen =================
    yh=.612; wt_=fr([(200-yh*133.5,182.45),(140,182.3),(200,182)],False,'WH'); yr=topxy(np.c_[np.linspace(.60,xs_,24),np.full(24,yh)],sm=False,use='c'); yr=yr[yr[:,2]>wt_[0,2]+.004]
    xr=topxy(np.c_[np.full(16,xs_),np.linspace(yh,0,16)],sm=False,use='c')
    cp=[wt_[::-1],yr,xr[1:]]; O['Cap']=panel(join(WP,*cp,*[mir(q) for q in cp[::-1]],r=0),WP,'paint','WH',h=.022,depth=.022)
    # ================= windscreen, frit, cowl =================
    ws=[wsB,wsS[wsS[:,2]>wsB[-1,2]+.004],wsT]; wl=join(WP,*ws,*[mir(q) for q in ws[::-1]],r=.03)
    O['Glass_Windshield']=panel(wl,WP,'glass','WH',h=.035,gap=.003,depth=.006)
    c=wl.mean(0); e=nrm(np.roll(wl,-1,0)-np.roll(wl,1,0)); nn=np.c_[-e[:,1],e[:,0]]; inn=wl+nn*np.where(np.abs(nn[:,:1])>.8,.055,.036)*np.sign(((c-wl)*nn).sum(1).mean()); inn=resample(fillet(resample(inn,.03,True),.02),.015,True)
    O['Frit']=panel(wl,WP,'black','WH',holes=[inn[::-1]],h=.03,off=full(-.0048),gap=.004,depth=.001,hole_rim=False)
    P=surf(WP,resample(wl,.02,True),'WH'); V,F,N=sweep(P+grad(P,'WH')*.0005,rrect(.011,.006,.002,2),closed=True,up=(1,0,1)); O['Frit'].add(V,F,'black',N)
    cw=[hrear[::-1]+[-.015,0,0],wsB[::-1]+[.03,0,0]]; cowl=join(Top(),*cw,*[mir(q) for q in cw[::-1]],r=0)
    O['Cowl']=panel(cowl,Top(),'clad','WH',h=.014,off=lambda P:-.030+.010*smooth(-.19,-.07,P[:,0]-.205*P[:,1]**2),gap=0,depth=.03)
    # ================= front door =================
    dF=part('Door_FR'); cH=sd([(321,647),(321.5,647)])[0]
    def dent(c,rx=.074,rz=.074,d=.017): return lambda P:-d*smooth(1.,.45,np.sqrt(((P[:,0]-c[0])/rx)**2+((P[:,2]-c[2])/rz)**2))
    rg=lambda c,k,q=.074:np.array([(c[0]+q*k*math.cos(a),c[2]+q*k*math.sin(a)) for a in np.linspace(0,2*math.pi,44,endpoint=False)])
    dens=lambda c:[rg(c,k) for k in(.3,.45,.6,.75,.9,1.02)]
    dol=[sd([(236,678),(235.6,660),(236,640.5)]),sd(BW_LO,True),sd(BW_R,True)[1:],sd(BW_T,True)[1:],sd(DF_T,True)[::-1][1:],sd(DF_R)[::-1],sd([(332,738.5),(267,738.5)]),sd(DF_LO,True)[::-1]]
    fl2=[np.array([(ARC_F[0]+R_*math.cos(t),ARC_F[1]+R_*math.sin(t)) for t in np.linspace(.4,1.25,40)]) for R_ in(.555,.564,.572,.580)]
    dF.merge(panel(join(SIDE,*dol,r=.004),SIDE,'paint','WH',off=dent(cH),h=.018,loops=dens(cH)+fl2,depth=.022))
    bw=join(SIDE,sd(BW_LO,True),sd(BW_R,True)[1:],sd(BW_T,True)[1:],r=.004)
    q1=resample(fillet(SIDE.uv(sd([(253,605.5),(275.5,577),(277,627),(247,634.2),(253,605.5)]))[:-1],.012,minang=25),.012,True)
    q2=resample(fillet(SIDE.uv(np.vstack([sd([(284,570.5),(300,566.6),(326,564.6),(332,566.5),(332.8,573)],True),sd([(332.8,573),(329.5,597),(325.5,611)],True)[1:],sd([(325.5,611),(318,618.6),(284,626.4)])[1:]])),.010,minang=25),.012,True)
    dF.merge(panel(bw,SIDE,'black','WH',holes=[q1,q2],off=full(-.002),h=.02,hole_depth=.010,depth=.014))
    dF.merge(panel(q1,SIDE,'glass','WH',off=full(-.007),gap=-.010,h=.03,depth=.003)); O['Glass_FR']=panel(q2,SIDE,'glass','WH',off=full(-.008),gap=-.012,h=.03,depth=.004)
    def handle(M,c,sgn=1,L=.135,cam='S'):                                                              # pull bar standing in the dish
        S=[]
        for t in np.linspace(-1,1,25):
            x=c[0]+L*t+.0; y=W(np.array([x]),np.array([c[2]]))[0]; b=.030*(1-abs(t)**3.0)+.006; k=(1-abs(t)**6)**.5*.6+.4
            pr=np.array([(math.copysign(abs(math.cos(a))**.75,math.cos(a))*.009,math.copysign(abs(math.sin(a))**.8,math.sin(a))*.0175*k) for a in np.linspace(0,2*math.pi,20,endpoint=False)])
            S.append(np.c_[np.full(20,x),y+b-.004+pr[:,0],c[2]+.002+pr[:,1]])
        V,F,N=loft(S,deg=60); M.add(V,F,'clad',N)
    handle(dF,cH)
    V,F,N=lathe([(.0105,0),(.0105,.003),(.009,.0045),(0,.0045)],20,'y'); dF.add(V+cH+[.110,.003,-.034],F,'satin',N)
    # black rubbing strip : raised, soft edges
    def strip(M,a,b,ta=0,tb=0,top=694.2,bot=716.0,use='WHR'):
        o=join(SIDE,sd([(a,top),(b,top-(.6 if b>400 else 0))]),sd([(b+tb,bot),(a+ta,bot)]),r=.003); c=sd([(a-60,top),(b+60,top)]); c2=sd([(a-60,bot),(b+60,bot)])
        M.merge(panel(o,SIDE,'clad',use,off=lambda P:.0125*pchip([0,.004,.012,1],[.25,.8,1,1],np.minimum(np.abs(P[:,2]-sz_(top)),np.abs(P[:,2]-sz_(bot)))),h=.016,depth=.016,r=.003))
    strip(dF,254.6,337.2,7.6,-1.2)
    # ================= B pillar strip, sill =================
    strip(both,338.6,349.6,-1.2,0)
    sill=join(SIDE,sd([(259.5,740.3),(548,740.3)]),sd([(546,747),(260,747)]),r=.002); both.merge(panel(sill,SIDE,'black','W',off=full(-.022),h=.025,depth=.06))
    # ================= sliding door =================
    sl=part('Slide_R'); xa,xb=350.6,509.6
    ZW=[(361,559.8),(400,559),(509.6,558.8)]; wl_=[(509.6,636),(375,636),(368,633.5),(364,627)]; wl2=[(364,627),(361.5,605),(359.3,575),(359,566),(361,559.8)]
    cS=sd([(370,647.5),(370.5,647.5)])[0]; ztop=yp(ZT)
    so=[sd([(xa,738.2),(xa,ztop)]),sd([(xa,ztop),(xb,ztop)]),sd([(xb,ztop),(xb,558.8)]),sd(ZW)[::-1],sd(wl2,True)[::-1][1:],sd(wl_)[::-1][1:],sd([(xb,636),(xb,738.2)]),sd([(xb,738.2),(xa,738.2)])]
    crease=[np.c_[np.linspace(sx(200),sx(715),300),np.full(300,z)] for z in(2.258,2.268,2.276,2.284,2.294,2.120,2.112,2.104)]
    crS=[SP_.uv(surf(SIDE,c,'W')) for c in crease]
    sl.merge(panel(join(SP_,*so,r=.004),SP_,'paint','W',off=dent(cS),h=.020,loops=[SP_.uv(surf(SIDE,q,'W')) for q in dens(cS)]+crS,depth=.022))
    go=join(SIDE,sd(ZW),sd(wl_)[1:],sd(wl2,True)[1:],r=.004); O['Glass_SR']=panel(go,SIDE,'glass_d','W',off=full(-.0015),h=.03,gap=.0025,depth=.006)
    handle(sl,cS); strip(sl,xa+.3,xb-.3)
    # ================= rear side panel =================
    # cant rail above door and panel, up to the drip channel
    xr0,xr1=sx(350.6),4.612
    zz=sd([(350.6,ztop),(692,ztop)]); dr=topxy(np.c_[np.linspace(xr0,xr1,60),np.full(60,.667)],sm=False,use='WcR')
    both.merge(panel(join(SP_,zz,sd([(692.2,ztop-1),(692,518)]),dr[::-1],r=0),SP_,'paint','WcR',h=.018,depth=.022))
    rec=resample(fillet(np.array([(sx(515),1.385),(sx(690),1.385),(sx(690),sz_(559)),(sx(515),sz_(559))]),[.01,.02,.12,.01],n=10),.012,True)
    def recess(P):
        q=np.c_[P[:,0],P[:,2]]; d=pdist(q,rec)*np.where(pip(q,rec),1,-1); return -.0055*smooth(-.004,.010,d)
    opR=sd(OPEN_R,True); e=nrm(np.roll(rec,-1,0)-np.roll(rec,1,0)); nr=np.c_[-e[:,1],e[:,0]]
    qp=[sd([(510.4,738.8),(510.4,ztop)]),sd([(510.4,ztop),(692.6,ztop)]),sd([(692.7,522),(694.5,535),(697.5,560),(700.5,600),(703,637),(703,692),(702.5,705),(699,711)]),sd([(699,711),(694,712.6),(693,732.5),(644,738.4)]),opR[::-1],sd([(548,739),(510.4,738.8)])]
    lr=[SP_.uv(surf(SIDE,rec+nr*d,'WR')) for d in(-.004,.003,.010)]; fr2=[SP_.uv(sd([(a,b) for a,b in zip(594+R_*KS*np.cos(t_),733.5-R_*KS/1.02*np.sin(t_)) if b<694])) for R_ in(.620,.610,.602,.594,.585) for t_ in[np.linspace(.5,2.65,60)]]
    both.merge(panel(join(SP_,*qp,r=.003),SP_,'paint','WR',off=recess,h=.020,loops=lr+fr2+crS,depth=.022))
    strip(both,510.8,564.0,0,-9.5,693.8,714.6); strip(both,625.8,702.6,15.0,-6,693.6,712.8)
    V,F,N=sweep(opR+[0,-.008,0],rrect(.012,.030,.004,2),up=(0,1,0)); both.add(V,F,'dark',N)
    # sliding rail
    q=np.c_[np.linspace(sx(511),sx(682),40),np.full(40,1.340)]; P=surf(SIDE,q,'W'); 
    for dz,o,pr,m in((.013,-.002,rrect(.012,.010,.002,2),'dark'),(-.004,.004,rrect(.012,.024,.003,2),'steel'),(.026,.001,rrect(.010,.006,.002,2),'clad')): V,F,N=sweep(P+[0,o,dz],pr,fixed_up=True); both.add(V,F,m,N)
    V,F,N=rbox((.05,.018,.050),.005,2,tuple(P[-1]+[.01,.0,.008])); both.add(V,F,'clad',N)
    # ================= roof =================
    rx=np.linspace(xr0,xr1,2); rfE=topxy(np.c_[np.linspace(xr0,xr1,60),np.full(60,.669)],sm=False,use='cR'); a_=topxy(np.c_[np.full(20,xr0),np.linspace(0,.669,20)],sm=False,use='cR'); b_=topxy(np.c_[np.full(20,xr1),np.linspace(.669,0,20)],sm=False,use='cR')
    half=[a_,rfE[1:],b_[1:]]; ribs=[]
    for a,b in((1.93,2.36),(2.43,3.76),(3.83,4.12)):
        for c in RIBY:
            for s in(1,-1):
                for d in(.022,.030,.038): ribs.append(resample(np.array([(a-.002+(.03-d)*.5,s*c-d),(b+.002,s*c-d),(b+.002,s*c+d),(a-.002,s*c+d)]),.02,True))
    O['Roof']=panel(join(Top(),*half,*[mir(q) for q in half[::-1]],r=0),Top(),'paint','WcR',h=.026,loops=ribs,depth=.015)
    # ================= rear corner post + header =================
    cs=sd([(692.6,518),(694.5,535),(697.5,560),(700.5,600),(703,637)],True); lt=uvl(RC,sd([(703,636.6),(703.2,636.6)])[0],rr([(449,284.5),(449.2,284.5)])[0],'WR'); lbt=uvl(RC,rr([(449,357),(449.2,357)])[0],sd([(703,692),(703.2,692)])[0],'WR')
    up=rr(RD[:8],True); yh=.55; tu=topxy(np.c_[np.full(10,xr1),np.linspace(yh,.72,10)],sm=False,use='WcR'); hr=rr([(561-yh*132,127.6),(486,128)]); 
    HPJ=HD; k=topxy(np.c_[np.linspace(4.70,xr1,6),np.full(6,yh)],sm=False,use='WcR')
    both.merge(panel(join(SQ,cs,lt,up[1:],hr[::-1],k,tu,r=.003),SQ,'paint','WcR',h=.016,depth=.022))
    yh+=.012; ht=[rr(RD[-2:]+[(561-yh*132,127.6)][:0]+[(561,126.5)])[:1],]
    hd=[rr([(561,126.5),(520,127),(561-yh*132,127.7)]),topxy(np.c_[np.linspace(4.71,xr1,7),np.full(7,yh)],sm=False,use='WcR'),topxy(np.c_[np.full(16,xr1),np.linspace(yh,0,16)],sm=False,use='WcR')[1:]]
    O['Header']=panel(join(HD,*hd,*[mir(q) for q in hd[::-1]],r=0),HD,'paint','WcR',h=.018,depth=.022)
    # ================= tail lamps =================
    lo=[lt,rr([(449,284.5),(449,356.5)]),lbt,sd([(703,692),(703,636.6)])]
    lampR=join(RC,*lo,r=.004); TL=part('TailLamp_R')
    TL.merge(panel(lampR,RC,'gloss','WR',off=full(-.034),h=.02,depth=.02,gap=.003))
    TL.merge(wall(lampR,RC,'WR',.003,.040,'gloss'))
    zc=lambda p:ZR(p); segs=[(281,301.5,'tail',.0),(302.5,317.5,'rev',.0),(318.5,333,'brake',.0),(334.5,338.5,'rev',.0),(339.5,342,'brake',.0),(343,347,'rev',.0),(348,356.5,'tail',.0)]
    uL,uH=lampR[:,0].min(),lampR[:,0].max()
    def band(a,b,ins=.0025,u0=None,u1=None):
        z0,z1=ZR(b)+.0015,ZR(a)-.0015; q=np.array([(uL if u0 is None else u0,z0),(uH if u1 is None else u1,z0),(uH if u1 is None else u1,z1),(uL if u0 is None else u0,z1)]); q=resample(q,.008,True)
        c=RC.uv(surf(RC,q,'WR')); 
        # clamp into the lamp outline
        kz=np.clip((q[:,1]-lampR[:,1].min())/(np.ptp(lampR[:,1])),0,1); 
        def lim(z):
            a=np.roll(lampR,-1,0); y=[]; 
            for p,r_ in zip(lampR,a):
                if (p[1]-z)*(r_[1]-z)<=0 and p[1]!=r_[1]: y.append(p[0]+(r_[0]-p[0])*(z-p[1])/(r_[1]-p[1]))
            return (min(y)+ins,max(y)-ins) if y else (uL+ins,uH-ins)
        zlo,zhi=lampR[:,1].min()+ins,lampR[:,1].max()-ins; out=[]
        for u,z in q: z=min(max(z,zlo),zhi); l=lim(z); out.append((min(max(u,l[0]),l[1]),z))
        return resample(np.array(out),.008,True)
    names={'tail':'L_Tail_R','brake':'L_Brake_R','rev':'L_Rev_R'}
    for a,b,m,_ in segs:
        lens={'tail':'lens_red','brake':'lens_red','rev':'lens'}[m]; bb=band(a,b); part('TailLens_R').merge(panel(bb,RC,lens,'WR',h=.018,gap=.0008,depth=.012,r=.0025))
        nm=names[m]
        if m=='rev' and a<310:                                                                       # indicator bulb + reversing lamp share the clear window
            um=(bb[:,0].min()+bb[:,0].max())/2
            part('L_IndRear_R').merge(panel(band(a,b,.010,um-.02,uH),RC,'ind_r','WR',off=full(-.020),h=.012,gap=0,depth=.006)); part('L_Rev_R').merge(panel(band(a,b,.010,uL,um-.024),RC,'rev','WR',off=full(-.020),h=.012,gap=0,depth=.006))
        elif m=='rev': part('TailLamp_R').merge(panel(band(a,b,.008),RC,'refl_w','WR',off=full(-.014),h=.016,gap=0,depth=.006))
        else: part(nm).merge(panel(band(a,b,.009),RC,m,'WR',off=full(-.016),h=.014,gap=0,depth=.008))
    # ================= rear doors =================
    for sgn,nm in((1,'R'),(-1,'L')):
        D=part('Door_B'+nm); seam=.0; cn=lambda p:rr(p)
        do=[rr(RD_L)[::-1],rr(RD,True)[1:],rr([(561,126.5),(561,185.5)]),rr(RW_T,True)[1:],rr(RW_L,True)[1:],rr(RW_B,True)[1:],rr([(561,280.3),(561,391.5)]),rr(RD_B)[::-1][1:],rr(RD_C,True)[::-1]]
        def off(P):
            y,z=np.abs(P[:,1]),P[:,2]; c1=ZR(149.5)-.03*np.clip((y-.45)/.3,0,1)**2                      # pressed line over the lettering, swoosh lines above the stripe
            r=-.004*smooth(c1+.006,c1-.006,z)*smooth(.78,.70,y)*smooth(ZR(186),ZR(150),z)
            c2=ZR(311)+.06*np.clip((y-.32)/.5,0,1)**1.5; r=r+.004*smooth(c2-.004,c2+.010,z)*smooth(.30,.42,y)*smooth(c2+.10,c2+.03,z)
            return r-(.016*smooth(1.,.45,np.hypot(P[:,1]-.212,z-1.015)/.076) if sgn>0 else 0)
        ys=np.linspace(.02,.80,40); lp=[RC.uv(surf(Rear(),np.c_[ys,ZR(149.5)-.03*np.clip((ys-.45)/.3,0,1)**2+d],'WR')) for d in(-.006,0,.006)]+[RC.uv(surf(Rear(),np.c_[ys[14:],ZR(311)+.06*np.clip((ys[14:]-.32)/.5,0,1)**1.5+d],'WR')) for d in(-.004,.003,.010)]
        if sgn>0: lp+=[RC.uv(surf(Rear(),q-[c0,0]+[c0,0],'WR')) for c0 in[0.] for q in dens(np.array([.212,0,1.015]))]
        m=panel(join(RC,*do,r=.003),RC,'paint','WR',off=off,h=.017,depth=.022,loops=lp)
        gl=join(RC,rr(RW_T,True),rr(RW_L,True)[1:],rr(RW_B,True)[1:],r=.003); gg=panel(gl,RC,'glass_d','WR',off=full(-.0015),h=.03,gap=.002,depth=.006)
        D.merge(m if sgn>0 else m.mirrored()); O['Glass_B'+nm]=gg if sgn>0 else gg.mirrored()
    # ================= rear bumper =================
    bt=[sd([(693,735),(693.4,712.8),(699,711),(702.5,705),(703,692)]),lbt[::-1],rr([(449,357),(449,368)]),rr(RD_C,True)[1:],rr(RD_B)[1:]]
    bbt=np.vstack([rr([(561,411),(480,411),(466,411)]),uvl(RC,rr([(465,411),(465.2,411)])[0],sd([(693,735),(693.2,735)])[0],'WR')[1:]]); RB=join(RC,bbt,*bt[0:],r=.004)
    lip=RC.uv(np.vstack(bt[2:])); 
    def rb_off(P):
        d=pdist(RC.uv(P),lip,False); z=P[:,2]; return .004+.012*smooth(0,.02,d)+.022*smooth(ZR(394),ZR(400),z)*smooth(4.60,4.80,P[:,0])
    refl=resample(fillet(RC.uv(rr([(447.5,398),(470,397.6),(470,406),(448,406),(447.5,398)]))[:-1],.005,minang=30),.007,True)
    allb=np.vstack([RB]); B=part('Bumper_R'); 
    full_=join(RC,bbt[::1],*bt,*[mir(q) for q in bt[::-1]],mir(bbt),r=.004)
    B.merge(panel(full_,RC,'clad','WR',off=rb_off,h=.014,depth=.035,r=.005,holes=[refl,(refl*[-1,1])[::-1]],hole_depth=.012))
    rf=panel(refl,RC,'refl','WR',off=lambda P:rb_off(P)-.004,gap=0,h=.015,depth=.004); B.merge(rf).merge(rf.mirrored())
    # ================= front bumper =================
    inT=fr([(200,378.6),(146,378.6)]); inn_=[(146,378.6),(150,388),(158,394.2),(200,394.8)]; intake=np.vstack([FC.uv(fr([(200,378.6),(146,378.6)])),FC.uv(fr(inn_))[1:]]); intake=np.vstack([intake,(intake*[-1,1])[::-1]]); intake=resample(fillet(resample(intake,.03,True),.01),.012,True)
    if area2(intake)<0: intake=intake[::-1]
    pocket=resample(fillet(FC.uv(fr([(89,379.5),(105,380.5),(106,391.5),(94,391),(89,379.5)]))[:-1],.012,minang=25),.008,True)
    bb1=sd([(163.5,746.5),(150,746),(137,744.8),(122,741.5)]); bb2=fr([(84,417.5),(100,421),(130,423),(200,424)],True); 
    fb=[bumpT[::-1],Pb[1:],opF2[1:],bb1,bb2]; FB=part('Bumper_F')
    pl_=FC.uv(fr([(200,406.5),(201,406.5)]))[0]
    sc_=FC.uv(fr([(134,376.8),(139,386),(149,396.4),(162,398.6),(200,399)],True)); sc_=np.vstack([sc_,(sc_*[-1,1])[::-1][1:]]); scoop=resample(np.vstack([sc_,[(-sc_[0,0]*1,sc_[0,1])]])if 0 else sc_,.012,True)
    def ofs(L,d): e=nrm(np.roll(L,-1,0)-np.roll(L,1,0)); n=np.c_[-e[:,1],e[:,0]]; return L+n*d*np.sign(area2(L))
    poms=[pocket*[k,1] for k in(1,-1)]
    def fb_off(P):
        q=FC.uv(P); z=q[:,1]; d=np.max([pdist(q,p)*np.where(pip(q,p),1,-1) for p in poms],0); a=pdist(q,scoop)*np.where(pip(q,scoop),1,-1); u=np.abs(q[:,0])
        r=-.018*smooth(-.002,.016,d)-.009*smooth(-.004,.010,a)+.006*smooth(ZF(371.5),ZF(376),z)
        return r+.005*smooth(.292,.284,u)*smooth(ZF(416),ZF(415),z)*smooth(ZF(397.4),ZF(398.4),z)
    lpf=[ofs(p,d) for p in poms for d in(-.004,.004,.011,.018)]+[ofs(scoop,d) for d in(-.006,.002,.010)]
    FB.merge(panel(join(FC,*fb,*[mir(q) for q in fb[::-1]],r=.004),FC,'clad','WHF',holes=[intake],off=fb_off,h=.012,loops=lpf,hole_depth=.05,depth=.035,r=.005))
    FB.merge(panel(intake,FC,'dark','WHF',off=full(-.038),gap=-.022,h=.04,depth=.001))
    um=np.abs(intake[:,0]).max(); 
    for z in np.linspace(intake[:,1].min()+.018,intake[:,1].max()-.018,4):
        u=np.linspace(-um,um,60); q=np.c_[u,np.full(60,z)]; q=q[pip(q,intake)]; P=surf(FC,q,'WHF'); P=P+grad(P,'WHF')*-.020; V,F,N=sweep(P,rrect(.022,.006,.002,2),fixed_up=True); FB.add(V,F,'black',N)
    for u in np.linspace(-um*.95,um*.95,41):
        q=np.c_[np.full(8,u),np.linspace(intake[:,1].min(),intake[:,1].max(),8)]; q=q[pip(q,intake)]
        if len(q)>2: P=surf(FC,q,'WHF'); P=P+grad(P,'WHF')*-.024; V,F,N=sweep(P,rrect(.005,.018,.0015,1),up=(0,1,0)); FB.add(V,F,'black',N)
    # ================= head lamps =================
    lm=[lampI,lampB[1:],lampO[::-1][1:],lampO2[1:],lampT[::-1][1:]]; LO=join(FC,*lm,r=.004)
    O['HeadLens_R']=panel(LO,FC,'lens','WHF',h=.016,gap=.002,depth=.03,rim_mat='gloss')
    HL=part('HeadLamp_R')
    ax=lambda c,n:G.frame(c,nrm(np.cross([0,0,1],n)),[0,0,1])
    Pn=surf(FC,LO,'WHF'); Nn=grad(Pn,'WHF')
    def deep(P):                                                                                     # reflector bowl of the housing
        d=pdist(FC.uv(P),LO); return -.008-.062*smooth(0,.05,d)
    HL.merge(panel(LO,FC,'refl_c','WHF',off=deep,h=.012,gap=.003,depth=.002))
    HL.merge(wall(LO,FC,'WHF',.004,.02,'refl_c'))
    def bowl(px,r,dep,mt,name,lens_r,tilt=.34):
        P=fr([(px[0],px[1]),(px[0]+.5,px[1])])[0]; n=nrm(np.array([-1.,tilt,.0])); dd=.026; t_=np.linspace(0,2*math.pi,40); T=ax(P-n*dd,n)
        while f((np.c_[(r+.008)*np.cos(t_),(r+.008)*np.sin(t_),0*t_+.010,0*t_+1]@T.T)[:,:3],'WHF').max()>-.010 and dd<.16: dd+=.004; T=ax(P-n*dd,n)
        c=P-n*dd
        m=Mesh(); V,F,N=lathe([(r+.006,.004),(r+.004,.008),(r,.006),(r*.97,-.004),(r*.80,-dep*.45),(r*.5,-dep*.85),(.012,-dep)],56,'z',deg=50); m.add(V,F,'chrome',N)
        V,F,N=lathe([(0,lens_r*.28-dep*.30),(lens_r*.5,lens_r*.24-dep*.30),(lens_r*.85,lens_r*.10-dep*.30),(lens_r,-dep*.30-.004)],40,'z',deg=60); O.setdefault(name,Mesh()).merge(Mesh().add(V,F,mt,N),T)
        V,F,N=lathe([(lens_r,-dep*.30-.004),(lens_r+.005,-dep*.30),(lens_r+.004,-dep*.6)],36,'z'); m.add(V,F,'satin_d',N); HL.merge(m,T)
    bowl((99.5,342),.075,.075,'led_low','L_Low_R',.040); bowl((115.5,350),.042,.05,'fog','L_High_R',.024)
    V=None
    O['L_IndFront_R']=el(fr,[(82,316.5),(90,315),(97,320),(91,326.5),(83,325)],'ind',-.020,.014,'WHF',FC).merge(el(fr,[(83.5,328),(88,327.5),(90.5,333),(88.5,340),(85.5,337)],'ind',-.022,.012,'WHF',FC))
    O['L_DRL_R']=el(fr,[(98,321.5),(103,322.5),(113,333),(110,334),(101,329)],'drl',-.030,.012,'WHF',FC)
    # ================= mirrored statics =================
    part('Body').merge(both).merge(both.mirrored())
    for n in('Door_FR','Glass_FR','Slide_R','Glass_SR'): O[n[:-1]+'L']=O[n].mirrored()
    for n in[k for k in list(O) if k.endswith('_R') and k[:-1]+'L' not in O and k not in('Bumper_R',)]: O[n[:-1]+'L']=O[n].mirrored()
    return O
