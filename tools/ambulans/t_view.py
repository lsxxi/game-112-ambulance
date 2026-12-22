"""t_view.py -- <cache dir> <out prefix> views mods   ; ortho sheet views S,SR,F,R,T framed exactly like the reference sheet (2x)"""
import sys,time,pickle; sys.path.insert(0,'.'); t=time.time()
import bl,bpy,math,importlib; from geo import *; from mathutils import Vector
SP,views,mods=sys.argv[-3:]
bl.reset(); n=0
for m in mods.split(','):
    if m=='master':
        from surface import *
        M=Mesh(); rect=lambda a,b,c,d,s=.03: resample([(a,c),(b,c),(b,d),(a,d)],s,True)
        M.merge(panel(rect(-.45,4.75,.32,2.30),SIDE_:=Side(),'white',h=.03)); M.merge(panel(rect(-.80,4.62,0,.74),Top(),'white',h=.03))
        M.merge(panel(rect(0,1.15,.28,1.05),Cyl(.15,-1),'white',h=.03)); M.merge(panel(rect(0,.93,.3,2.44),Rear(),'white',h=.03))
        bl.obj('r',M); bl.obj('l',M.mirrored()); continue
    for k,M in pickle.load(open(f'{SP}/cache_{m}.pkl','rb')).items():
        import os
        if os.environ.get('ONLY') and k not in os.environ['ONLY'].split(','): continue
        if not M.n: continue
        n+=sum(len(f) for f in M.F)
        if k in('Wheel','Hub'):
            for i,(x,y) in enumerate(((0,.845),(3.665,.845),(0,-.845),(3.665,-.845))): bl.obj(k+str(i),Mesh().merge(M,T_((x,y,.369))@np.diag([1,1 if y>0 else -1,1,1.])))
        else: bl.obj(k,M)
print('built %.1fs tris %d'%(time.time()-t,n)); bl.studio()
# name: centre pixel, size px, px/m, axis
KS=104.2
OR={'S':((414,635),(660,290)),'F':((200,278),(320,370)),'R':((561,278),(320,370))}
FREE={'P':((-5.6,-5.8,2.2),(1.6,0,1.1),44),'Q':((9.4,-5.6,3.6),(2.5,0,1.1),44),'C':((-3.2,-2.2,1.5),(-.4,-.3,.9),48),'D':((7.2,-2.4,1.6),(4.6,-.2,1.2),45),'A':((-1.4,-3.4,2.1),(.6,-.6,1.4),40),'W':((-1.6,-3.0,.8),(0,-.8,.5),60),
 'M':((-1.2,-2.8,1.9),(.4,-.9,1.4),50),'U':((1.9,-.01,-6.5),(1.95,0,.3),38),'B':((2.9,-3.6,3.4),(1.8,-.6,1.9),36),'E':((-2.6,0,2.4),(-.4,0,1.0),40),'I':((.95,-.30,1.72),(-.1,-.1,1.2),20),'I2':((1.05,0,1.75),(-.1,0,1.2),16),
 'J':((6.4,-.3,1.9),(3.0,0,1.35),30),'J2':((4.6,.45,1.95),(2.2,-.35,1.25),20),'J3':((3.9,-.1,1.7),(1.3,.1,1.4),20),'SD':((.6,-3.6,2.2),(1.9,0,1.3),38),'RI':((6.9,.0,1.75),(3.4,0,1.35),34),'K':((1.16,-.02,1.78),(.1,-.02,1.28),17),'KD':((1.10,-.42,1.76),(.2,-.25,1.3),18),'KS':((.30,.0,1.75),(1.1,0,1.0),18),'DI':((.4,0,1.5),(.7,-1.0,1.1),18),'L2':((2.2,.45,1.6),(2.9,-.6,1.35),16),'L3':((4.5,.35,1.75),(2.6,-.45,1.3),20),'L4':((3.6,0,1.7),(1.4,.1,1.4),20),'EN':((-2.4,-.5,2.3),(-.4,0,.85),45)}
NODO=['Door_BR','Door_BR_in','Door_BL','Door_BL_in','Glass_BL','Glass_BR','Door_BR_hw','Door_BL_hw','L_Plate','Hinges','Step']
HIDE={'I':[],'RI':NODO,'EN':['Hood','Hood_in','Hood_badge'],'E':['Hood','Hood_in'],'J':['Door_BL','Door_BR','Door_BL_in','Door_BR_in','Glass_BL','Glass_BR'],'SD':['Slide_L','Slide_L_in','Glass_SL','Flash_SL','L_BcnS_SL','Door_FL','Door_FL_in','Glass_FL','Mirror_L','MirLens_L','L_IndMirror_L'],'U':['fl']}
for v in views.split(','):
    for o in bpy.data.objects:
        o.hide_render=False
    for o in list(bpy.data.objects):
        if o.get('tmp'): bpy.data.objects.remove(o)
    n0=set(o.name for o in bpy.data.objects)
    for q in HIDE.get(v,[]):
        if q in bpy.data.objects: bpy.data.objects[q].hide_render=True
    s=bpy.context.scene
    if v[0] in OR and len(v)==1 and v in OR:
        (cx,cy),(w,h)=OR[v]; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; c.type='ORTHO'; c.clip_end=100
        k={'S':104.2,'F':133.5,'R':132.}[v]; s.render.resolution_x,s.render.resolution_y=w*2,h*2; c.ortho_scale=max(w,h)/k
        if v=='S': o.location=((cx-212)/k,-20,(772-cy)/k); o.rotation_euler=(math.pi/2,0,0)
        if v=='F': o.location=(-20,(200-cx)/k,(453-cy)/k); o.rotation_euler=(math.pi/2,0,-math.pi/2)
        if v=='R': o.location=(20,(cx-561)/k,(450-cy)/k); o.rotation_euler=(math.pi/2,0,math.pi/2)
    else:
        f=FREE[v]; bl.cam(f,(1344,896))
        if v in('I','I2','J','J2','J3','SD','RI','K','KD','KS','DI','L2','L3','L4'): bl.light((2.3,0,2.33),(2.3,0,.6),1.2,30); bl.light((3.9,0,2.30),(3.9,0,.6),1.2,30); bl.light((.8,0,1.98),(.7,0,.8),.5,9)
        if v=='U': bl.light((1.9,0,-5),(1.9,0,0),5,500)
    for o in bpy.data.objects:
        if o.name not in n0: o['tmp']=1
    bl.render(f'{SP}/v_{v}.png',12)
print('done %.1fs'%(time.time()-t))
