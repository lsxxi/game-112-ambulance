"""Final assembly: cached part meshes -> livery UVs -> named hierarchy with real hinge origins -> models/ambulans.glb + models/ambulans.json
   run: blender -b --factory-startup -P build.py -- <cache dir>"""
import sys,os,pickle,json,time; sys.path.insert(0,'.'); t0=time.time()
import bl,bpy,numpy as np; from geo import *; from surface import W,Hc,WB
SP=sys.argv[-1]; P={}; TK,RW=.845,.369
for m in('exterior','details','wheels','inner','cabin','patient'): P.update(pickle.load(open(f'{SP}/cache_{m}.pkl','rb')))
bl.reset(); used=set(); meta={}; flips=0
def g2(v): return [float(v[1]),float(v[2]),float(v[0])]          # car -> Godot (x right, y up, -z forward)
R=np.array([[0,1,0],[-1,0,0],[0,0,1.]])                          # car -> Blender world so that glTF -Z is forward
def turn(M,T=None):
    o=Mesh().merge(M,T); 
    T4=np.eye(4); T4[:3,:3]=R; o=Mesh().merge(o,T4)
    V,N,F,mi,UV=o.get(); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); b=np.einsum('ij,ij->i',fn,N[F].sum(1))<0; global flips; flips+=int(b.sum())
    F=np.where(b[:,None],F[:,::-1],F); area=np.linalg.norm(fn,axis=1)>1e-12; F=F[area]; q=Mesh(); q.V,q.N,q.F,q.M,q.UV,q.n=[V],[N],[F],[m for m,k in zip(mi,area) if k],[UV],len(V); return q
def tess(M,L=.075):
    """split long edges so that the per-vertex occlusion has enough resolution on big flat trim parts"""
    V,N,F,mi,UV=M.get(); mi=np.array(mi)
    for _ in range(3):
        e=np.sort(np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1).reshape(-1,2),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.reshape(-1,3)
        lg=np.linalg.norm(V[u[:,0]]-V[u[:,1]],axis=1)>L
        if not lg.any(): break
        id_=np.full(len(u),-1); id_[lg]=np.arange(lg.sum())+len(V); k=u[lg]
        V=np.vstack([V,V[k].mean(1)]); N=np.vstack([N,nrm(N[k].sum(1)+1e-9)]); UV=np.vstack([UV,UV[k].mean(1)])
        m=id_[inv]; c=(m>=0).sum(1); out=[F[c==0]]; om=[mi[c==0]]
        a,b,d=F.T; p,q,r=m.T
        s=c==3; out+=[np.c_[a,p,r][s],np.c_[p,b,q][s],np.c_[r,q,d][s],np.c_[p,q,r][s]]; om+=[mi[s]]*4
        for j in range(3):
            A,B,D=F[:,j],F[:,(j+1)%3],F[:,(j+2)%3]; P_,Q_,R_=m[:,j],m[:,(j+1)%3],m[:,(j+2)%3]
            s=(c==1)&(P_>=0); out+=[np.c_[A,P_,D][s],np.c_[P_,B,D][s]]; om+=[mi[s]]*2
            s=(c==2)&(R_<0); out+=[np.c_[P_,B,Q_][s],np.c_[A,P_,Q_][s],np.c_[A,Q_,D][s]]; om+=[mi[s]]*3
        F=np.vstack(out); mi=np.concatenate(om)
    o=Mesh(); o.V,o.N,o.F,o.M,o.UV,o.n=[V],[N],[F],list(mi),[UV],len(V); return o

def pack(V,N,F,mi,UV): u,i=np.unique(F,return_inverse=True); o=Mesh(); o.V,o.N,o.F,o.M,o.UV,o.n=[V[u]],[N[u]],[i.reshape(-1,3)],list(mi),[UV[u]],len(u); return o
def split(M,keep):
    """triangles chosen by keep(centre, material) -> own mesh; returns (chosen, rest)"""
    V,N,F,mi,UV=M.get(); mi=np.array(mi); k=keep(V[F].mean(1),mi); return pack(V,N,F[k],mi[k],UV),pack(V,N,F[~k],mi[~k],UV)
