"""16 inch silver steel wheel with 16 round holes, black hub cap, 235/65 R16 C tyre"""
from geo import *; import glyphs as G
R0=.369
def text_mesh(s,size=.03,font=None,align='CENTER',res=4):
    import bpy
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.align_x=align; c.resolution_u=res
    if font: c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o)
    d=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(d).to_mesh(); me.calc_loop_triangles()
    V=np.array([v.co[:] for v in me.vertices]); F=np.array([t.vertices[:] for t in me.loop_triangles]); bpy.data.objects.remove(o); return V[:,:2],F
def rot2(p,a): c,s=math.cos(a),math.sin(a); p=np.asarray(p,float); return np.c_[p[:,0]*c-p[:,1]*s,p[:,0]*s+p[:,1]*c]
def star(R,mat='chrome',ring=.055,h=.10,rw=None):
    """three pointed star with ridged arms inside a ring, in the xy plane facing +z"""
    M=Mesh(); a=np.radians(90+np.arange(6)*60); r=np.where(np.arange(6)%2==0,R*(1-ring*.6),R*.135); P=np.c_[r*np.cos(a),r*np.sin(a)]
    V=[(0,0,h*R)]+[(x,y,(.035*R if i%2==0 else .012*R)) for i,(x,y) in enumerate(P)]+[(x,y,-.03*R) for x,y in P]; F=[]
    for i in range(6): j=(i+1)%6; F+=[(0,1+i,1+j),(1+i,7+i,7+j),(1+i,7+j,1+j)]
    V,F,N=autosmooth(np.array(V,float),np.array(F),5); M.add(V,F,mat,N)
    rw=rw or ring; V,F,N=lathe([(R*(1+rw*math.cos(t)),R*ring*1.1*math.sin(t)) for t in np.linspace(0,2*math.pi,15)],72,'z',deg=60); M.add(V,F,mat,N); return M
