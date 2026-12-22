"""Game version for hitman-gta: groups like the old ambulance, stretcher as its own model with scissor legs, far LODs.
   run: blender -b --factory-startup -P oyun.py -- <out dir>"""
import bpy,sys,os,time,numpy as np,bmesh; from mathutils import Matrix
DY,YC=-.405,.010; t0=time.time(); OUT=sys.argv[-1]; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('../../models/ambulans.glb'),merge_vertices=False)
D=bpy.data.objects; print('import %.1fs'%(time.time()-t0))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def empty(n,par=None): o=link(D.new(n,None)); o.parent=par; return o
root=D['Ambulans']; root.name='Ambulance_Sprinter_112'
G={n:empty(n,root) for n in('VehicleBody','Wheels','Doors','FrontCabin','PatientCompartment','Lighting','Chassis','LOD')}
def group(n):
    if n.startswith(('Wheel_','Hub_')): return 'Wheels'
    if n.startswith(('P_Door','P_Slide')): return 'Doors'
    if n in('Int','Steering','MirrorIn','ScreenRadio','ScreenCluster','BtnSiren','L_PanelLed','L_Dome'): return 'FrontCabin'
    if n in('Pat','PatFit','ScreenMon','ScreenMon2','L_Cabin','Stretcher'): return 'PatientCompartment'
    if n in('Under','Engine'): return 'Chassis'
    if n.startswith(('L_','Lens')): return 'Lighting'
    return 'VehicleBody'
for o in list(root.children):
    if o.name in G: continue
    m=o.matrix_local.copy(); o.parent=G[group(o.name)]; o.matrix_parent_inverse=Matrix(); o.matrix_local=m