# livery projections: reference pixel rectangle of every texture (tools/ambulans/livery.py) and car point -> pixel
RECT=dict(L=(95,498,735,708),R=(95,498,735,708),B=(437,140,685,388),F=(100,107,300,182),H=(100,288,300,322))
PX=dict(L=lambda V:(212+104.2*V[:,0],772-104.2*V[:,2]),R=lambda V:(830-212-104.2*V[:,0],772-104.2*V[:,2]),B=lambda V:(561+132*V[:,1],450-132*V[:,2]),F=lambda V:(200-133.5*V[:,1],453-133.5*V[:,2]),H=lambda V:(200-133.5*V[:,1],453-133.5*V[:,2]))
def livery(M,k,mats=('paint','glass_d')):
    a,b=split(M,lambda c,m:np.isin(m,mats)); 
    if not a.n: return M
    V,N,F,mi,UV=a.get(); x,y=PX[k](V); r=RECT[k]; UV=np.c_[(x-r[0])/(r[2]-r[0]),1-(y-r[1])/(r[3]-r[1])]
    o=pack(V,N,F,[m+'_'+k for m in mi],UV); return o.merge(b) if b.n else o
for s in 'RL':
    for n in('Door_F','Slide_','Glass_S'): P[n+s]=livery(P[n+s],s)
    for n in('Door_B','Glass_B'): P[n+s]=livery(P[n+s],'B')
P['Cap']=livery(P['Cap'],'F'); P['Header']=livery(P['Header'],'F'); P['Hood']=livery(P['Hood'],'H'); 
V,N,F,mi,UV=P['Body'].get(); c=V[F].mean(1); fn=nrm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); m=np.array(mi)=='paint'; sd=m&(np.abs(fn[:,1])>.45)&(np.abs(c[:,1])>.60)&(c[:,2]<2.12); mi=np.array(mi); A=pack(V,N,F[sd&(c[:,1]>0)],mi[sd&(c[:,1]>0)],UV); B=pack(V,N,F[sd&(c[:,1]<0)],mi[sd&(c[:,1]<0)],UV); C=pack(V,N,F[~sd],mi[~sd],UV); P['Body']=Mesh().merge(C).merge(livery(A,'R')).merge(livery(B,'L'))
# door mirrors: every pane becomes its own node so that it can carry a live picture
for s in 'RL':
    g,P['Mirror_'+s]=split(P['Mirror_'+s],lambda c,m:m=='mirror'); P['MirU_'+s],P['MirD_'+s]=split(g,lambda c,m:c[:,2]>1.403)
def merged(names):
    o=Mesh()
    for n in names:
        if n in P: o.merge(P[n]); used.add(n)
        else: print('missing',n)
    return o
root=bl.empty('Ambulans',(0,0,0))
def grp(name,piv): return bl.empty(name,R@np.asarray(piv,float),root)
def put(name,M,parent=root,piv=(0,0,0)):
    if name in('Int','Steering'): M=tess(M,.10)
    if name in('Pat','PatFit'): M=tess(M,.16)
    return bl.obj(name,turn(M),parent,R@np.asarray(piv,float))
