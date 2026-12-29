import os, math, bpy
from mathutils import Vector, Matrix
from math import sin,cos,pi
# Share the vehicle geometry/export utilities; do not rebuild vehicles.
exec(open(os.path.join(os.path.dirname(__file__),'build_models.py')).read().split("for name,fn in [('vanguard-apc'")[0])
def palette(heavy):
    global suit,plate,trim,skin,hair,scarf,leather,glow
    suit=material('Combat fabric',(.055,.038,.025) if heavy else (.025,.028,.030),0,.92)
    plate=material('Worn armor',(.19,.125,.085) if heavy else (.105,.115,.125),.45,.58)
    trim=material('Edge reinforcement',(.28,.18,.11) if heavy else (.16,.17,.18),.45)
    skin=material('Skin',(.49,.26,.145),0,.68)
    hair=material('Brown hair',(.062,.029,.013),0,.75)
    scarf=material('Rust red scarf',(.33,.041,.018),0,.88)
    leather=material('Utility leather',(.13,.075,.039),0,.86)
    glow=material('Orange energy', (1,.23,.012),.08,.28)
    p=glow.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.18,.005,1);p.inputs['Emission Strength'].default_value=2.2
def ell(n,p,sc,m,rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=p);o=bpy.context.object;o.scale=sc
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rot:o.rotation_euler=rot
    return finish(o,n,m,0,True)
def taper(n,a,b,profiles,m,segments=12,smooth=True):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=Vector((1,0,0))
    if abs(d.dot(u))>.92:u=Vector((0,1,0))
    u=(u-d*u.dot(d)).normalized();v=d.cross(u);verts=[]
    for t,rx,ry in profiles:
        c=a+(b-a)*t
        for i in range(segments):
            theta=2*pi*i/segments;verts.append(tuple(c+u*(rx*cos(theta))+v*(ry*sin(theta))))
    faces=[tuple(range(segments-1,-1,-1))]
    for j in range(len(profiles)-1):
        for i in range(segments):faces.append((j*segments+i,j*segments+(i+1)%segments,(j+1)*segments+(i+1)%segments,(j+1)*segments+i))
    faces.append(tuple(range((len(profiles)-1)*segments,len(profiles)*segments)))
    o=mesh(n,verts,faces,m,0)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def torso(n,rings,m):
    # rings: z, center x, depth radius, width radius
    verts=[];N=20
    for z,x,rx,ry in rings:
        for i in range(N):
            a=2*pi*i/N;verts.append((x+rx*cos(a),ry*sin(a),z))
    faces=[tuple(range(N-1,-1,-1))]
    for j in range(len(rings)-1):
        for i in range(N):faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    faces.append(tuple(range((len(rings)-1)*N,len(rings)*N)))
    o=mesh(n,verts,faces,m,0)
    for p in o.data.polygons:p.use_smooth=True
    return o
def panel(n,pts,x,depth,m):
    # shape in y,z, extruded along x
    v=[(x,y,z) for y,z in pts]+[(x+depth,y,z) for y,z in pts];N=len(pts)
    f=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]
    for i in range(N):f.append((i,(i+1)%N,(i+1)%N+N,i+N))
    return mesh(n,v,f,m,.006)
def limb_box(n,a,b,w,dep,m,front=.0):
    a,b=Vector(a),Vector(b);mid=(a+b)/2;mid.x+=front
    o=box(n,mid,(dep,w,(b-a).length),m,min(.009,w*.13));o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def line(n,a,b,r,m):
    return taper(n,a,b,[(0,r,r),(1,r,r)],m,8)
def vmark(x,y,z,sz,m= None):
    for s in [-1,1]:line('Vanguard chevron',(x,y+s*sz,z+sz*.6),(x,y,z-sz*.35),sz*.11,m or orange)
