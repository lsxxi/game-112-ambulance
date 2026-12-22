"""Blender side: Mesh -> object, materials, renders"""
import bpy, numpy as np, math
from mathutils import Vector
COL={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,color=(.5,.5,.5),metal=0.,rough=.5,coat=0.,alpha=1.,emit=None,trans=0.):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.03; b.inputs['Alpha'].default_value=alpha
    if trans: b.inputs['Transmission Weight'].default_value=trans
    if emit: b.inputs['Emission Color'].default_value=(*emit[:3],1); b.inputs['Emission Strength'].default_value=emit[3]
    return m
# name: (linear colour, metal, rough, coat, alpha, emission)
MATS=dict(
 paint=((.80,.80,.81),0,.30,1.),copper=((.40,.175,.085),.85,.33,1.),
 abs=((.74,.745,.74),0,.38),abs_d=((.70,.705,.70),0,.42),abs_g=((.36,.37,.38),0,.45),floor_g=((.235,.25,.265),0,.62),rubber=((.016,.0165,.018),0,.78),vinyl=((.72,.125,.010),0,.46),vinyl_k=((.012,.0125,.014),0,.5),rail_y=((.86,.46,.004),0,.32,.4),anth=((.040,.048,.054),0,.5),oframe=((.82,.17,.008),0,.28,.6),led=((.95,.95,.93),0,.4,0,1,(1,1,1,1.5)),medg=((.0,.16,.07),0,.4),medred=((.52,.012,.012),0,.55),bottle=((.72,.73,.73),0,.28,.6),screen_m=((.01,.01,.01),0,.2),net=((.80,.20,.01),0,.8),glass_c=((.10,.13,.15),0,.04,0,.30),box_b=((.10,.26,.52),0,.7),box_y=((.80,.55,.03),0,.7),label=((.9,.9,.9),0,.5),
 under=((.030,.032,.034),0,.7),
 lens_blue=((.010,.035,.42),0,.04,1.,.78),bcn=((.25,.32,.75),0,.2),satin_l=((.62,.62,.64),.7,.35),marker=((.62,.17,.012),0,.18,1.),plate_k=((.012,.012,.013),0,.35),plate_w=((.82,.82,.82),0,.4),
 paint_in=((.78,.78,.79),0,.35),paint_d=((.80,.80,.81),0,.3,1.),glass_d=((.006,.006,.007),0,.05,1.),grille=((.018,.018,.020),0,.35),satin_d=((.22,.22,.23),1,.35),refl_c=((.55,.56,.58),.9,.22),refl_w=((.62,.62,.64),.2,.2),
 clad=((.036,.037,.039),0,.6),clad2=((.035,.038,.042),0,.55),skid=((.17,.172,.178),.45,.40),skid_lt=((.50,.50,.52),.7,.32),
 black=((.008,.008,.009),0,.45),gloss=((.006,.006,.007),0,.08,1.),dark=((.003,.003,.003),0,.9),
 chrome=((.80,.80,.82),1,.12),satin=((.62,.62,.64),1,.34),alu=((.46,.465,.48),1,.40),white=((.85,.85,.86),0,.25,.5),
 glass=((.02,.03,.032),0,.03,0,.30),glass_dk=((.008,.011,.013),0,.03,0,.62),lens=((.85,.88,.92),0,.02,0,.12),lens_red=((.35,.01,.008),0,.05,1.,.75),
 drl=((.9,.92,.95),0,.2,0,1,(1,1,1,2.)),led_low=((.8,.85,.9),0,.1),fog=((.8,.82,.85),.6,.1),ind=((.75,.38,.05),0,.2),ind_r=((.55,.45,.40),0,.2),
 tail=((.55,.015,.01),0,.2,0,1,(1,.05,.02,.8)),brake=((.45,.012,.01),0,.2),rev=((.75,.75,.76),0,.2),brake3=((.35,.01,.01),0,.2),refl=((.40,.015,.015),.2,.15,1.),
 tyre=((.016,.016,.017),0,.82),tyre_txt=((.035,.035,.036),0,.7),rim_blk=((.014,.014,.016),.55,.32,.6),rim_alu=((.66,.665,.68),.72,.30),
 disc=((.38,.38,.39),1,.33),caliper=((.18,.18,.19),.8,.45),steel=((.30,.30,.31),1,.38),rust=((.24,.13,.07),.8,.5),
 plate=((.62,.63,.64),0,.4),text=((.02,.021,.024),0,.5),mirror=((.9,.9,.92),1,.02),
 dash=((.026,.028,.031),0,.66),dash_g=((.055,.059,.063),0,.68),trim=((.018,.0195,.0215),0,.62),fabric=((.020,.021,.024),0,.95),fabric_g=((.050,.052,.056),0,.95),
 leather=((.018,.019,.021),0,.55),stitch=((.07,.07,.072),0,.8),carpet=((.011,.011,.013),0,1.),headl=((.255,.250,.240),0,.95),
 screen=((.01,.01,.01),0,.15),cluster=((.01,.01,.01),0,.15),red=((.5,.02,.015),0,.4),yellow=((.75,.50,.02),0,.4),clear_pl=((.6,.62,.6),0,.4),
 foil=((.55,.55,.56),1,.45),belt=((.016,.0165,.018),0,.75),icon=((.8,.8,.8),0,.4,0,1,(1,1,1,.6)),needle=((.8,.1,.05),0,.4),dome=((.8,.8,.75),0,.4),
)
def getmat(n):
    d=MATS.get(n,((.5,.0,.5),0,.5)); d=list(d)+[0.,0.,0.,1.,None][len(d)-1:] if len(d)<6 else list(d)
    c,me,ro,co,al,em=(list(d)+[None]*6)[:6]; return mat(n,c,me or 0,ro if ro is not None else .5,co or 0,1. if al is None else al,em)