both=lambda *n:[a+s for a in n for s in('R','L')]
put('Ext',merged(['Body','Fascia','Grille','Cap','Frit','Cowl','Roof','Header','Bumper_F','Bumper_R','Lightbars','Flash_FL','Flash_RL','Flash_RL2','Markers','Hinges','Grille_star','Antenna','Vent','Flaps','Step']+both('TailLamp_','HeadLamp_')))
put('Lenses',merged(both('TailLens_','HeadLens_')+['Brake3_lens'])); put('Lens_Bar',merged(['Bar_Lens'])); put('Glass_Windshield',merged(['Glass_Windshield']))
put('Int',merged(['Dash','Console','Seats','EmPanel','RoofBits'])); put('Pat',merged(['Struct','Floor','Partition'])); put('PatFit',merged(['PatLeft','PatTower','PatBits','PatSeats','PatRails','PatCeil'])); put('Stretcher',merged(['Stretcher']))
put('Under',merged(['Under'])); put('Engine',merged(['Engine']))
for n in('MirrorIn','ScreenRadio','ScreenCluster','ScreenMon','ScreenMon2','BtnSiren','L_PanelLed','L_Dome','L_Cabin','L_Brake3','L_Marker_L','L_AlleyF','L_AlleyR','L_BcnAR','L_BcnAL','L_BcnBR','L_BcnBL','L_BcnS_FL','L_BcnS_RL','L_BcnS_RL2'): put(n,merged([n]))
for n in both('L_Tail_','L_Brake_','L_IndRear_','L_Rev_','L_DRL_','L_IndFront_','L_Low_','L_High_'): put(n,merged([n]))
# hinged and sliding groups
HG=dict(Hood=((.05,0,1.36),['Hood','Hood_in','Hood_badge'],[]))
for s,sg in(('R',1),('L',-1)):
    HG['Door_F'+s]=((.262,sg*.925,1.),[f'Door_F{s}',f'Door_F{s}_in',f'Mirror_{s}'],[f'Glass_F{s}',f'L_IndMirror_{s}',f'MirLens_{s}',f'MirU_{s}',f'MirD_{s}'])
    HG['Slide_'+s]=((2.1,sg*.95,1.2),[f'Slide_{s}',f'Slide_{s}_in']+(['Flash_SL'] if s=='L' else []),[f'Glass_S{s}']+(['L_BcnS_SL'] if s=='L' else []))
    HG['Door_B'+s]=((4.862,sg*.945,1.2),[f'Door_B{s}',f'Door_B{s}_in',f'Door_B{s}_hw'],[f'Glass_B{s}']+(['L_Plate'] if s=='L' else []))
for k,(pv,fix,sub) in HG.items():
    g=grp('P_'+k,pv); put(k,merged(fix),g,pv)
    for n in sub: put(n,merged([n]),g,pv)
    meta[k]=dict(pivot=g2(pv))
for n in('Wiper_1','Wiper_2','Steering'):
    m=P[n]; used.add(n); put(n,m,root,m.piv); meta[n]=dict(pivot=g2(m.piv),axis=g2(m.axis))
