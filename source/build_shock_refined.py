"""Original Vanguard Shock Trooper: continuous skinned uniform, fitted hard armor.
Blender 4.3+, procedural geometry/material atlas, no paid services.
Viewer faces -X; runtime GLB faces Godot +Z, height 1.95 m like game rig.
"""
import bpy, math, os, struct, base64, json, numpy as np
from mathutils import Vector, Matrix
from math import sin,cos,pi
exec(open(os.path.join(os.path.dirname(__file__),'build_infantry.py')).read().rsplit('\nrun()',1)[0])
ROOT=OUT
N=1024
rng=np.random.default_rng(413)
# sRGB swatches (reference: charcoal armor, black cloth, restrained warm steel and amber)
swatches=[('Field textile',(.095,.091,.084),0,.87),('Graphite ceramic',(.30,.294,.275),.38,.58),('Burnished edge',(.40,.382,.347),.57,.48),('Dark joint rubber',(.066,.065,.060),0,.88),('Vanguard oxide',(.52,.245,.076),.18,.66),('Bronze charcoal',(.225,.179,.137),.49,.62),('Bright visor',(.99,.31,.025),.10,.28),('Recessed plate',(.155,.151,.142),.28,.70),('Webbing',(.175,.151,.118),0,.88),('Sole',(.084,.080,.072),0,.91),('Visor hot core',(1,.66,.105),.05,.26),('Dull rivets',(.34,.32,.28),.53,.50)]
# One packed hand-painted-style procedural atlas. Scratches are irregular, not a repeating stripe grid.
def make_atlas():
    rng=np.random.default_rng(413)
    pix=np.ones((N,N,4),dtype=np.float32)
    y,x=np.mgrid[0:256,0:256].astype(np.float32)
    for i,(name,col,metal,rough) in enumerate(swatches):
        f=np.ones_like(x)
        for k in range(13):
            ang=rng.uniform(0,2*pi);scale=rng.uniform(.012,.10)
            f+=rng.uniform(.018,.056)*np.sin((x*cos(ang)+y*sin(ang))*scale+rng.uniform(0,2*pi))
        f+=rng.normal(0,.026,(256,256))
        if i in (0,3,8,9):
            f+=.035*np.cos(x*pi*.83)*np.cos(y*pi*.75)
        elif i not in (6,10):
            for j in range(65):
                a,b=rng.uniform(4,252,2);ang=rng.uniform(0,pi);d=(x-a)*cos(ang)+(y-b)*sin(ang);e=-(x-a)*sin(ang)+(y-b)*cos(ang)
                f+=rng.uniform(.09,.30)*np.exp(-(e/rng.uniform(.23,.78))**2-(d/rng.uniform(2,13))**2)
            f+=.02*np.sin(x*.75+y*.035)
        else:f=1+.07*np.sin(y*.025)
        c=np.array(col)[None,None,:]*f[:,:,None]
        # generated image writes raw sRGB values; glTF decodes sRGB to linear
        a,b=i%4*256,i//4*256
        c=np.clip(c,0,1); pix[b:b+256,a:a+256,:3]=c
    im=bpy.data.images.new('Vanguard surface atlas • 1024',width=N,height=N,alpha=False)
    im.colorspace_settings.name='sRGB'; im.pixels.foreach_set(pix.ravel());im.filepath_raw='/tmp/vanguard_surface_atlas_'+str(os.getpid())+'.png';im.file_format='PNG';im.save();im.pack()
    return im,pix
def mats():
    global M,atlas,colors
    atlas,colors=make_atlas(); M=[]
    for i,(name,col,metal,rough) in enumerate(swatches):
        col0=np.array(col);rgb=tuple(float(v) for v in np.where(col0<=.04045,col0/12.92,((col0+.055)/1.055)**2.4))
        m=material(name,rgb,metal,rough);m['atlas_index']=i
        n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=atlas;n.interpolation='Linear'
        p=m.node_tree.nodes.get('Principled BSDF');m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
        if i in (6,10):
            p.inputs['Emission Color'].default_value=(1,.11 if i==6 else .37,.008,1);p.inputs['Emission Strength'].default_value=1.5 if i==6 else 2.1
        M.append(m)
def V(p):return Vector(p)
groups={}; core=[]
def tag(o,bone):groups[o]=bone;return o
def capsule(name,a,b,profiles,kind=0,bone=None,seg=20):
    a=V(a);b=V(b);d=(b-a).normalized();u=V((-1,0,0));u=(u-d*u.dot(d)).normalized();v=d.cross(u);verts=[]
    for j,(t,rx,ry) in enumerate(profiles):
        c=a.lerp(b,t)
        for i in range(seg):
            theta=2*pi*i/seg
            # subtle sculpted fabric wrinkles, compressed around limb joints
            wave=1+(0.027*sin(theta*3+j*1.72)+.017*cos(theta*5-j*.93)) if kind==0 else 1
            verts.append(c+wave*(u*(rx*cos(theta))+v*(ry*sin(theta))))
    faces=[tuple(range(seg-1,-1,-1))]
    for j in range(len(profiles)-1):
        for i in range(seg):faces.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    faces.append(tuple(range((len(profiles)-1)*seg,len(profiles)*seg)))
    o=mesh(name,verts,faces,M[kind],0)
    for p in o.data.polygons:p.use_smooth=True
    if bone is None: core.append(o)
    else:tag(o,bone)
    return o