def belt(z,width,depth,heavy):
    torso('Utility belt',[(z-.035,0,depth,width),(z+.035,0,depth,width)],leather if heavy else dark)
    box('Belt buckle',(-depth-.009,0,z),(.028,.075,.057),trim,.007)
    for s in [-1,1]:
        for i in range(2):
            y=s*(width*.54+i*.075);x=-depth*.82+i*.045
            box('Utility pouch',(x,y,z-.012),(.073,.064,.115),leather if heavy else suit,.012)
            box('Pouch flap',(x-.04,y,z+.025),(.022,.067,.052),plate,.005)
            box('Pouch clasp',(x-.054,y,z+.005),(.008,.015,.022),trim,.003)
        box('Rear utility case',(depth*.68,s*width*.73,z),(.093,.084,.10),leather if heavy else plate,.011)
def head(heavy,female=False):
    taper('Neck',(0,0,1.53),(0,0,1.68),[(0,.068,.075),(1,.061,.064)],skin if heavy else suit)
    if not heavy:
        torso('Helmet shell',[(1.61,.0,.096,.091),(1.65,.006,.12,.105),(1.74,.005,.127,.105),(1.82,.012,.112,.099),(1.88,.022,.063,.071),(1.89,.025,.02,.025)],plate)
        panel('Angular helmet visor',[(-.095,1.76),(-.082,1.705),(-.036,1.69),(0,1.704),(.036,1.69),(.082,1.705),(.095,1.76)],-.122,.026,dark)
        panel('Orange luminous visor',[(-.083,1.746),(-.07,1.719),(-.032,1.704),(0,1.716),(.032,1.704),(.07,1.719),(.083,1.746)],-.135,.015,glow)
        panel('Respirator mask',[(-.07,1.70),(-.064,1.64),(0,1.612),(.064,1.64),(.07,1.70),(0,1.714)],-.125,.035,dark)
        for s in [-1,1]:
            cyl('Respirator pod',(-.143,s*.054,1.648),.032,.034,trim,'X',16,.004)
            cyl('Respirator dark insert',(-.162,s*.054,1.648),.023,.008,dark,'X',16,.003)
            cyl('Ear armor',(0,s*.105,1.735),.048,.035,dark,'Y',16,.004)
            cyl('Ear orange rim',(0,s*.125,1.735),.034,.008,orange,'Y',18,.003)
        for i in range(5):box('Mask grille',(-.153,0,1.638+i*.010),(.009,.026,.004),trim,.001)
        box('Rear helmet identifier',(.111,0,1.75),(.012,.05,.015),orange,.004)
        for s in [-1,1]:line('Helmet panel seam',(-.06,s*.075,1.85),(.08,s*.07,1.80),.003,trim)
        return
    # sculpted stylized head with shaped jaw, cheekbones, brow and eyes.
    w=.073 if female else .085
    face=torso('Head',[(1.614,-.006,.043,w*.50),(1.634,-.018,.068,w*.74),(1.674,-.006,.084,w*.93),(1.718,.003,.092,w),(1.754,.013,.087,w*.96),(1.792,.022,.072,w*.84),(1.817,.025,.040,w*.54),(1.824,.025,.013,w*.2)],skin)
    for s in [-1,1]:
        ell('Ear',(0,s*w,1.707),(.023,.018,.036),skin)
        
        ell('Eye socket',(-.078,s*w*.49,1.727),(.006,.021,.006),leather)
        ell('Eye',(-.083,s*w*.49,1.727),(.003,.015,.004),white)
        ell('Iris',(-.085,s*w*.48,1.727),(.002,.005,.004),dark)
        line('Eyebrow',(-.084,s*w*.20,1.742),(-.071,s*w*.77,1.746),.0035,hair)
    bridge=ell('Nose bridge',(-.085,0,1.711),(.014,.013,.024),skin)
    nose=ell('Nose tip',(-.096,0,1.691),(.014,.016,.010),skin)
    # Fuse the nose into the stylized face instead of leaving intersecting spheres.
    bpy.ops.object.select_all(action='DESELECT')
    for o in (face,bridge,nose):o.select_set(True)
    bpy.context.view_layer.objects.active=face
    bpy.ops.object.join()
    mod=face.modifiers.new('Sculpted union','REMESH');mod.mode='VOXEL';mod.voxel_size=.0035;mod.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mod=face.modifiers.new('Smooth sculpt','SMOOTH');mod.factor=.75;mod.iterations=4
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ell('Upper lip',(-.079,0,1.662),(.004,.021,.003),leather);ell('Lower lip',(-.079,0,1.656),(.004,.020,.004),skin)
    ell('Hair cap',(.027,0,1.78),(.087,w*1.04,.063),hair)
    # swept strands and tied braid
    for s in [-1,1]:
        for i in range(6):
            y=s*(.012+i*.011);z=1.827-i*.003
            line('Hair lock',(-.032,y,z),(.086,y*.80,1.785-i*.005),.007,hair)
    count=6 if female else 3
    for i in range(count):
        z=1.775-i*.036;x=.11+.016*min(i,3)
        for s in [-1,1]:ell('Braided hair',(x,s*.012,z),(.033,.023,.032),hair,(s*.35,0,0))
    for j in range(2):
        ell('Hair tie',(.132+j*.014,0,1.755-j*(.12 if female else .045)),(.033,.029,.009),dark)
    torso('Folded red scarf',[(1.49,-.007,.102,.107),(1.52,-.012,.107,.116),(1.56,0,.112,.105),(1.59,0,.079,.081),(1.62,0,.067,.072)],scarf)
    for i in range(3):line('Scarf fold',(-.105,-.068,1.52+i*.021),(-.112,.065,1.54+i*.021),.008,scarf)
