import os, math, bpy
from mathutils import Vector, Matrix
from math import sin,cos,pi
# Share the vehicle geometry/export utilities; do not rebuild vehicles.
exec(open(os.path.join(os.path.dirname(__file__),'build_models.py')).read().split("for name,fn in [('vanguard-apc'")[0])
def palette(heavy):
    global suit,plate,trim,skin,hair,scarf,leather,glow,propmetal,propedge,lip
    suit=material('Combat fabric',(.055,.038,.025) if heavy else (.025,.028,.030),0,.92)
    plate=material('Worn armor',(.19,.125,.085) if heavy else (.105,.115,.125),.45,.58)
    trim=material('Edge reinforcement',(.28,.18,.11) if heavy else (.16,.17,.18),.45)
    skin=material('Skin',(.49,.26,.145),0,.68)
    hair=material('Brown hair',(.062,.029,.013),0,.75)
    scarf=material('Rust red scarf',(.33,.041,.018),0,.88)
    leather=material('Utility leather',(.13,.075,.039),0,.86)
    glow=material('Orange energy', (1,.23,.012),.08,.28)
    p=glow.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.18,.005,1);p.inputs['Emission Strength'].default_value=1.2
    propmetal=material('Charcoal machined alloy',(.070,.076,.079),.68,.37)
    propedge=material('Dark bronze steel',(.13,.105,.079),.63,.40)
    lip=material('Natural lip tone',(.29,.095,.073),0,.76)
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
def head_geometry(heavy,female=False):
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
    w=.082 if female else .087
    face=torso('Head',[(1.614,-.014,.042,w*(.38 if female else .56)),(1.634,-.018,.067,w*(.63 if female else .83)),(1.674,-.006,.083,w*.91),(1.702,-.002,.088,w),(1.729,.003,.088,w*.96),(1.754,.012,.087,w*.96),(1.792,.022,.072,w*.84),(1.817,.025,.040,w*.54),(1.824,.025,.013,w*.2)],skin)
    for s in [-1,1]:
        ell('Ear',(0,s*w,1.707),(.023,.018,.036),skin)
        
        ell('Eye socket',(-.078,s*w*.49,1.727),(.006,.021,.007 if female else .0055),leather)
        ell('Eye',(-.083,s*w*.49,1.727),(.003,.015,.005 if female else .0035),white)
        ell('Iris',(-.085,s*w*.48,1.727),(.002,.006,.005 if female else .004),dark)
        line('Eyebrow',(-.084,s*w*.20,1.742),(-.071,s*w*.77,1.746+(0.005 if female else 0)),.0025 if female else .0045,hair)
    bridge=ell('Nose bridge',(-.085,0,1.711),(.011 if female else .015,.011 if female else .014,.022),skin)
    nose=ell('Nose tip',(-.096,0,1.691),(.012 if female else .015,.014 if female else .017,.010),skin)
    # Fuse the nose into the stylized face instead of leaving intersecting spheres.
    bpy.ops.object.select_all(action='DESELECT')
    for o in (face,bridge,nose):o.select_set(True)
    bpy.context.view_layer.objects.active=face
    bpy.ops.object.join()
    mod=face.modifiers.new('Sculpted union','REMESH');mod.mode='VOXEL';mod.voxel_size=.0035;mod.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mod=face.modifiers.new('Smooth sculpt','SMOOTH');mod.factor=.75;mod.iterations=4
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ell('Upper lip',(-.081,0,1.662),(.005,.023 if female else .020,.004),lip)
    ell('Lower lip',(-.080,0,1.655),(.005,.021,.005 if female else .0035),lip if female else skin)
    if not female:
        # faint jaw stubble expressed as dark material in a small chin patch
        stubble=material('Short dark stubble',(.18,.087,.045),0,.91)
        ell('Chin stubble',(-.059,0,1.637),(.012,.036,.012),stubble)
    ell('Hair cap',(.027,0,1.78),(.092,w*1.04,.064),hair)
    if female:
        # parted swept hair and temple locks, leaving face unobscured
        for side in (-1,1):
            taper('Swept temple lock',(-.035,side*.063,1.79),(.021,side*.082,1.689),[(0,.023,.023),(.3,.025,.020),(.66,.016,.014),(1,.006,.006)],hair,10)
        for i in range(5):
            taper('Swept fringe',(-.055,-.052+i*.018,1.79),(.045,-.066+i*.024,1.822),[(0,.011,.014),(.45,.019,.016),(1,.009,.009)],hair,10)

    # swept strands and tied braid
    for s in [-1,1]:
        for i in range(6):
            y=s*(.012+i*.011);z=1.827-i*.003
            line('Hair lock',(-.032,y,z),(.086,y*.80,1.785-i*.005),.007,hair)
    count=8 if female else 3
    for i in range(count):
        z=1.775-i*(.038 if female else .036);x=.11+.016*min(i,3)
        for s in [-1,1]:ell('Braided hair',(x,s*.012,z),(.035 if female else .030,.026 if female else .022,.031),hair,(s*.35,0,0))
    for j in range(2):
        ell('Hair tie',(.132+j*.014,0,1.755-j*(.12 if female else .045)),(.033,.029,.009),dark)
    torso('Folded red scarf',[(1.49,-.007,.102,.107),(1.52,-.012,.107,.116),(1.56,0,.112,.105),(1.59,0,.079,.081),(1.62,0,.067,.072)],scarf)
    for i in range(3):line('Scarf fold',(-.105,-.068,1.52+i*.021),(-.112,.065,1.54+i*.021),.008,scarf)