def oval(name,c,r,kind,bone=None):
    o=ell(name,c,r,M[kind])
    if bone is None:core.append(o)
    else:tag(o,bone)
    return o
def solid(name,center,dim,kind,bone,bevel=.004,rot=None):
    return tag(box(name,center,dim,M[kind],bevel,rot),bone)
def stud(name,p,r,kind,bone,axis='X'):
    return tag(cyl(name,p,r,.005,M[kind],axis,10,.001),bone)
def strap(name,a,b,t0,t1,rx,ry,kind,bone):
    return capsule(name,a,b,[(t0,rx*.97,ry*.97),(t0+.016,rx,ry),(t1-.016,rx,ry),(t1,rx*.97,ry*.97)],kind,bone,16)
def pipe(name,a,b,r,kind,bone):
    # independent overlapping textile seam or molded piping
    return capsule(name,a,b,[(0,r,r),(1,r,r)],kind,bone,8)
def contour(name,pts,normal,depth,kind,bone,bevel=.004):
    # contoured armor shape, outer face with supporting chamfer lip
    pts=[V(p) for p in pts];n=V(normal).normalized();c=sum(pts,V((0,0,0)))/len(pts);L=len(pts)
    # create a stepped raised center / inset field, visual edge accent
    verts=[p-n*depth for p in pts]+pts+[c+(p-c)*.87+n*.006 for p in pts]
    faces=[tuple(range(L-1,-1,-1))]
    for j in range(2):
        for i in range(L):faces.append((j*L+i,j*L+(i+1)%L,(j+1)*L+(i+1)%L,(j+1)*L+i))
    faces.append(tuple(range(2*L,3*L)))
    o=tag(mesh(name,verts,faces,M[kind],bevel),bone);o.data.materials.append(M[2])
    for p in o.data.polygons:
        if L+1<=p.index<=2*L:p.material_index=1
    return o
def frontal(name,x,yz,depth,kind,bone,back=False):
    return contour(name,[(x,y,z) for y,z in yz],(1 if back else -1,0,0),depth,kind,bone)
def limbplate(name,a,b,t0,t1,rx,ry,kind,bone,half=1.22):
    a,b=V(a),V(b);d=(b-a).normalized();u=V((-1,0,0));u=(u-d*u.dot(d)).normalized();v=d.cross(u)
    angles=np.linspace(-half,half,7);ts=[t0,t0+.06,t1-.06,t1];verts=[]
    for t,mul in zip(ts,[.84,1,1,.80]):
        for ang in angles:
            verts.append(a.lerp(b,t)+u*(rx*mul*cos(ang))+v*(ry*mul*sin(ang)))
    faces=[]
    for j in range(3):
        for i in range(6):faces.append((j*7+i,j*7+i+1,(j+1)*7+i+1,(j+1)*7+i))
    o=tag(mesh(name,verts,faces,M[kind],0),bone)
    # shell thickness, beveled edges, keep the intentionally faceted ceramic
    so=o.modifiers.new('Ceramic thickness','SOLIDIFY');so.thickness=.012;so.offset=0
    be=o.modifiers.new('Worn lip','BEVEL');be.width=.003;be.segments=1
    o.data.materials.append(M[2]);so.material_offset_rim=1
    return o
def attach(name,points,kind,bone,r=.004):
    for a,b in zip(points,points[1:]):pipe(name,a,b,r,kind,bone)