def weapon(heavy):
    # Clearly fictional exterior energy prop, no working mechanism.
    if not heavy:
        box('Energy blaster main armor',(0,0,0),(.52,.145,.16),plate,.025)
        box('Top armor',(-.10,0,.078),(.30,.155,.05),trim,.014)
        box('Forward energy emitter',(-.293,0,0),(.075,.12,.11),dark,.016)
        box('Amber emitter',(-.336,0,0),(.018,.083,.073),glow,.008)
        for s in [-1,1]:
            box('Glowing side panel',(-.09,s*.077,0),(.24,.018,.034),glow,.007)
            box('Orange faction plate',(.13,s*.08,.025),(.10,.012,.06),orange,.008)
        box('Rear armor',(.27,0,.008),(.15,.116,.14),trim,.024)
        box('Grip',(.09,0,-.106),(.07,.08,.13),dark,.018,(0,-.28,0))
        box('Support hold',(-.18,0,-.075),(.115,.12,.052),dark,.01)
        box('Raised optic shell',(.06,0,.115),(.075,.068,.05),plate,.012)
    else:
        box('Heavy plasma casing',(.06,0,.0),(.55,.22,.21),plate,.03)
        cyl('External circular emitter shell',(-.25,0,0),.17,.32,trim,'X',24,.018)
        cyl('Plasma ring',(-.426,0,0),.154,.035,orange,'X',32,.007)
        cyl('Fictional luminous disc',(-.451,0,0),.115,.015,glow,'X',32,.004)
        for j in range(6):
            a=j*pi/3;box('Emitter armor',(-.34,.16*cos(a),.16*sin(a)),(.22,.063,.07),plate,.012,(a,0,0))
        for s in [-1,1]:
            box('Heavy side orange accent',(.025,s*.116,.015),(.15,.015,.065),orange,.009)
            box('Energy glow plate',(.17,s*.116,.02),(.12,.014,.025),glow,.005)
        box('Rear heavy armor',(.38,0,0),(.19,.14,.17),trim,.025)
        box('Rear hold',(.20,0,-.125),(.085,.085,.15),dark,.015,(0,-.22,0))
        box('Support hold',(-.13,0,-.145),(.145,.12,.058),dark,.015)
        box('Top carry loop',(.04,0,.145),(.22,.065,.037),trim,.01)
        for x in [-.05,.13]:box('Loop mount',(x,0,.115),(.035,.07,.07),dark,.008)