def head(heavy,female=False):
    before=set(bpy.data.objects)
    head_geometry(heavy,female)
    bpy.context.view_layer.update()
    pivot=Vector((0,0,1.632 if heavy else 1.61))
    scale=Matrix.Diagonal((1.06,1.075 if female else 1.045,.81 if heavy else .84,1))
    transform=Matrix.Translation(pivot)@scale@Matrix.Translation(-pivot)
    for o in set(bpy.data.objects)-before:
        if o.name.startswith(('Neck','Folded red scarf','Scarf fold')):continue
        o.matrix_world=transform@o.matrix_world
def prop_shell(n,rings,m):
    # purely exterior sculpted silhouette of fictional energy hardware
    # ring: long-axis x, half-width y, half-height z, center-height
    verts=[]
    for x,w,h,z in rings:
        c=min(w,h)*.32
        verts.extend([(x,-w+c,z-h),(x,w-c,z-h),(x,w,z-h+c),(x,w,z+h-c),(x,w-c,z+h),(x,-w+c,z+h),(x,-w,z+h-c),(x,-w,z-h+c)])
    faces=[tuple(range(7,-1,-1))]
    for j in range(len(rings)-1):
        for i in range(8):faces.append((j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i))
    faces.append(tuple(range((len(rings)-1)*8,len(rings)*8)))
    return mesh(n,verts,faces,m,.003)
def weapon(heavy):
    # Fictional exterior video game energy props; no internal or functional design.
    if not heavy:
        prop_shell('Angled alloy body',[(-.42,.051,.056,0),(-.34,.066,.070,0),(-.10,.070,.080,0),(.15,.066,.075,.006),(.24,.055,.058,.005)],propmetal)
        prop_shell('Forward emitter shroud',[(-.50,.036,.037,0),(-.47,.05,.043,0),(-.34,.051,.047,0)],propedge)
        box('Recessed orange emitter',(-.504,0,0),(.008,.047,.044),glow,.003)
        prop_shell('Upper angular cover',[(-.34,.052,.022,.07),(-.20,.062,.032,.079),(.15,.052,.020,.073)],propedge)
        prop_shell('Rear stock silhouette',[(.20,.049,.045,.009),(.31,.038,.045,.008),(.42,.046,.078,.0),(.45,.044,.072,0)],propmetal)
        box('Rear protective finish',(.454,0,0),(.024,.088,.145),rubber,.008)
        for s in [-1,1]:
            box('Thin bronze exterior plate',(-.065,s*.070,.018),(.22,.012,.070),propedge,.007)
            box('Thin orange indicator',(-.16,s*.079,.023),(.097,.006,.009),orange,.002)
            for x in [-.29,-.245,-.20]:box('Indented visual armor groove',(x,s*.069,-.012),(.009,.006,.061),dark,.001)
            for x in [-.14,.015,.12]:cyl('Decorative surface fastener',(x,s*.079,.044),.006,.006,steel,'Y',10,.001)
        box('Rear grip',(.09,0,-.106),(.055,.067,.135),dark,.009,(0,-.25,0))
        box('Forward support hold',(-.20,0,-.075),(.125,.093,.044),rubber,.007)
        box('Low profile visual optics',(.023,0,.117),(.094,.052,.031),propmetal,.006)
        box('Optic indicator',(-.024,0,.117),(.008,.025,.016),glass,.003)
    else:
        prop_shell('Heavy alloy energy housing',[(-.35,.087,.092,0),(-.15,.095,.102,0),(.10,.092,.096,0),(.29,.072,.077,.0)],propmetal)
        # elongated slender visual emitter housing; no real internals
        cyl('External energy housing',(-.41,0,0),.115,.42,propmetal,'X',32,.007)
        cyl('Forward steel collar',(-.61,0,0),.109,.064,propedge,'X',32,.005)
        cyl('Recessed orange energy surface',(-.646,0,0),.081,.008,glow,'X',32,.003)
        cyl('Narrow exterior collar',(-.29,0,0),.119,.046,propedge,'X',32,.004)
        for j in range(6):
            a=j*pi/3;box('Angular outer casing rib',(-.45,.108*cos(a),.108*sin(a)),(.22,.031,.028),propedge,.004,(a,0,0))
        for s in [-1,1]:
            box('Armor face panel',(.015,s*.095,.018),(.25,.012,.090),propedge,.007)
            box('Subtle orange marker',(-.02,s*.103,.035),(.084,.006,.012),orange,.002)
            for i in range(4):box('Decorative surface groove',(.045+i*.033,s*.104,-.024),(.010,.004,.046),dark,.001)
            for x in [-.09,.12]:cyl('Exterior bolt',(x,s*.103,.068),.007,.009,steel,'Y',10,.001)
        prop_shell('Tapered rear housing',[(.26,.072,.071,0),(.40,.062,.062,0),(.48,.049,.065,.01)],propedge)
        box('Rear hold',(.20,0,-.125),(.068,.073,.15),rubber,.009,(0,-.22,0))
        box('Forward support hold',(-.18,0,-.12),(.155,.095,.048),rubber,.007)
        box('Low profile carry loop',(.04,0,.131),(.20,.052,.023),propmetal,.005)
        for x in [-.045,.125]:box('Loop exterior mount',(x,0,.110),(.026,.052,.044),propedge,.005)