# wiper sweep tables: rotation about the spindle plus the small tilt/roll that keeps the rubber on the curved glass
from mathutils import Quaternion,Vector
from surface import f,grad
def sweep_table(m,use,amax,step=3,tilt=6):
    ax=nrm(np.asarray(m.axis,float)); pv=np.asarray(m.piv,float); V,N,F,mi,UV=m.get(); mi=np.array(mi); B=V[np.unique(F[mi=='dark'])]-pv; B=B[::5]
    d=nrm(B.mean(0)-ax*(B.mean(0)@ax)); sg=1 if np.cross(ax,d)[2]>0 else -1; out=[]; w=np.zeros(3); e1=nrm(np.cross(ax,[.3,.9,.2])); e2=np.cross(ax,e1)
    dist=lambda P:(lambda n:f(P,use)/np.maximum(np.linalg.norm((f(P+[[1e-3,0,0]],use)-f(P-[[1e-3,0,0]],use),f(P+[[0,1e-3,0]],use)-f(P-[[0,1e-3,0]],use),f(P+[[0,0,1e-3]],use)-f(P-[[0,0,1e-3]],use)),axis=0)/2e-3,1e-6))(0)
    ref=dist(B+pv); err=0
    rot=lambda v:np.array((Quaternion(Vector(v).normalized(),float(np.linalg.norm(v))) if np.linalg.norm(v)>1e-9 else Quaternion()).to_matrix())
    for a in np.arange(0,amax+.1,step):
        Q=rot(ax*sg*math.radians(a)); D=B@Q.T
        for _ in range(tilt):
            P=D@rot(w).T; e=dist(P+pv)-ref; J=np.array([(dist(D@rot(w+u*1e-3).T+pv)-ref-e)/1e-3 for u in(e1,e2)]).T
            w=w-np.linalg.lstsq(J,e,rcond=None)[0]@np.array([e1,e2])
        P=D@rot(w).T; err=max(err,np.abs(dist(P+pv)-ref).max()); raw=np.abs(dist(D+pv)-ref).max()
        q=__import__('mathutils').Matrix((rot(w)@Q).tolist()).to_quaternion(); out.append([round(c,5) for c in(q.y,q.z,q.x,q.w)])
    # what the rigid motion leaves over is taken up by the flexing blade: offsets along the spindle axis at 12 radii
    rr=np.linalg.norm(B-np.outer(B@ax,ax),axis=1); bins=np.linspace(rr.min(),rr.max(),12); ii=np.array([np.abs(rr-r).argmin() for r in bins]); fx=[]; ref_=ref[ii]; worst=0
    for q_ in out:
        Mq=np.array(Quaternion((q_[3],q_[2],q_[0],q_[1])).to_matrix()); X_=B[ii]@Mq.T+pv; d_=np.zeros(12)
        for _ in range(4): e=dist(X_+d_[:,None]*ax)-ref_; g=(dist(X_+(d_[:,None]+1e-3)*ax)-ref_-e)/1e-3; d_=d_-e/np.where(np.abs(g)<.2,.2,g)
        worst=max(worst,np.abs(dist(X_+d_[:,None]*ax)-ref_).max()); fx.append([round(float(v),5) for v in d_])
    print('wiper',use,'rigid gap mm',round(err*1000,1),'after flex mm',round(worst*1000,2)); return dict(step=step,q=out,err=err,flex=fx,axis=g2(ax*sg),ref=g2(d),len=[float(np.linalg.norm(B-np.outer(B@ax,ax),axis=1).min()),float(np.linalg.norm(B-np.outer(B@ax,ax),axis=1).max())])
for n,use,am in(('Wiper_1','WH',88),('Wiper_2','WH',80)): meta[n]['table']=sweep_table(P[n],use,am,3,1)
# wheels: hub (steers) + wheel (spins)
used|={'Wheel','Hub'}; meta['wheels']={}
for n in('Wheel','Hub'):
    M=P[n]; ob={}
    for s,sg in(('R',1),('L',-1)): ob[s]=turn(M,np.diag([1,sg,1,1.]))
    for ax,x in(('F',0.),('R',WB)):
        for s,sg in(('R',1),('L',-1)):
            c=np.array([x,sg*TK,RW]); nm=f'{n}_{ax}{s}'; k=[o for o in bpy.data.objects if o.name==f'{n}_F{s}']
            if k: o=bpy.data.objects.new(nm,k[0].data); bpy.context.scene.collection.objects.link(o); o.parent=root
            else: o=bl.obj(nm,ob[s],root)
            o.location=R@c; meta['wheels'][ax+s]=g2(c)