def obj(name,M,parent=None,origin=(0,0,0)):
    V,N,F,mi,UV=M.get(); V=V-np.asarray(origin,float)
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist())
    names=sorted(set(mi)); lut={n:i for i,n in enumerate(names)}
    for n in names: me.materials.append(getmat(n))
    me.polygons.foreach_set('material_index',[lut[n] for n in mi]); me.polygons.foreach_set('use_smooth',[True]*len(F))
    u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',UV[F.ravel()].ravel().astype(np.float32))
    me.update(); me.normals_split_custom_set_from_vertices(N.tolist())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    o.location=origin if parent is None else np.asarray(origin)-np.asarray(parent.get('org',(0,0,0)))
    o['org']=[float(q) for q in origin]; return o
def empty(name,loc,parent=None):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o['org']=[float(q) for q in loc]
    if parent: o.parent=parent; o.location=np.asarray(loc)-np.asarray(parent.get('org',(0,0,0)))
    else: o.location=loc
    return o
def light(loc,tgt,size,power):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.shape='RECTANGLE'; l.size_y=size*.4; o=bpy.data.objects.new('a',l); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def studio(floor=True,strength=.9):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.10,.10,.11,1); e[1].position=1; e[1].color=(1,1,1,1)
    for p,c in((.04,.22),(.30,.42),(.55,1.0)): q=e.new(p); q.color=(c,c,c,1)
    bg.inputs[1].default_value=strength
    light((1.3,0,7),(1.3,0,0),7,420); light((-7,4,4),(0,0,.8),3,160); light((8,-5,4),(2.6,0,.8),3,140); light((1,-9,3.5),(1.3,0,.8),6,220); light((1,9,3.5),(1.3,0,.8),6,220)
    if floor:
        me=bpy.data.meshes.new('fl'); me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('fl',me); s.collection.objects.link(o)
        me.materials.append(mat('floor',(.75,.75,.75),0,.7))
def cam(kind,res=(1344,756)):
    """reference cameras: S (left side), F, R plus free (loc,target,lens)"""
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o
    W,H=1344,756; s.render.resolution_x,s.render.resolution_y=res; c.sensor_width=36; c.clip_end=200
    if isinstance(kind,str):
        fpx,loc,py0={'S':(4698,(1.309,-17,1.38),268),'F':(6390,(-17.9,0,.815),402),'R':(6498,(20.557,0,1.13),279),'T':(256*17,(1.314,0,18.),378+4)}[kind]
        c.lens=36*fpx/W; o.location=loc; c.shift_y=(py0-H/2)/W
        o.rotation_euler={'S':(math.pi/2,0,0),'F':(math.pi/2,0,-math.pi/2),'R':(math.pi/2,0,math.pi/2),'T':(0,0,0)}[kind]
    else:
        loc,t,lens=kind; c.lens=lens; o.location=loc; o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.clip_start=.02
    return o
def render(path,samples=24,engine='BLENDER_EEVEE'):
    s=bpy.context.scene; s.render.engine=engine; s.view_settings.view_transform='AgX' if 0 else 'Standard'
    if engine=='CYCLES':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
        for d in p.devices: d.use=True
        s.cycles.device='GPU'; s.cycles.samples=samples; s.cycles.use_denoising=True
    else:
        s.eevee.taa_render_samples=samples
        if hasattr(s.eevee,'use_raytracing'): s.eevee.use_raytracing=True
    s.render.filepath=path; bpy.ops.render.render(write_still=True)