def build():
    """wheel local space: axis y (outer face +y), x/z in the wheel plane. Right-hand wheel."""
    W=Mesh(); H=Mesh(); toW=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1.]])
    def put(V,F,N,mat,y=0): W.merge(Mesh().add(V,F[:,::-1],mat,N),toW@T_((0,0,y)))
    # ---- carcass
    p=[(.2130,.088),(.2190,.0985),(.2270,.1055),(.2330,.1072),(.2345,.1090),(.245,.1125),(.262,.1165),(.280,.1185),(.297,.1180),(.312,.1155),(.3125,.1166),(.3148,.1164),(.3155,.1146),(.328,.1105),(.339,.1050),(.349,.0985),(.3565,.0915),(.3585,.080),(.3592,.05),(.3595,0)]
    p=p+[(r,-y) for r,y in p[::-1][1:]]; V,F,N=lathe(p,128,'y',deg=28); W.add(V,F,'tyre',N)
    crown=lambda y:R0-.0025*(np.abs(y)/.09)**3-.011*np.clip((np.abs(y)-.086)/.02,0,2)**1.6
    npt=68; L=2*math.pi/npt*R0; Bk=[]
    def zig(y0,y1,s0,s1,amp,sh,n=7):
        q=[(s0*L+sh+amp*math.sin(k*math.pi*2.),y0+(y1-y0)*k) for k in np.linspace(0,1,n)]+[(s1*L+sh+amp*math.sin(k*math.pi*2.),y0+(y1-y0)*k) for k in np.linspace(1,0,n)]; return np.array(q)
    for y0,y1,sh in((-.0145,.0145,0),(.0205,.0520,.3),(-.0520,-.0205,.6)): Bk+=[(zig(y0,y1,.02,.49,.0022,sh*L),.0090),(zig(y0,y1,.52,.99,.0022,sh*L),.0090)]
    for s,sh in((1,.15),(-1,.65)):
        q=zig(s*.0585,s*.1065,.05,.94,.0012,sh*L); Bk.append((q,.0095))
    for q,h in Bk:
        V,F,N=extrude(q,h,.0010,1,back=False)
        for i in range(npt):
            th=V[:,0]/R0+i*2*math.pi/npt; r=crown(V[:,1])-h+V[:,2]; P=np.c_[r*np.cos(th),V[:,1],r*np.sin(th)]
            NN=np.c_[N[:,2]*np.cos(th)-N[:,0]*np.sin(th),N[:,1],N[:,2]*np.sin(th)+N[:,0]*np.cos(th)]
            a,b,c=P[F[0]]; W.add(P,F if np.cross(b-a,c-a)@NN[F[0]].sum(0)>0 else F[:,::-1],'tyre',NN)
    def sidetext(s,ang,size,r=.279,k=1.12):
        V,F=text_mesh(s,size); V=V*[k,1]; th=math.radians(ang)-V[:,0]/r; q=r-size*.35+V[:,1]; y=np.interp(q,[.245,.262,.280,.297,.312],[.1125,.1165,.1185,.1180,.1155])+.0007
        P=np.c_[q*np.cos(th),y,q*np.sin(th)]; N=np.tile([0,1.,0],(len(P),1)); a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; W.add(P,np.where((np.cross(b-a,c-a)[:,1]<0)[:,None],F[:,::-1],F),'tyre_txt',N)
    sidetext('VanContact',90,.030); sidetext('Continental',270,.030); sidetext('235/65 R16 C',0,.021); sidetext('115/113R  M+S',180,.017)
    for k in range(150): V,F,N=rbox((.0011,.0010,.007),.0004,1,(0,.1160,.3075)); W.merge(Mesh().add(V,F,'tyre',N),T_(r=(0,k*2.4,0)))
    # ---- steel rim
    rim=[(.2065,.0990),(.2130,.1040),(.2185,.1060),(.2225,.1045),(.2240,.1010),(.2225,.0975),(.2190,.0965)]
    V,F,N=lathe(rim+[(.2130,.090),(.2125,.060),(.196,.035),(.193,-.03),(.2125,-.062),(.2140,-.092),(.2225,-.0985),(.2235,-.103),(.218,-.105),(.2115,-.098),(.2085,-.064),(.189,-.034),(.189,.033),(.2035,.052),(.2060,.066),(.2050,.092),(.2065,.0990)],128,'y',deg=42); W.add(V,F,'rim_alu',N)
    FR=[.100,.112,.122,.135,.148,.156,.163,.170,.178,.186,.194,.2005,.2045]; FY=[.0560,.0585,.0660,.0745,.0770,.0765,.0745,.0710,.0660,.0600,.0545,.0505,.0490]
    face=lambda r:pchip(FR,FY,r)
    hol=[np.c_[.1755+.0128*np.cos(t),.0122*np.sin(t)] for t in[np.linspace(0,2*math.pi,24,endpoint=False)]][0]; A=2*math.pi/16; hs=[rot2(hol,i*A) for i in range(16)]
    g=np.vstack([np.c_[r*np.cos(a),r*np.sin(a)] for k,r in enumerate(np.arange(.108,.203,.0062)) for a in[np.linspace(0,2*math.pi,int(2*math.pi*r/.0066),endpoint=False)+k*.4]])
    kp=np.ones(len(g),bool)
    for q in hs: kp&=~pip(g,q)&(pdist(g,q)>.0024)
    rings=[rot2(circle(.0158,26)+[.1755,0],i*A) for i in range(16)]; g=g[kp]; kp=np.min([pdist(g,q) for q in rings],0)>.0016; g=np.vstack([g[kp]]+rings)
    pts,F,_=cdt([circle(.2045,140),circle(.100,80)[::-1]]+[q[::-1] for q in hs],g)
    def fy(p): 
        r=np.hypot(p[:,0],p[:,1]); d=np.min([np.hypot(p[:,0]-.1755*math.cos(i*A),p[:,1]-.1755*math.sin(i*A)) for i in range(16)],0); return face(r)-.0030*smooth(.0162,.0125,d)
    e=1e-3; y=fy(pts); gx=(fy(pts+[e,0])-fy(pts-[e,0]))/(2*e); gz=(fy(pts+[0,e])-fy(pts-[0,e]))/(2*e); N=nrm(np.c_[-gx,np.ones(len(pts)),-gz]); V=np.c_[pts[:,0],y,pts[:,1]]
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; F=np.where((np.cross(b-a,c-a)[:,1]<0)[:,None],F[:,::-1],F); W.add(V,F,'rim_alu',N); W.add(V-[0,.0045,0],F[:,::-1],'rim_alu',-N)
    for q in hs:
        c=q.mean(0); y=fy(q); n=len(q); V=np.vstack([np.c_[q[:,0],y,q[:,1]],np.c_[q[:,0],y-.006,q[:,1]]]); i=np.arange(n); j=(i+1)%n; F=np.vstack([np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)]); d=np.array([c[0],0,c[1]])-V; d[:,1]=0; N=nrm(d)
        a,b,cc=V[F[:,0]],V[F[:,1]],V[F[:,2]]; s=np.einsum('ij,ij->i',np.cross(b-a,cc-a),N[F].sum(1)); W.add(V,np.where((s<0)[:,None],F[:,::-1],F),'rim_alu',N)
    # ---- hub cap : wide black cap with a stepped centre and a faint star
    V,F,N=lathe([(.1145,.0560),(.1150,.0640),(.1135,.0700),(.1090,.0745),(.100,.0785),(.085,.0815),(.062,.0835),(.0605,.0835),(.0592,.0815),(.0560,.0815),(.0545,.0832),(.040,.0838),(0,.0840)],96,'y',deg=26); W.add(V,F,'black',N)
    st=star(.036,'clad',.05,.05); W.merge(st,T_((0,.0838,0))@np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])@np.diag([1,1,1,1.]))
    for k in range(6):
        a=k*math.pi/3+.3; V,F,N=rbox((.016,.003,.006),.0012,2,(.0955,.0800,0)); W.merge(Mesh().add(V,F,'black',N),T_(r=(0,math.degrees(a),0)))
    V,F,N=tube(np.array([(.198,.052,.0),(.197,.066,.0),(.194,.082,.0)]),.0042,10); W.merge(Mesh().add(V,F,'black',N),T_(r=(0,11.25,0)))
    V,F,N=lathe([(0,.045),(.100,.045),(.103,.040),(.103,.012),(0,.012)],48,'y'); W.add(V,F,'steel',N)
    # ---- brake disc, hub, caliper
    V,F,N=lathe([(.095,.020),(.101,.020),(.1015,.0135),(.150,.0135),(.151,.012),(.151,.004),(.143,.003),(.143,-.003),(.151,-.004),(.151,-.012),(.150,-.0135),(.095,-.0135)],72,'y'); W.add(V,F,'disc',N)
    a=np.radians(np.linspace(-26,26,12)); prof=np.array([(.100,.034),(.152,.036),(.166,.028),(.166,-.040),(.152,-.050),(.108,-.050),(.108,-.017),(.1535,-.017),(.1535,.0165),(.100,.0165)])
    V,F,N=loft([np.c_[prof[:,0]*math.cos(t),prof[:,1],prof[:,0]*math.sin(t)] for t in a],deg=30); H.add(V,F,'caliper',N)
    for z in(-.035,.035): V,F,N=lathe([(0,-.075),(.022,-.073),(.024,-.05),(.024,-.04)],20,'y'); H.add(V+[.130,0,z],F,'caliper',N)
    V,F,N=lathe([(0,-.09),(.05,-.085),(.065,-.05),(.09,-.022),(.140,-.020),(.140,-.0185),(0,-.0185)],36,'y'); H.add(V,F,'black',N)
    V,F,N=lathe([(.017,-.30),(.017,-.12),(.034,-.11),(.038,-.085),(0,-.08)],20,'y'); H.add(V,F,'black',N)
    return {'Wheel':W,'Hub':H}