if 'json' in sys.argv: json.dump({**meta,'wheels':{'FR':[TK,RW,0],'FL':[-TK,RW,0],'RR':[TK,RW,WB],'RL':[-TK,RW,WB]}},open('../../models/ambulans.json','w'),indent=1); sys.exit()
# ---------- ambient occlusion baked into vertex colours (GPU) ----------
tb=time.time(); sc=bpy.context.scene; sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
if pr is None: bpy.ops.preferences.addon_enable(module='cycles'); pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=48; w_=bpy.data.worlds.new('w'); sc.world=w_; w_.light_settings.distance=6.0
sc.render.bake.target='VERTEX_COLORS'
ms=[o for o in bpy.data.objects if o.type=='MESH']; clear=lambda o:o.name.startswith(('Glass','Lens','MirLens')); rolling=lambda o:o.name.startswith(('Wheel','Hub'))
for o in ms:
    a=o.data.color_attributes.get('AO') or o.data.color_attributes.new('AO','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.ones(len(o.data.vertices)*4,np.float32)); o.data.color_attributes.active_color=a; o.data.color_attributes.render_color_index=0
import hashlib
key=lambda o:o.name+hashlib.md5(np.array([c for v in o.data.vertices for c in v.co] if len(o.data.vertices)<50 else np.frombuffer((lambda b:(o.data.vertices.foreach_get('co',b),b.tobytes())[1])(np.zeros(len(o.data.vertices)*3,np.float32)),np.uint8)).tobytes()).hexdigest()
CF=SP+'/ao_cache.pkl'; FULL='full' in sys.argv or not os.path.exists(CF); AO={} if FULL else pickle.load(open(CF,'rb')); KEY={o.name:key(o)+('5' if o.name.startswith(('Door','Slide')) else '2') for o in ms}      # unchanged meshes keep their occlusion, "full" bakes everything
smooth_=lambda v:np.clip((v-.05)/.35,0,1)
def bake(sel,vis):
    sel=[o for o in sel if KEY[o.name] not in AO]
    if not sel: return
    tb_=time.time()
    for o in ms: o.hide_render=o not in vis; o.select_set(o in sel)
    bpy.context.view_layer.objects.active=sel[0]; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); print('baked',len(sel),'%.1fs'%(time.time()-tb_))
solid=[o for o in ms if not clear(o)]
N_=lambda *n:[bpy.data.objects[k] for k in n]
stat=[o for o in solid if not o.name.startswith('Hub')]
INN=('Int','Pat','PatFit','Stretcher','Steering','MirrorIn','ScreenRadio','ScreenCluster','ScreenMon','ScreenMon2','BtnSiren','L_PanelLed','L_Dome','L_Cabin')
bake([o for o in solid if not rolling(o) and o.name not in('Engine','Hood') and o.name not in INN],stat)
w_.light_settings.distance=.55; bake([o for o in solid if o.name in INN],[o for o in stat if o.name in INN]); w_.light_settings.distance=6.0      # rooms: only the near surroundings count
bake(N_('Engine'),[o for o in stat if o.name!='Hood']); bake(N_('Hood'),N_('Hood'))
for s in 'RL': bake([bpy.data.objects['Wheel_F'+s],bpy.data.objects['Hub_F'+s]],[bpy.data.objects['Wheel_F'+s],bpy.data.objects['Hub_F'+s]])
def rd_(o,f,m): b=np.zeros(m*3 if f!='AO' else m*4,np.float32); (o.data.color_attributes['AO'].data.foreach_get('color',b) if f=='AO' else o.data.vertices.foreach_get(f,b)); return b
# room side of the doors: seen with the door open, so only the door itself shades it
ds=[o for o in solid if o.name.startswith(('Door','Slide')) and KEY[o.name] not in AO]; a0={o.name:rd_(o,'AO',len(o.data.vertices)) for o in ds}; w_.light_settings.distance=.35
for o in ds:
    m=len(o.data.vertices); bake([o],[o]); a1=rd_(o,'AO',m); nn=rd_(o,'normal',m).reshape(-1,3)@R; inw=-nn[:,0] if o.name.startswith('Door_B') else nn[:,1]*(1 if o.name.endswith('L') else -1)
    k=np.repeat(smooth_(inw),4); o.data.color_attributes['AO'].data.foreach_set('color',(a0[o.name]*(1-k)+a1*k).astype(np.float32))