def arr(o,tf=None):
    """triangles of an object as arrays: positions, normals, uv, colour, material names"""
    me=o.data; me.calc_loop_triangles(); n=len(me.vertices); co=np.zeros(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    F=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',F); L=np.zeros_like(F); me.loop_triangles.foreach_get('loops',L); mi=np.zeros(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('material_index',mi)
    uv=np.zeros((len(me.loops),2),np.float32); 
    if me.uv_layers: b=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',b); uv=b.reshape(-1,2)
    ca=me.color_attributes[0] if me.color_attributes else None; ao=np.ones(n,np.float32)
    if ca is not None: b=np.zeros(len(ca.data)*4,np.float32); ca.data.foreach_get('color',b); b=b[::4]; ao=b if ca.domain=='POINT' else (lambda r:(np.put(r,np.array([l.vertex_index for l in me.loops]),b),r)[1])(np.ones(n,np.float32))
    M=np.array(o.matrix_world if tf is None else tf@o.matrix_world); co=co@M[:3,:3].T+M[:3,3]
    return co,F.reshape(-1,3),uv[L].reshape(-1,3,2),ao,np.array([me.materials[i].name for i in range(len(me.materials))])[mi]
def vnorm(o):
    me=o.data; b=np.zeros(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',b); li=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); r=np.zeros((len(me.vertices),3),np.float32); r[li]=b.reshape(-1,3); return r
def mesh(name,co,F,uv,ao,mats,par,smooth=38,normals=None):
    me=bpy.data.meshes.new(name); me.from_pydata(co.tolist(),[],F.tolist()); ul=me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',uv.reshape(-1)); names=list(dict.fromkeys(mats.tolist()))
    for k in names: me.materials.append(bpy.data.materials[k])
    ix={k:i for i,k in enumerate(names)}; me.polygons.foreach_set('material_index',np.array([ix[k] for k in mats],np.int32)); c=me.color_attributes.new('AO','FLOAT_COLOR','POINT'); q=np.ones((len(co),4),np.float32); q[:,:3]=ao[:,None]; c.data.foreach_set('color',q.reshape(-1)); me.color_attributes.active_color=c; me.color_attributes.render_color_index=0
    o=link(D.new(name,me)); o.parent=par; return o
bpy.context.view_layer.update()
# ---------- stretcher ----------
st=D['Stretcher']; st.name='st_src'; co,F,uv,ao,mt=arr(st)
# loose parts
from collections import defaultdict
def parts(co,F):
    k=np.round(co*2e4).astype(np.int64); _,i=np.unique(k,axis=0,return_inverse=True); i=i.ravel(); p=np.arange(i.max()+1); f=i[F]
    while True:                                                     # label propagation
        m=np.minimum.reduce([p[f[:,0]],p[f[:,1]],p[f[:,2]]]); q=p.copy()
        for j in range(3): np.minimum.at(q,f[:,j],m)
        q=q[q]
        if (q==p).all(): break
        p=q
    return p[f[:,0]]
lab=parts(co,F); cx,cy,cz=co[:,0],co[:,1],co[:,2]      # Blender world: car R -> (y,-x,z): forward = +Y ... see bl.R
print('stretcher bbox',co.min(0).round(3),co.max(0).round(3))
X=-co[:,1]                                              # car x (to the rear)
kind=np.empty(len(F),object)
for l in np.unique(lab):
    s=lab==l; v=np.unique(F[s]); zl,zh,xl,xh=cz[v].min(),cz[v].max(),X[v].min(),X[v].max(); w=xh-xl; yw=cy[v].max()-cy[v].min()
    if zh<.672 and w>1.5: k='rail'                                  # tray and guide rails belong to the floor of the van
    elif zl>1.02: k='litter'
    elif w>.9 and zh-zl>.18: k='A' if X[v[cz[v].argmax()]]<3.3 else 'B'      # crossed arms
    elif zl>.94 and w<.05 and zh-zl<.06: k='litter'
    elif (zh-zl)>.10 and w>.2 and w<.6 and zh>1.0: k='B'            # gas spring moves with an arm
    else: k='base'
    kind[s]=k
# head section of the mattress with pillow and strap: reclines
for l in np.unique(lab):
    s=lab==l; v=np.unique(F[s])
    if kind[s][0]=='litter' and X[v].max()<2.915 and cz[v].min()>1.08 and (mt[s][0]=='vinyl_k' or (X[v].min()>2.72 and X[v].max()<2.84 and np.abs(co[v][:,0]+.03).max()<.32 and mt[s][0]!='oframe')): kind[s]='head'
# pins of the arms: small round caps at the arm ends
for l in np.unique(lab):
    s=lab==l; v=np.unique(F[s]); c=co[v].mean(0); x=-c[1]; e=np.ptp(co[v],axis=0).max()
    if e<.05 and kind[s][0] in('base','litter') and mt[s][0]=='clad2':
        for a,q in(('A',((2.62,1.075),(3.72,.850))),('B',((3.98,1.075),(2.92,.850)))):
            if min(np.hypot(x-p[0],c[2]-p[1]) for p in q)<.012: kind[s]=a
print({k:int((kind==k).sum()) for k in set(kind)})
C=np.array([.030*-1,-3.33,.62])                         # centre of the frame on the floor, Blender world
sroot=empty('Stretcher'); sroot_loc=C
piv={'head':(0,-(2.905-3.33),1.110-.62),'litter':(0,0,0),'base':(0,0,0),'A':(0,-(2.62-3.33),1.075-.62),'B':(0,-(3.98-3.33),1.075-.62)}
def sub(k): s=kind==k; f=F[s]; u,i=np.unique(f,return_inverse=True); return co[u],i.reshape(-1,3),uv[s],ao[u],mt[s],u
nr=vnorm(st)
for k,n in(('litter','Stretcher_Frame'),('head','Stretcher_Back'),('base','Stretcher_Base'),('A','Stretcher_Arm_A'),('B','Stretcher_Arm_B')):
    c,f,u,a,m,ix=sub(k); p=np.array(piv[k]); o=mesh(n,c-C-p,f,u,np.maximum(a,.35),m,sroot); o.location=p; o.data.normals_split_custom_set_from_vertices(nr[ix])
c,f,u,a,m,ix=sub('rail'); o=mesh('StretcherMount_Rails',c,f,u,np.maximum(a,.35),m,G['PatientCompartment']); o.data.normals_split_custom_set_from_vertices(nr[ix]); 
bpy.data.objects.remove(st)
# ---------- pedals and gear lever move: cut out of the cab ----------
io=D['Int']; co,F,uv,ao,mt=arr(io); nr=vnorm(io); lab=parts(co,F); cary,carx,cz=co[:,0],-co[:,1],co[:,2]; kind=np.full(len(F),'Int',object); _,li=np.unique(lab,return_inverse=True); lo=np.full((li.max()+1,3),1e9); hi=-lo; Q=np.c_[carx,cary,cz]
for j in range(3): np.minimum.at(lo,li,Q[F[:,j]]); np.maximum.at(hi,li,Q[F[:,j]])
PV={'Gear_Lever':(.505,YC-.070,1.025)}
for n,y,z in(('Pedal_Brake',DY+.075,.76),('Pedal_Clutch',DY-.045,.76),('Pedal_Gas',DY+.185,.72)):
    q=(lo[:,0]>.21)&(hi[:,0]<.40)&(lo[:,1]>y-.045)&(hi[:,1]<y+.045)&(lo[:,2]>z-.10)&(hi[:,2]<z+.25); kind[q[li]]=n; PV[n]=(.24,y,z+.22)
q=(lo[:,0]>.42)&(hi[:,0]<.72)&(lo[:,1]>YC-.13)&(hi[:,1]<YC-.01)&(lo[:,2]>.99)&(hi[:,2]>1.10)&(hi[:,2]<1.36); m_=q[li]&np.isin(mt,('leather','chrome','satin','dark')); kind[m_]='Gear_Lever'
mats_=io.data.materials; par=io.parent
for n in('Int','Pedal_Brake','Pedal_Clutch','Pedal_Gas','Gear_Lever'):
    s=kind==n; f=F[s]; print(n,int(s.sum())); u,i=np.unique(f,return_inverse=True); p=np.array([PV[n][1],-PV[n][0],PV[n][2]]) if n in PV else np.zeros(3)
    if n=='Int': io.name='int_src'
    o=mesh(n,co[u]-p,i.reshape(-1,3),uv[s],ao[u],mt[s],par); o.location=p; o.data.normals_split_custom_set_from_vertices(nr[u])
bpy.data.objects.remove(io)
# ---------- far exteriors ----------
import json
KEEP=('paint_L','paint_R','paint_B','paint_F','paint_H','paint','gloss','glass_d_L','glass_d_R','glass_d_B','tyre','rim_alu','lens_red','lens_blue','lens')
def simple(m): return m if m in KEEP else ('gloss' if m.startswith(('glass','lens')) else 'paint' if m in('white','abs','paint_in','paint_d') else 'rim_alu' if m in('chrome','satin','alu','steel','disc','refl_c','refl_w') else 'tyre')
def lod(name,srcs,target,minpart,aomin,weld,opaque):
    cf=os.path.join(os.environ.get('TMP','.'),name+'.lod.npz'); src=os.path.getmtime('../../models/ambulans.glb')
    if os.path.exists(cf) and os.path.getmtime(cf)>src:
        z=np.load(cf,allow_pickle=True); o=mesh(name,z['co'],z['F'],z['uv'],z['ao'],z['mt'],G['LOD']); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=np.radians(40)); print(name,'cached',len(z['F'])); return
    P=[arr(o) for o in srcs]; off=np.cumsum([0]+[len(p[0]) for p in P]); co=np.vstack([p[0] for p in P]); F=np.vstack([p[1]+o for p,o in zip(P,off)]); uv=np.vstack([p[2] for p in P]); ao=np.concatenate([p[3] for p in P]); mt=np.concatenate([p[4] for p in P])
    lab=parts(co,F); _,li=np.unique(lab,return_inverse=True); lo=np.full((li.max()+1,3),1e9); hi=-lo
    for j in range(3): np.minimum.at(lo,li,co[F[:,j]]); np.maximum.at(hi,li,co[F[:,j]])
    big=np.linalg.norm(hi-lo,axis=1)[li]>minpart; vis=ao[F].max(1)>aomin; keep=big&vis; F,uv,mt=F[keep],uv[keep],mt[keep]
    if opaque: mt=np.array([simple('gloss' if m in('glass','lens','glass_c') else m) for m in mt])
    k=np.round(co/weld).astype(np.int64); _,first,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); F=inv[F]; co2=co[first]; ao2=np.zeros(len(first)); np.maximum.at(ao2,inv,ao); ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F,uv,mt=F[ok],uv[ok],mt[ok]
    fs=np.sort(F,1); _,u=np.unique(fs,axis=0,return_index=True); F,uv,mt=F[u],uv[u],mt[u]
    used,i=np.unique(F,return_inverse=True); F=i.reshape(-1,3); o=mesh(name,co2[used],F,uv,ao2[used],mt,G['LOD']); n0=len(F); o.data.validate()
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,target/n0); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False)
    o.data.validate(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=np.radians(40)); q=arr(o); np.savez(cf,co=q[0],F=q[1],uv=q[2],ao=q[3],mt=q[4].astype(str)); print(name,n0,'->',len(o.data.polygons),'%.1fs'%(time.time()-t0))