def soldier(heavy=False,female=False,armed=False):
    shoulder=.205 if female else .235
    hip=.151 if female else .145
    torso('Combat undersuit',[(.88,0,.105,hip),(.98,0,.117,hip+.025),(1.10,0,.095,.135),(1.23,0,.11,.163),(1.42,0,.128,shoulder-.018),(1.50,0,.105,shoulder-.035),(1.55,0,.073,.083)],suit)
    torso('Armored torso',[(1.08,-.012,.110,.132),(1.18,-.005,.13,.159),(1.30,-.015,.145,.186),(1.43,-.01,.143,shoulder-.025),(1.49,0,.108,shoulder-.06)],plate)
    panel('Breastplate',[(-.17,1.43),(-.13,1.49),(.13,1.49),(.17,1.43),(.145,1.29),(0,1.25),(-.145,1.29)],-.149,.034,plate)
    panel('Back plate',[(-.13,1.47),(.13,1.47),(.16,1.39),(.12,1.24),(-.12,1.24),(-.16,1.39)],.11,.035,plate)
    vmark(-.185,0,1.40,.037);vmark(.149,0,1.36,.037)
    for i in range(3):
        z=1.20-i*.043;box('Abdominal armor',(-.128,0,z),(.055,.20-i*.022,.035),plate,.009)
    for s in [-1,1]:
        line('Chest harness',(-.14,s*.15,1.48),(-.135,s*.095,1.25),.014,leather if heavy else trim)
        box('Harness clasp',(-.168,s*.122,1.41),(.024,.043,.039),trim,.005)
    belt(1.05,hip+.023,.122,heavy)
    if heavy:belt(1.13,.14,.12,heavy)
    # legs and boots
    for s in [-1,1]:
        h=(0,s*.094,.94);k=(-.008,s*.13,.54);ank=(.012,s*.158,.16)
        taper('Thigh',h,k,[(0,.095,.093),(.22,.102,.093),(.52,.091,.087),(.82,.069,.07),(1,.063,.061)],suit)
        ell('Knee joint',k,(.07,.066,.073),suit)
        taper('Lower leg',k,ank,[(0,.061,.061),(.28,.076,.073),(.60,.065,.061),(1,.048,.045)],suit)
        if not heavy:
            limb_box('Shin plate',(-.07,s*.137,.44),(-.06,s*.153,.20),.115,.06,plate)
            limb_box('Thigh plate',(-.075,s*.10,.87),(-.072,s*.125,.67),.133,.06,plate)
        panel('Kneepad',[(s*.13-.058,.60),(s*.13+.058,.60),(s*.13+.067,.55),(s*.13+.048,.49),(s*.13-.048,.49),(s*.13-.067,.55)],-.081,.039,trim)
        box('Kneepad face',(-.091,s*.13,.55),(.035,.086,.075),plate,.012)
        box('Orange kneepad accent',(-.112,s*.13,.505),(.012,.05,.015),orange,.004)
        box('Thigh cargo pouch',(.01,s*.197,.77),(.13,.068,.15),leather if heavy else plate,.013)
        box('Pouch flap',(-.016,s*.232,.81),(.10,.014,.055),trim,.005)
        for z in [.67,.25]:box('Leg strap clasp',(-.063,s*.146,z),(.025,.055,.036),trim,.006)
        box('Boot sole',(-.065,s*.16,.046),(.245,.135,.071),rubber,.018)
        ell('Boot toe',(-.11,s*.16,.094),(.105,.066,.059),plate)
        ell('Boot upper',(.008,s*.16,.14),(.058,.059,.11),suit)
        for i in range(3):box('Boot strap',(-.046+i*.012,s*.16,.14+i*.035),(.064,.12,.023),trim,.008)
        for i in range(5):box('Boot sole tread',(-.158+i*.044,s*.16,.028),(.03,.143,.026),rubber,.004)
    head(heavy,female)
    # arm positions; weapon points toward front and slightly across body
    if armed:
        rot=Matrix.Rotation(-.75,4,'Z');location=Vector((-.34,0,1.28))
        grip=rot@Vector((.20 if heavy else .09,0,-.125 if heavy else -.106))+location
        support=rot@Vector((-.13 if heavy else -.18,0,-.145 if heavy else -.075))+location
    for s in [-1,1]:
        sh=Vector((0,s*shoulder,1.46))
        if armed:
            hand=grip if s<0 else support
            elbow=Vector((-.045,s*(shoulder+.085),1.20))
            wrist=hand+Vector((.025,s*.032,-.025))
        else:
            elbow=Vector((.0,s*(shoulder+.115),1.225))
            wrist=Vector((-.018,s*(shoulder+.235),1.02))
            hand=wrist+Vector((-.009,s*.025,-.054))
        taper('Upper arm',sh,elbow,[(0,.057,.058),(.22,.067,.073),(.47,.067,.068),(.78,.049,.051),(1,.043,.043)],skin if heavy else suit)
        ell('Elbow',elbow,(.048,.045,.047),skin if heavy else suit)
        taper('Forearm',elbow,wrist,[(0,.049,.05),(.25,.054,.052),(.58,.047,.046),(1,.032,.032)],skin if heavy else suit)
        # overlapping curved armor on shoulders plus exterior plates
        pauldron=ell('Shoulder shell',sh+Vector((0,s*.021,.013)),(.11,.092,.057),plate,(s*.35,0,0))
        ell('Overlapping shoulder layer',sh+Vector((0,s*.046,-.034)),(.10,.076,.036),trim,(s*.32,0,0))
        panel('Shoulder front armor',[(s*shoulder-.056,1.51),(s*shoulder+.056,1.51),(s*shoulder+.069,1.445),(s*shoulder-.069,1.445)],-.08,.018,plate)
        for dx in [-.05,.05]:cyl('Shoulder rivets',(dx,s*(shoulder+.077),1.46),.008,.009,steel,'Y',8,.001)
        box('Shoulder orange mark',(-.098,s*shoulder,1.48),(.015,.056,.016),orange,.005)
        a=elbow.lerp(wrist,.14);b=elbow.lerp(wrist,.94)
        taper('Forearm gauntlet',a,b,[(0,.058,.056),(.2,.061,.061),(.8,.046,.048),(1,.041,.042)],plate,10,False)
        limb_box('Gauntlet face plate',a,b,.065,.035,trim,-.047)
        ell('Gloved hand',hand,(.039,.034,.052),dark)
        if not armed:
            for i in range(4):
                p=hand+Vector((-.022,(i-1.5)*.014,-.032));ell('Finger',p+Vector((-.004,0,-.023)),(.012,.009,.032),skin if heavy else dark)
            ell('Thumb',hand+Vector((-.024,-s*.026,-.019)),(.016,.013,.029),skin if heavy else dark)
        else:
            for i in range(4):ell('Grip fingers',hand+Vector((-.022,(i-1.5)*.012,-.018)),(.016,.009,.022),skin if heavy else dark)
    if armed:
        before=set(bpy.data.objects);weapon(heavy)
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-before:o.matrix_world=Matrix.Translation(location)@rot@o.matrix_world
def run():
    for name,h,f in [('vanguard-shock-trooper',False,False),('vanguard-enforcer-female',True,True),('vanguard-enforcer-male',True,False)]:
        for armed in (False,True):
            reset();palette(h);soldier(h,f,armed);export(name+('-armed' if armed else ''))
    for name,h in [('vanguard-energy-blaster',False),('vanguard-plasma-cannon',True)]:
        reset();palette(h);weapon(h);export(name)
run()