w_.light_settings.distance=6.0
def soften(o,cell=.035):
    """average the noisy per-vertex occlusion over neighbours that face the same way"""
    me=o.data; n=len(me.vertices); co=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); nr=np.zeros(n*3,np.float32); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
    c=np.zeros(n*4,np.float32); a=me.color_attributes['AO'].data; a.foreach_get('color',c); c=c.reshape(-1,4); ao=c[:,0]; kd=np.round(nr*1.4).astype(np.int64); mi_=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi_); lt=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); lv=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); vm=np.zeros(n,np.int64); vm[lv]=np.repeat(mi_,lt); kd=np.c_[kd,vm]; acc=np.zeros(n)
    for sh in range(6):
        k=np.floor(co/cell+np.array([.0,.37,.71])*sh+sh*.166).astype(np.int64); _,i=np.unique(np.c_[k,kd],axis=0,return_inverse=True); i=i.ravel(); m=np.bincount(i,ao)/np.bincount(i); acc+=m[i]/6
    c[:,:3]=acc[:,None]; a.foreach_set('color',c.ravel())
for o in ms:
    if KEY[o.name] in AO: continue
    if o.name in('Int','Steering','Pat','PatFit','Stretcher') or o.name.startswith(('Door','Slide')): soften(o)
for o in ms:
    c=o.data.color_attributes['AO'].data; k=KEY[o.name]
    if k in AO: c.foreach_set('color',np.repeat(AO[k],4).astype(np.float32))
    else: b=np.zeros(len(c)*4,np.float32); c.foreach_get('color',b); AO[k]=b[::4].astype(np.float16)
pickle.dump({k:v for k,v in AO.items() if k in KEY.values()},open(CF,'wb'),-1)
o=bpy.data.objects['Ext']; n=len(o.data.vertices); q=np.zeros(n*3,np.float32); o.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); a_=o.data.color_attributes['AO'].data; c=np.zeros(n*4,np.float32); a_.foreach_get('color',c); c=c.reshape(-1,4)
gx,gy,gz=(q@np.array(R)[:3,:3]).T; m_=(np.abs(gy)<.86)&(gx>-.21)&(gx-.205*gy**2<-.05)&(gz>1.33)&(gz<1.47); print('cowl vertices relit',m_.sum()); c[m_,:3]=np.maximum(c[m_,:3],.6); nv=np.zeros(n*3,np.float32); o.data.vertices.foreach_get('normal',nv); ny=np.abs((nv.reshape(-1,3)@np.array(R)[:3,:3])[:,1])
for xw in(0.,WB): m_=(np.abs(gy)>.84)&(ny>.55)&(np.hypot(gx-xw,gz-.369)<.66)&(gz>.33); c[m_,:3]=np.maximum(c[m_,:3],.88)      # wheel arch lips: no triangle shaped shadows
a_.foreach_set('color',c.ravel())      # the cowl is lit when the bonnet is open
for o in ms: o.hide_render=False; o.select_set(False)
for n in('Ext','Int','Pat','PatFit','Under','Engine','Door_FL','Hood','Wheel_FR'):
    a=bpy.data.objects[n].data; c=np.zeros(len(a.vertices)*4,np.float32); a.color_attributes['AO'].data.foreach_get('color',c); c=c[::4]; print('AO',n,'mean',c.mean().round(3),'p10',np.percentile(c,10).round(3),'p90',np.percentile(c,90).round(3))
print('bake total %.1fs, assembled at %.1fs'%(time.time()-tb,tb-t0))
left=set(k for k in P if P[k].n)-used; print('UNUSED PARTS:',left)
tri={}
for o in bpy.data.objects:
    if o.type=='MESH': tri[o.name]=len(o.data.polygons)
print('tris total',sum(tri.values()),'winding fixed',flips)
out='../../models'; os.makedirs(out,exist_ok=True)
json.dump(meta,open(out+'/ambulans.json','w'),indent=1)
import logging; logging.disable(logging.INFO); te=time.time()
bpy.ops.export_scene.gltf(filepath=out+'/ambulans.glb',export_format='GLB',export_yup=True,export_apply=False,export_animations=False,export_cameras=False,export_lights=False,export_tangents=False,export_materials='EXPORT',export_normals=True,export_texcoords=True,export_extras=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
print('export %.1fs'%(time.time()-te)); print('exported %.1fs %.1f MB'%(time.time()-t0,os.path.getsize(out+'/ambulans.glb')/1e6))