names=lambda *p:[o for o in D if o.type=='MESH' and o.name.startswith(p) and not o.name.startswith(('LOD','Stretcher'))]
lod('LOD1_Exterior',[D['Ext'],D['Glass_Windshield'],D['Lenses'],D['Lens_Bar'],D['Under']],60000,.05,.02,.0008,False)
allx=[D['Ext'],D['Glass_Windshield'],D['Lenses'],D['Lens_Bar'],D['Hood']]+names('Door_','Slide_','Glass_','Wheel_')
allx=list(dict.fromkeys(allx)); 
lod('LOD2_Exterior',allx,15000,.14,.10,.003,True); lod('LOD3_Exterior',[D['LOD2_Exterior']],3600,.30,.0,.020,True)
def export(objs,path):
    for o in D: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_animations=False,export_cameras=False,export_lights=False,export_tangents=False,export_materials='EXPORT',export_normals=True,export_texcoords=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False); print(path,'%.1f MB'%(os.path.getsize(path)/1e6))
tree=lambda o:[o]+[q for c in o.children for q in tree(c)]
import logging; logging.disable(logging.INFO)
export(tree(sroot),OUT+'/stretcher.glb'); export(tree(root),OUT+'/ambulance_112.glb'); print('done %.1fs'%(time.time()-t0))