def active(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def apply(o,mod):
    active(o);bpy.ops.object.modifier_apply(modifier=mod.name)
def fix_normals(o):
    active(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
def body_union():
    bpy.ops.object.select_all(action='DESELECT')
    for o in core:o.select_set(True)
    bpy.context.view_layer.objects.active=core[0];bpy.ops.object.join();o=bpy.context.object
    o.name='Body • continuous deforming uniform'
    rem=o.modifiers.new('Anatomical union','REMESH');rem.mode='VOXEL';rem.voxel_size=.007;rem.use_smooth_shade=True;apply(o,rem)
    sm=o.modifiers.new('Smooth transitions','SMOOTH');sm.factor=.65;sm.iterations=4;apply(o,sm)
    dec=o.modifiers.new('RTS body budget','DECIMATE');dec.ratio=.12;apply(o,dec)
    fix_normals(o)
    for p in o.data.polygons:p.use_smooth=True
    return o
def make(armed):
    global groups,core,arm,segments
    bpy.ops.wm.read_factory_settings(use_empty=True);reset();mats();groups={};core=[];segments={}
    core.append(torso('Shaped fabric trunk',[(.855,0,.108,.13),(.91,.006,.136,.171),(1.00,.008,.138,.176),(1.08,.007,.117,.15),(1.17,.003,.117,.147),(1.27,-.004,.140,.19),(1.38,-.005,.148,.213),(1.47,.003,.132,.218),(1.53,.016,.095,.152),(1.58,.018,.076,.079),(1.64,.018,.068,.071)],M[0]))
    # pelvis, legs and shoulder root are welded below. Correct adult silhouette.
    hip0=(0,0,.98);spine0=(0,0,1.15);chest0=(0,0,1.40);neck0=(.01,0,1.56)
    segments.update({'Root':((0,0,0),(0,0,.15),None),'Pelvis':((0,0,.94),spine0,'Root'),'Spine':(spine0,chest0,'Pelvis'),'Chest':(chest0,neck0,'Spine'),'Head':(neck0,(.01,0,1.86),'Chest')})
    # Substantial angular curved chest placed close to body. Front is -X.
    for sign in (-1,1):
        s=sign
        frontal('Sculpted pectoral armor',-.151,[(s*.014,1.48),(s*.145,1.48),(s*.193,1.405),(s*.183,1.328),(s*.10,1.285),(s*.017,1.31)],.031,1,'Chest')
        contour('Flank overlapping ballistic plate',[(-.121,s*.148,1.32),(-.093,s*.203,1.38),(.041,s*.218,1.37),(.062,s*.191,1.27),(-.073,s*.162,1.23)],(-.5,s*.86,0),.018,5,'Spine')
        frontal('Lower chest bevel',-.141,[(s*.145,1.278),(s*.18,1.31),(s*.19,1.25),(s*.13,1.206),(s*.106,1.25)],.022,1,'Spine')
        pipe('Amber breast accent',(-.163,s*.143,1.264),(-.17,s*.166,1.29),.006,4,'Spine')
        # tapered shoulder harness and hardware
        contour('Shoulder harness',[(-.113,s*.113,1.49),(-.109,s*.151,1.50),(.035,s*.164,1.544),(.04,s*.124,1.55)],(-.35,0,.94),.013,8,'Chest')
        solid('Harness adjuster',(-.14,s*.137,1.479),(.034,.045,.045),2,'Chest',.003,(0,-.19,0))
    frontal('Unified center cuirass',-.181,[(-.125,1.426),(-.095,1.454),(.095,1.454),(.125,1.426),(.108,1.349),(0,1.317),(-.108,1.349)],.025,1,'Chest')
    for s in (-1,1):
        pipe('Burnt orange Vanguard chevron',(-.194,s*.048,1.413),(-.197,0,1.371),.0055,4,'Chest')
        for y in (s*.095,s*.034):stud('Chest flush fastener',(-.194,y,1.427 if abs(y)>.05 else 1.34),.006,11,'Chest')
    for i,(z,w) in enumerate([(1.259,.114),(1.201,.095),(1.145,.080)]):
        frontal('Floating abdominal lames',-.125-i*.001,[(-w,z+.024),(w,z+.024),(w*.81,z-.021),(-w*.81,z-.021)],.022,1,'Spine' if i<2 else 'Pelvis')
    frontal('Rear cuirass',.158,[(-.154,1.43),(-.095,1.485),(.095,1.485),(.154,1.43),(.145,1.31),(.088,1.23),(-.088,1.23),(-.145,1.31)],.028,1,'Chest',True)
    frontal('Rear comms shield',.181,[(-.088,1.42),(.088,1.42),(.10,1.32),(0,1.29),(-.10,1.32)],.024,7,'Chest',True)
    for s in (-1,1):
        pipe('Rear chevron',(.193,s*.041,1.39),(.194,0,1.35),.0055,4,'Chest')
        for i in range(3):solid('Rear heat sink detail',(.185,s*.123,1.33+i*.025),(.014,.034,.008),3,'Chest',.001)
    # collar and armored helmet, compact rounded silhouette with angular segmented shell.
    tag(torso('Padded collar',[(1.51,.01,.104,.111),(1.54,.01,.112,.119),(1.57,.012,.105,.112),(1.60,.013,.081,.087)],M[3]),'Chest')
    tag(torso('Sculpted helmet carapace',[(1.616,.012,.096,.083),(1.65,.006,.121,.102),(1.72,.006,.127,.106),(1.79,.018,.117,.106),(1.84,.027,.093,.090),(1.879,.030,.055,.064),(1.884,.030,.012,.014)],M[1]),'Head')
    # Crown plates follow curved shell. Deliberate panel grooves and hard brow.
    for s in (-1,1):
        contour('Crown segmented plate',[(-.095,s*.046,1.785),(-.064,s*.048,1.839),(.026,s*.049,1.879),(.089,s*.044,1.844),(.115,s*.069,1.79),(.012,s*.103,1.775)],(0,s*.60,.80),.006,1,'Head',.002)
        contour('Temple helmet armor',[(-.102,s*.068,1.765),(-.075,s*.097,1.793),(.026,s*.111,1.79),(.107,s*.085,1.755),(.104,s*.092,1.694),(.034,s*.11,1.676)],(-.10,s*.99,0),.008,7,'Head',.002)
    frontal('Recessed visor gasket',-.128,[(-.101,1.762),(-.08,1.708),(-.037,1.697),(0,1.711),(.037,1.697),(.08,1.708),(.101,1.762)],.015,3,'Head')
    frontal('Amber angular visor',-.144,[(-.087,1.754),(-.074,1.724),(-.035,1.708),(0,1.723),(.035,1.708),(.074,1.724),(.087,1.754)],.010,6,'Head')
    contour('Visor luminous highlight',[(-.156,-.077,1.746),(-.156,-.066,1.737),(-.157,0,1.739),(-.156,.066,1.737),(-.156,.077,1.746)],(-1,0,0),.001,10,'Head',.0005)
    frontal('Armored respirator jaw',-.119,[(-.087,1.715),(-.083,1.659),(-.05,1.627),(0,1.613),(.05,1.627),(.083,1.659),(.087,1.715),(0,1.732)],.029,7,'Head')
    frontal('Central respirator bridge',-.155,[(-.026,1.715),(.026,1.715),(.019,1.637),(-.019,1.637)],.01,1,'Head')
    for j in range(6):solid('Respirator grille',(-.169,0,1.65+j*.009),(.006,.026-.001*j,.004),3,'Head',.001)
    for s in (-1,1):
        for r,d,x,k in [(.038,.024,-.132,2),(.031,.015,-.151,7),(.025,.008,-.162,3),(.019,.007,-.168,1)]:
            tag(cyl('Round filter cartridge',(x,s*.054,1.667),r,d,M[k],'X',24,.002),'Head')
        for j in range(8):
            ang=j*pi/4;solid('Filter intake visual detail',(-.173,s*.054+.013*cos(ang),1.667+.013*sin(ang)),(.004,.006,.008),3,'Head',.001)
        for r,d,y,k in [(.052,.026,.102,3),(.046,.015,.122,2),(.039,.009,.134,4),(.033,.010,.138,7)]:
            tag(cyl('Integrated communications earpiece',(.018,s*y,1.729),r,d,M[k],'Y',24,.002),'Head')
    solid('Rear helmet marker',(.139,0,1.75),(.012,.049,.016),4,'Head',.003)
    # webbing and covered pelvis
    tag(torso('Equipment belt',[(.995,0,.141,.182),(1.015,0,.146,.187),(1.065,0,.143,.179),(1.079,0,.135,.172)],M[8]),'Pelvis')
    solid('Belt buckle',(-.157,0,1.036),(.031,.093,.060),2,'Pelvis',.008)
    solid('Buckle recess',(-.175,0,1.036),(.006,.052,.025),7,'Pelvis',.003)
    frontal('Pelvic armor',-.119,[(-.066,.991),(.066,.991),(.059,.875),(0,.837),(-.059,.875)],.023,1,'Pelvis')
    for s in (-1,1):
        for j in range(3):
            y=s*(.084+j*.054);x=-.138+j*.025
            p=solid('Utility pouch',(x,y,1.034),(.080,.050,.115),8,'Pelvis',.009, (0,0,-s*j*.23))
            solid('Overfold pouch flap',(x-.029,y,1.067),(.033,.053,.041),7,'Pelvis',.004,(0,0,-s*j*.23))
            solid('Pouch latch',(x-.052,y,1.05),(.007,.017,.024),2,'Pelvis',.002)
        solid('Rear utility pack',(.151,s*.112,1.031),(.084,.095,.121),8,'Pelvis',.01)
        # anatomical leg centers
        a=V((.004,s*.105,.955));b=V((-.023,s*.139,.551));c=V((.014,s*.154,.179));foot=V((-.126,s*.154,.064))
        A='Thigh.'+('L' if s<0 else 'R');B='Shin.'+('L' if s<0 else 'R');C='Foot.'+('L' if s<0 else 'R')
        segments[A]=(a,b,'Pelvis');segments[B]=(b,c,A);segments[C]=(c,foot,B)
        capsule('Anatomical trouser thigh',a,b,[(-.07,.090,.090),(.08,.106,.106),(.23,.105,.105),(.40,.096,.093),(.60,.085,.081),(.79,.078,.073),(.95,.071,.068),(1.12,.062,.060)])
        capsule('Anatomical trouser calf',b,c,[(-.12,.065,.063),(.03,.070,.067),(.19,.080,.075),(.32,.083,.073),(.51,.070,.062),(.70,.059,.055),(.90,.049,.050),(1.16,.045,.047)])
        # fitted outer leg protection, wrap straps and anatomical boot
        limbplate('Thigh ballistic shell',a,b,.14,.73,.121,.112,1,A,1.10)
        limbplate('Shin ballistic shell',b,c,.16,.91,.095,.085,1,B,1.25)
        for t in (.27,.68):strap('Thigh webbing harness',a,b,t,t+.095,.106 if t<.4 else .086,.108 if t<.4 else .083,8,A)
        for t in (.15,.79):strap('Shin protection strap',b,c,t,t+.10,.081 if t<.4 else .060,.078 if t<.4 else .060,8,B)
        # kneepad beveled relief, following shin, not spherical joint
        frontal('Patella flexible backing',-.097,[(s*.139-.068,.615),(s*.139+.068,.615),(s*.139+.071,.553),(s*.139+.048,.49),(s*.139-.048,.49),(s*.139-.071,.553)],.021,3,B)
        frontal('Hard patella impact armor',-.121,[(s*.139-.048,.604),(s*.139+.048,.604),(s*.139+.06,.552),(s*.139+.039,.509),(s*.139-.039,.509),(s*.139-.06,.552)],.017,1,B)
        solid('Knee amber tab',(-.127,s*.139,.502),(.008,.045,.010),4,B,.002)
        # side thigh pouch; restrained rather than oversized blocks
        solid('Thigh exterior carrier',(.008,s*.224,.790),(.13,.060,.185),7,A,.012,(s*.05,-.08,0))
        solid('Thigh carrier raised lid',(-.018,s*.255,.823),(.090,.017,.092),1,A,.006)
        solid('Thigh carrier amber strip',(-.058,s*.262,.783),(.009,.007,.059),4,A,.002)
        # single shaped, overlapping boot shell built as cross sections along x
        boot=prop_shell('Shaped reinforced boot',[(-.218,.049,.032,.069),(-.194,.073,.043,.076),(-.125,.079,.055,.083),(-.047,.072,.077,.104),(.038,.065,.083,.105),(.075,.052,.061,.084)],M[7])
        boot.location.y=s*.154;tag(boot,C)
        solid('Boot tread sole',(-.071,s*.154,.032),(.284,.158,.055),9,C,.013)
        for x in (-.185,-.133,-.081,-.029,.025):solid('Sole side lugs',(x,s*.154,.024),(.032,.166,.035),3,C,.005)
        limbplate('Boot ankle reinforcement',c,foot,.02,.78,.073,.069,1,C,1.3)
        for j in range(2):solid('Instep strap',(-.064-j*.057,s*.154,.145-j*.025),(.039,.143,.020),8,C,.004,(0,-.30,0))
        solid('Ankle amber marker',(.076,s*.154,.129),(.008,.054,.013),4,C,.002)
    # arms: match the reference's actual shoulder, elbow, wrist, gloved hand.
    if armed:
        rot=Matrix.Rotation(-.75,4,'Z');location=V((-.38,0,1.27))
        grip=rot@V((.09,0,-.106))+location;support=rot@V((-.20,0,-.075))+location
    for s in (-1,1):
        a=V((0,s*.222,1.465))
        if armed:
            b=V((-.055,s*.30,1.205));hand=grip if s<0 else support;c=hand+V((.052,s*.024,-.009));d=hand+V((-.023,0,-.035))
        else:
            b=V((-.006,s*.344,1.225));c=V((-.025,s*.437,1.025));d=V((-.030,s*.456,.929))
        suffix='L' if s<0 else 'R';A='UpperArm.'+suffix;B='Forearm.'+suffix;C='Hand.'+suffix
        segments[A]=(a,b,'Chest');segments[B]=(b,c,A);segments[C]=(c,d,B)
        capsule('Deltoid and bicep fabric',a,b,[(-.19,.084,.085),(-.02,.087,.090),(.15,.089,.090),(.33,.077,.080),(.54,.066,.071),(.76,.054,.057),(.96,.051,.052),(1.15,.048,.048)])
        capsule('Elbow and forearm fabric',b,c,[(-.16,.048,.047),(.02,.052,.052),(.20,.063,.059),(.37,.062,.056),(.59,.052,.046),(.79,.046,.041),(1.12,.038,.036)])
        # two real overlapping curved shoulder lames, with chamfered outlines.
        # dome cap generated as continuous contoured patch around the shoulder upper arm
        limbplate('Upper pauldron crown',a,b,-.22,.37,.121,.120,1,A,1.75)
        limbplate('Overlapping lower pauldron',a,b,.20,.54,.104,.105,1,A,1.55)
        # upper side/back plates wrap around shoulder, giving top-heavy RTS silhouette
        contour('Top shoulder cap',[(-.091,s*.175,1.54),(-.09,s*.257,1.555),(-.035,s*.308,1.493),(.077,s*.28,1.50),(.088,s*.195,1.55)],(0,s*.35,.94),.016,1,A)
        solid('Shoulder amber identity stripe',(-.105,s*.27,1.49),(.008,.059,.013),4,A,.002,(0,0,s*.12))
        limbplate('Contoured forearm protection',b,c,.14,.92,.080,.069,1,B,1.45)
        strap('Wrist gaiter',b,c,.86,1.0,.049,.046,3,B)
        # formed palm and carefully tapered finger silhouettes: separate glove armor only
        vec=(d-c).normalized();end=c.lerp(d,.85)
        capsule('Glove palm',c,d,[(0,.042,.038),(.18,.044,.042),(.50,.047,.038),(.82,.039,.034),(1,.028,.028)],3,C,16)
        u=V((-1,0,0));u=(u-vec*u.dot(vec)).normalized();cross=vec.cross(u).normalized()
        for j in range(4):
            q=end+cross*((j-1.5)*.016);t=q+vec*(.049 if j in (1,2) else .041)+u*.014
            if armed:t=q+vec*.034+u*.026
            capsule('Gloved articulated finger',q,t,[(-.14,.010,.010),(.28,.011,.010),(.69,.009,.009),(1,.005,.006)],3,C,8)
        q=c.lerp(d,.45)-cross*.037;t=q+vec*.041+u*.024
        capsule('Gloved thumb',q,t,[(0,.017,.015),(.42,.014,.013),(1,.007,.008)],3,C,10)
        limbplate('Glove knuckle guard',c,d,.20,.74,.052,.046,1,C,1.0)
    body=body_union()
    # Existing fictional energy blaster preserved as separately removable geometry.
    if armed:
        old=set(bpy.data.objects);palette(False);weapon(False);bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-old:
            o.matrix_world=Matrix.Translation(location)@rot@o.matrix_world
            oldmat=o.data.materials[0].name.lower()
            o.data.materials.clear();o.data.materials.append(M[6 if 'energy' in oldmat or 'orange' in oldmat else 5 if 'bronze' in oldmat else 7])
            o.name='Energy blaster • '+o.name;tag(o,'Chest')
    rig_and_export(body,armed)
def uv_and_apply(o):
    active(o)
    for mod in list(o.modifiers):
        if mod.type=='BEVEL':mod.segments=1
        apply(o,mod)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    me=o.data;uv=me.uv_layers.new(name='SurfaceAtlas');me.uv_layers.active=uv;uv.active_render=True
    for p in me.polygons:
        material=me.materials[p.material_index];i=material.get('atlas_index',0)
        # Planar mapping per broad surface, texture density about 4 tiles/m.
        axis=max(range(3),key=lambda j:abs(p.normal[j]));a,b=[j for j in range(3) if j!=axis]
        # Map each polygon to a portion of the tile; ensure no wrap across tile boundaries.
        center=p.center;offset=.42+.10*sin(center.z*19+center.y*9)
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co
            u=max(.04,min(.96,offset+(v[a]-center[a])*2.4))
            w=max(.04,min(.96,.50+(v[b]-center[b])*2.4))
            uv.data[li].uv=((i%4+u)/4,(i//4+w)/4)
def smoothstep(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def bone_dist(p,a,b):
    a,b=V(a),V(b);d=b-a;t=(p-a).dot(d)/d.length_squared
    return (p-a.lerp(b,max(0,min(1,t)))).length,t
def body_weights(p):
    x,y,z=p;side='L' if y<0 else 'R'
    thigh='Thigh.'+side;shin='Shin.'+side;foot='Foot.'+side
    upper='UpperArm.'+side;fore='Forearm.'+side;hand='Hand.'+side
    # smooth hierarchical blend in junction regions; deliberate weights across knees and elbows
    if z<.97:
        q=smoothstep((z-.86)/.19)
        k=smoothstep((z-.49)/.135);ank=smoothstep((z-.14)/.105)
        weights={thigh:(1-q)*k,shin:(1-q)*(1-k)*ank,foot:(1-q)*(1-k)*(1-ank),'Pelvis':q}
        # In armed position, hands remain above pelvis; A pose forearms can be low.
        if abs(y)<.27 or z<.82:return weights
    else:weights={'Pelvis':1-smoothstep((z-1.08)/.21),'Spine':smoothstep((z-1.08)/.21)*(1-smoothstep((z-1.27)/.20)),'Chest':smoothstep((z-1.08)/.21)*smoothstep((z-1.27)/.20)}
    if z>1.54 and abs(y)<.12:
        q=smoothstep((z-1.56)/.09);return {'Chest':1-q,'Head':q}
    u,t=bone_dist(p,*segments[upper][:2]);f,v=bone_dist(p,*segments[fore][:2]);h,w=bone_dist(p,*segments[hand][:2])
    if z>.89 and (abs(y)>.18 or x<-.18):
        # blend shoulder from chest to upper arm, then elbow to forearm
        blend=smoothstep((.21-min(u,f,h))/.12)*smoothstep((abs(y)-.15)/.13 if x>-.17 else (-x-.12)/.12)
        if min(u,f,h)<.13:
            if t>.5 and v<.4:
                j=smoothstep((t-.72)/.46);armw={upper:1-j,fore:j}
            elif f<u or v>.4:
                j=smoothstep((v-.78)/.38);armw={fore:1-j,hand:j}
            else:armw={upper:1}
            weights={k:v*(1-blend) for k,v in weights.items()}
            for k,v in armw.items():weights[k]=weights.get(k,0)+v*blend
    return weights
def set_geo_weights(o,body=False):
    for n in segments:o.vertex_groups.new(name=n)
    if body:
        for v in o.data.vertices:
            ws=body_weights(v.co);ws={k:w for k,w in ws.items() if w>.0001};total=sum(ws.values())
            for k,w in ws.items():o.vertex_groups[k].add([v.index],w/total,'REPLACE')
    else:o.vertex_groups[groups[o]].add(range(len(o.data.vertices)),1,'REPLACE')
def join_objects(objects,name):
    if not objects:return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object;o.name=name
    return o
def create_armature():
    ar=bpy.data.armatures.new('Vanguard skeletal anatomy');o=bpy.data.objects.new('Vanguard Rig',ar);bpy.context.collection.objects.link(o);active(o);o.show_in_front=True
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(a,b,parent) in segments.items():
        eb=ar.edit_bones.new(name);eb.head=a;eb.tail=b
        if parent:eb.parent=ar.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT');return o
def setrot(pb,axis,degrees):
    # axis expressed in the model's rest coordinate space, converted to bone local
    local=pb.bone.matrix_local.to_3x3().inverted()@V(axis)
    pb.rotation_mode='QUATERNION'
    from mathutils import Quaternion
    pb.rotation_quaternion=Quaternion(local,math.radians(degrees))
def pose_reset(rig):
    for b in rig.pose.bones:b.rotation_mode='QUATERNION';b.rotation_quaternion=(1,0,0,0);b.location=(0,0,0)
def pose(rig,kind,f,armed):
    pose_reset(rig);pb=rig.pose.bones
    if kind=='Idle':
        cycle=2*pi*f/48
        pb['Root'].location=pb['Root'].bone.matrix_local.to_3x3().inverted()@V((0,0,.005*sin(cycle)))
        setrot(pb['Chest'],(0,1,0),.7*sin(cycle))
    elif kind=='Run':
        phase=2*pi*f/24
        pb['Root'].location=pb['Root'].bone.matrix_local.to_3x3().inverted()@V((0,0,.038*(1-cos(2*phase))))
        setrot(pb['Chest'],(0,1,0),-5+2*cos(2*phase))
        for side,offset in [('L',0),('R',pi)]:
            p=phase+offset;hip=37*sin(p);knee=8+62*max(0,cos(p))
            setrot(pb['Thigh.'+side],(0,1,0),hip);setrot(pb['Shin.'+side],(0,1,0),-knee);setrot(pb['Foot.'+side],(0,1,0),.42*knee-.28*hip)
            if not armed:
                setrot(pb['UpperArm.'+side],(0,1,0),-hip*.65);setrot(pb['Forearm.'+side],(0,1,0),35)
    elif kind=='Bend':
        q=sin(pi*f/24)
        setrot(pb['Thigh.L'],(0,1,0),35*q);setrot(pb['Shin.L'],(0,1,0),-65*q);setrot(pb['Foot.L'],(0,1,0),25*q)
        if not armed:
            setrot(pb['Forearm.L'],(0,1,0),67*q);setrot(pb['UpperArm.L'],(1,0,0),-10*q)
        else:setrot(pb['Chest'],(0,1,0),-8*q)
def actions(rig,armed):
    scene=bpy.context.scene;scene.render.fps=24;scene.frame_start=0;scene.frame_end=48
    for name,end,step in [('Idle',48,6),('Run',24,3),('Bend',24,3)]:
        rig.animation_data_create();act=bpy.data.actions.new(name);rig.animation_data.action=act
        for f in range(0,end+1,step):
            pose(rig,name,f,armed)
            for b in rig.pose.bones:b.keyframe_insert('rotation_quaternion',frame=f,group=b.name);b.keyframe_insert('location',frame=f,group=b.name)
        rig.animation_data.action=None
        track=rig.animation_data.nla_tracks.new();track.name=name;track.strips.new(name,0,act);track.mute=True
    pose_reset(rig);bpy.context.view_layer.update()
def write_mesh(name):
    deps=bpy.context.evaluated_depsgraph_get();buf=bytearray();total=0
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        ev=o.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles();uv=me.uv_layers.active.data;tr=o.matrix_world;nt=tr.to_3x3().inverted().transposed()
        for t in me.loop_triangles:
            mat=me.materials[me.polygons[t.polygon_index].material_index];i=mat.get('atlas_index',0)
            for li in t.loops:
                v=me.vertices[me.loops[li].vertex_index];p=tr@v.co;n=(nt@me.corner_normals[li].vector).normalized();u,w=uv[li].uv
                col=colors[min(N-1,int(w*N)),min(N-1,int(u*N)),:3];col=np.clip(col,0,1)
                # subdued painted value breakup, increased on hard edges
                if i in (1,2,5,7):col=np.clip(col*(.98+.07*max(n.z,0)),0,1)
                buf+=struct.pack('<hhhbbbBBBHH',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col),round(u*65535),round(w*65535))
        total+=len(me.loop_triangles);ev.to_mesh_clear()
    with open(os.path.join(ROOT,'models',name+'.js'),'w') as f:f.write('window.VV_MESHES=window.VV_MESHES||{};window.VV_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(buf).decode())+';')
    print('MESH',name,total,flush=True)
    if not name.endswith('bend'):
        with open(os.path.join(ROOT,'models',name+'-atlas.png'),'wb') as f:f.write(bytes(bpy.data.images['Vanguard surface atlas • 1024'].packed_file.data))
def camera_render(name,angle=(-3,-4,1.4),scale=2.2,target=(0,0,.96),res=640):
    scene=bpy.context.scene
    bpy.ops.object.camera_add(location=V(target)+V(angle));cam=bpy.context.object;cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.samples=12 if name.endswith('preview') or name.endswith('bend') else 6;scene.cycles.use_denoising=False
    scene.render.resolution_x=res;scene.render.resolution_y=res;scene.render.resolution_percentage=100
    if scene.world is None:scene.world=bpy.data.worlds.new('Neutral studio')
    scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
    lights=[]
    for loc,power,size in [((-3,-4,5),430,4),((1,3,3),290,3),((2,-3,4),230,3)]:
        bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(V((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler();lights.append(l)
    scene.view_settings.view_transform='AgX';scene.render.filepath=os.path.join(ROOT,'previews',name+'.png');bpy.ops.render.render(write_still=True)
    for o in lights+[cam]:bpy.data.objects.remove(o,do_unlink=True)
def rig_and_export(body,armed):
    import bmesh
    # Geometry is welded and checked before rigging. Keep armor, helmet, webbing, gloves, weapon distinct.
    bm=bmesh.new();bm.from_mesh(body.data);print('BODY CONNECTIVITY',len(bm.verts),'nonmanifold edges',sum(not e.is_manifold for e in bm.edges),flush=True);bm.free()
    for o in [body]+list(groups):
        uv_and_apply(o);set_geo_weights(o,o==body)
    cats={}
    for o,b in groups.items():
        cls='Weapon — removable' if o.name.startswith('Energy blaster') else 'Helmet and respirator' if b=='Head' else 'Utility webbing and hip armor' if b=='Pelvis' else 'Gloves' if b.startswith('Hand.') else 'Fitted ballistic armor'
        cats.setdefault(cls,[]).append(o)
    objs=[body]+[join_objects(o,n) for n,o in cats.items()]
    rig=create_armature()
    for o in objs:
        o.parent=rig;mod=o.modifiers.new('Smooth skeletal skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
    # uniform scale + preserved original model orientation in viewer, same actual runtime scale as original Godot rig
    bpy.context.view_layer.update()
    top=max(v.co.z for o in objs for v in o.data.vertices);bottom=min(v.co.z for o in objs for v in o.data.vertices)
    factor=1.95/(top-bottom)
    # resize all geometry / bones in local frame before recording animations
    T=Matrix.Scale(factor,4)@Matrix.Translation((0,0,-bottom))
    for o in objs:o.data.transform(T)
    active(rig);bpy.ops.object.mode_set(mode='EDIT')
    for b in rig.data.edit_bones:b.head=T@b.head;b.tail=T@b.tail
    bpy.ops.object.mode_set(mode='OBJECT')
    actions(rig,armed)
    name='vanguard-shock-trooper-refined'+('-armed' if armed else '')
    pose_reset(rig);bpy.context.view_layer.update()
    write_mesh(name)
    if not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();write_mesh(name+'-bend')
        pose_reset(rig);bpy.context.view_layer.update()
    # Blender editable file: same axes as the reference viewer, rig, packed atlas and actions.
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    bpy.context.preferences.filepaths.save_version=0
    active(rig);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
    # Runtime faces +Z (Blender -Y), just like v0.13.0's old rig. Export merged skin and clip names.
    rig.rotation_euler.z=pi/2
    for track in rig.animation_data.nla_tracks:track.mute=False
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_nla_strips=True,export_apply=False,export_skins=True)
    rig.rotation_euler.z=0
    for track in rig.animation_data.nla_tracks:track.mute=True
    pose_reset(rig);bpy.context.view_layer.update()
    if not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();camera_render(name+'-bend',(-3,4,1.5),2.3,res=560);pose_reset(rig);bpy.context.view_layer.update()
    # models to evaluate in the same neutral lighting; exact RTS view based on game camera.
    camera_render(name+'-preview',(-3,-4,1.3),2.23,res=640)
    camera_render(name+'-front',(-5,0,.20),2.23,res=560)
    camera_render(name+'-rear',(5,0,.20),2.23,res=560)
    camera_render(name+'-side',(0,-5,.20),2.23,res=560)
    camera_render(name+'-rts',(-.8,0,.90),44/.87,res=640)
    print('FINISHED',name,flush=True)
for armed in ([True] if '--armed-only' in sys.argv else [False] if '--unarmed-only' in sys.argv else [False,True]):make(armed)