def soldier(heavy=False,female=False,armed=False):
    shoulder=.194 if female else .235
    hip=.177 if female else .145
    torso('Combat undersuit',[(.88,0,.105,hip),(.98,0,.117,hip+.014),(1.10,0,.091,.111 if female else .135),(1.23,0,.105,.142 if female else .163),(1.42,0,.128,shoulder-.018),(1.50,0,.105,shoulder-.035),(1.55,0,.073,.083)],suit)
    torso('Armored torso',[(1.08,-.012,.106,.114 if female else .132),(1.18,-.005,.118,.128 if female else .159),(1.30,-.02,.148 if female else .145,.164 if female else .186),(1.40,-.018,.152 if female else .143,shoulder-.025),(1.49,0,.108,shoulder-.06)],plate)
    panel('Breastplate',[(-.145 if female else -.17,1.43),(-.106 if female else -.13,1.49),(.106 if female else .13,1.49),(.145 if female else .17,1.43),(.111 if female else .145,1.29),(0,1.25),(-.111 if female else -.145,1.29)],-.158 if female else -.149,.034,plate)
    if female:
        for sign in (-1,1):
            # sculpted exterior segmented armor follows the curved torso
            ell('Contoured armored chest',(-.13,sign*.066,1.375),(.043,.080,.072),plate)
            line('Curved chest armor seam',(-.167,sign*.112,1.35),(-.15,sign*.091,1.29),.005,trim)
    panel('Back plate',[(-.13,1.47),(.13,1.47),(.16,1.39),(.12,1.24),(-.12,1.24),(-.16,1.39)],.11,.035,plate)
    vmark(-.185,0,1.40,.037);vmark(.149,0,1.36,.037)
    for i in range(3):
        z=1.20-i*.043;box('Abdominal armor',(-.128 if not female else -.112,0,z),(.055,(.17 if female else .20)-i*.018,.035),plate,.009)
    for s in [-1,1]:
        line('Chest harness',(-.14,s*.15,1.48),(-.135,s*.095,1.25),.014,leather if heavy else trim)
        box('Harness clasp',(-.168,s*.122,1.41),(.024,.043,.039),trim,.005)
    belt(1.025 if female else 1.05,hip+.013,.122,heavy)
    if heavy:belt(1.13,.116 if female else .14,.115,heavy)
    # legs and boots
    for s in [-1,1]:
        h=(0,s*(.110 if female else .094),.94);k=(-.008,s*.13,.54);ank=(.012,s*.158,.16)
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
        support=rot@Vector((-.18 if heavy else -.20,0,-.12 if heavy else -.075))+location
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
        ell('Gloved hand',hand,(.034 if female else .039,.030 if female else .034,.047 if female else .052),dark)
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
    bpy.context.preferences.filepaths.save_version=0
    for name,h,f in [('vanguard-shock-trooper',False,False),('vanguard-enforcer-female',True,True),('vanguard-enforcer-male',True,False)]:
        for armed in (False,True):
            reset();palette(h);soldier(h,f,armed);export(name+('-armed' if armed else ''))
    for name,h in [('vanguard-energy-blaster',False),('vanguard-plasma-cannon',True)]:
        reset();palette(h);weapon(h);export(name)
run()
