import bpy, math, os, sys, struct, base64, json
from mathutils import Vector
from math import sin, cos, pi
OUT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
def material(name,rgb,metal=.15,rough=.72):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*rgb,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    return m
def reset():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    global armor,edge,dark,rubber,orange,glass,steel,cloth,white,red,light
    armor=material('Vanguard earth brown',(.30,.22,.15),.35)
    edge=material('Secondary armor',(.22,.16,.11),.40)
    dark=material('Graphite',(.065,.065,.060),.45)
    rubber=material('Rubber',(.032,.030,.027),.05)
    orange=material('Burnt orange',(.83,.27,.055),.20)
    glass=material('Armored glazing',(.035,.065,.078),.5,.25)
    steel=material('Gunmetal',(.16,.15,.13),.65,.45)
    cloth=material('Canvas',(.18,.15,.09),0,.92)
    white=material('Insignia',(.72,.65,.49),.07)
    red=material('Red lamps',(.8,.025,.014),.15)
    light=material('White lamps',(.85,.85,.7),.12)
def finish(o,n,m,b=.025,smooth=False):
    o.name=n; o.data.materials.append(m)
    if b:
        mod=o.modifiers.new('Machined edges','BEVEL'); mod.width=b; mod.segments=2
        mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def box(n,loc,dim,m= None,b=.025,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rot:o.rotation_euler=rot
    return finish(o,n,m or armor,b)
def cyl(n,loc,r,depth,m,axis='Y',v=24,b=.015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=depth,location=loc);o=bpy.context.object
    if axis=='Y':o.rotation_euler.x=pi/2
    if axis=='X':o.rotation_euler.y=pi/2
    return finish(o,n,m,b,True)
def mesh(n,verts,faces,m,b=.02):
    me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);return finish(o,n,m,b)
def hull(n,rings,m= None,b=.035):
    # rings: z, half width, front x, rear x, chamfer
    verts=[]
    for z,w,f,r,c in rings:verts.extend([(f,-w+c,z),(f+c,-w,z),(r-c,-w,z),(r,-w+c,z),(r,w-c,z),(r-c,w,z),(f+c,w,z),(f,w-c,z)])
    faces=[tuple(range(7,-1,-1))]
    for j in range(len(rings)-1):
        for i in range(8):faces.append((j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i))
    faces.append(tuple(range((len(rings)-1)*8,len(rings)*8)))
    return mesh(n,verts,faces,m or armor,b)
def bolt(x,y,z,axis='Y',r=.035):
    cyl('Fastener',(x,y,z),r,.025,steel,axis,8,.004)
def roofpack(x,y,z):
    box('Canvas stowage',(x,y,z),(.64,.36,.25),cloth,.07)
    for dx in [-.19,.19]:box('Stowage strap',(x+dx,y,z+.12),(.055,.37,.025),edge,.008)
def hatch(x,y,z,sz=.6):
    box('Hatch frame',(x,y,z),(sz,sz,.085),dark,.045)
    box('Armored hatch',(x,y,z+.055),(sz*.86,sz*.86,.09),armor,.045)
    box('Hatch handle',(x-.15,y,z+.13),(.06,.22,.06),steel,.015)
def grille(x,y,z,dx=.67,dy=.72):
    box('Engine grill',(x,y,z),(dx,dy,.045),dark,.018)
    for i in range(9):box('Vent louver',(x-dx*.42+i*dx*.105,y,z+.031),(.027,dy*.88,.035),steel,.004)
def antenna(x,y,z):
    cyl('Antenna base',(x,y,z),.075,.13,dark,'Z',12)
    cyl('Radio antenna',(x,y,z+.56),.018,1.1,steel,'Z',10,.003)
def lamps(x,w,z,rear=False):
    for s in [-1,1]:
        box('Light housing',(x,s*w,z),(.10,.39,.19),dark,.035)
        box('Lamp',(x+(.056 if rear else -.056),s*w,z),(.024,.27,.085),red if rear else light,.01)
def stripe(x,y,z,s,slant=.22):
    # parallelogram on side facing out
    verts=[(x,y,z-.19),(x+.14,y,z-.19),(x+.14+slant,y,z+.19),(x+slant,y,z+.19)]
    if s<0:verts.reverse()
    mesh('Vanguard orange stripe',verts,[(0,1,2,3)],orange,0)
def emblem(x,y,z,s):
    # stylized open triangular Vanguard emblem on vertical side
    pts=[(-.25,.17),(.25,.17),(0,-.22)]
    for i in range(3):
        a,b=pts[i],pts[(i+1)%3]; vx=b[0]-a[0];vz=b[1]-a[1];l=math.hypot(vx,vz);nx=-vz/l*.035;nz=vx/l*.035
        verts=[(x+a[0]+nx,y,z+a[1]+nz),(x+b[0]+nx,y,z+b[1]+nz),(x+b[0]-nx,y,z+b[1]-nz),(x+a[0]-nx,y,z+a[1]-nz)]
        if s<0:verts.reverse()
        mesh('Vanguard emblem',verts,[(0,1,2,3)],white,0)
def station(x,y,z):
    cyl('Remote station ring',(x,y,z),.28,.13,dark,'Z',24)
    box('Remote station body',(x,y,z+.24),(.64,.46,.32),edge,.06)
    box('Orange ID plate',(x+.13,y-.24,z+.24),(.31,.025,.24),orange,.015)
    cyl('Remote gun',(x-.64,y+.055,z+.24),.052,.82,steel,'X',16)
    box('Optics',(x-.32,y-.11,z+.25),(.10,.17,.17),glass,.02)
def wheel(x,y,z,r=.68):
    s=1 if y>0 else -1
    cyl('APC all terrain tire',(x,y,z),r,.45,rubber,'Y',40,.07)
    for i in range(26):
        a=i*2*pi/26
        for off in [-.125,.125]:
            box('Raised tire tread',(x+sin(a)*(r-.017),y+off,z+cos(a)*(r-.017)),(.14,.20,.065),rubber,.008,(0,a,0))
    cyl('Wheel rim',(x,y+s*.235,z),r*.62,.07,steel,'Y',32)
    cyl('Hub',(x,y+s*.285,z),r*.36,.08,edge,'Y',24)
    for i in range(7):
        a=i*2*pi/7;bolt(x+sin(a)*r*.47,y+s*.29,z+cos(a)*r*.47,'Y',.038)
def apc():
    hull('APC lower hull',[(.65,1.05,-3.05,3.35,.35),(1.05,1.44,-3.55,3.55,.32),(1.56,1.49,-3.5,3.55,.25)],dark)
    hull('Armored transport hull',[(1.35,1.46,-3.50,3.54,.29),(1.88,1.48,-3.50,3.54,.24),(2.65,1.19,-1.96,3.41,.2),(2.74,1.1,-1.81,3.32,.15)],armor)
    for s in [-1,1]:
        for x in [-2.43,-.83,.77,2.37]:wheel(x,s*1.35,.69)
        for i,x in enumerate([-1.38,-.50,.40,1.30,2.20]):
            box('Side modular armor',(x,s*1.38,1.97),(.81,.12,.43),armor,.035)
            for dx in [-.31,.31]:bolt(x+dx,s*1.45,2.10)
        box('Orange identification panel',(.53,s*1.452,1.96),(1.24,.025,.36),orange,.008)
        for k in range(3):stripe(-.27+k*.21,s*1.47,1.96,s)
        emblem(-1.22,s*1.46,1.98,s)
        for x in [1.73,2.47]:
            box('Side canvas pack',(x,s*1.54,2.04),(.58,.26,.42),cloth,.06)
            for d in [-.16,.16]:box('Pack straps',(x+d,s*1.68,2.04),(.055,.04,.45),edge,.008)
        box('Mirror support',(-2.49,s*1.40,2.37),(.12,.33,.10),dark,.015)
        box('Armored mirror',(-2.49,s*1.60,2.46),(.15,.16,.31),dark,.025)
        box('Side window',(-2.21,s*1.18,2.38),(.50,.07,.29),glass,.025,(0,-.42,0))
    # sloped front windows (plane normal angled forward/up)
    for s in [-1,1]:
        box('Windscreen armor',(-2.27,s*.55,2.49),(.75,.91,.095),dark,.04,(0,-.46,0))
        box('Armored windscreen',(-2.29,s*.55,2.54),(.61,.77,.055),glass,.035,(0,-.46,0))
        box('Orange bow panel',(-3.16,s*.93,2.04),(.42,.36,.035),orange,.015,(0,-.46,s*.05))
    lamps(-3.49,1.02,1.70);lamps(3.55,1.10,1.75,True)
    box('Rear troop ramp frame',(3.53,0,1.91),(.15,1.72,1.40),dark,.04)
    box('Rear troop ramp',(3.63,0,1.92),(.12,1.58,1.31),armor,.045)
    for y in [-.62,.62]:box('Ramp hinge',(3.72,y,1.31),(.14,.27,.16),steel,.025)
    station(-.46,0,2.77);hatch(-1.44,.52,2.75,.65);hatch(1.47,0,2.76,.92);grille(2.62,0,2.76,.77,.78)
    for s in [-1,1]:
        antenna(3.0,s*.86,2.77);roofpack(.84,s*.92,2.86)
def track(s):
    y=s*1.48;z=.75; r=.61; l=2.82
    # closed capsule track with robust individual shoes
    pts=[]
    for i in range(19):
        a=-pi/2+i*pi/18;pts.append((l+r*cos(a),z+r*sin(a)))
    for i in range(19):
        a=pi/2+i*pi/18;pts.append((-l+r*cos(a),z+r*sin(a)))
    # sample two straight spans
    path=[]
    for j,p in enumerate(pts):
        nxt=pts[(j+1)%len(pts)]; d=math.dist(p,nxt); n=max(1,round(d/.20))
        for k in range(n):
            t=k/n;path.append((p[0]+(nxt[0]-p[0])*t,p[1]+(nxt[1]-p[1])*t))
    for j,(x,zz) in enumerate(path):
        nx,nz=path[(j+1)%len(path)];ang=-math.atan2(nz-zz,nx-x)
        box('Track shoe',(x,y,zz),(.20,.59,.12),dark,.012,(0,ang,0))
        box('Raised track pad',(x,y,zz),(.11,.61,.135),steel,.008,(0,ang,0))
    for i,x in enumerate([-2.28,-1.37,-.46,.46,1.37,2.28]):
        cyl('Road wheel',(x,y,.65),.46,.45,rubber,'Y',28,.035)
        cyl('Wheel rim',(x,y+s*.245,.65),.39,.06,steel,'Y',24)
        cyl('Hub',(x,y+s*.29,.65),.17,.08,edge,'Y',20)
    for x in [-l,l]:cyl('End sprocket',(x,y,z),.49,.45,steel,'Y',24)
def tank():
    hull('Lower tracked hull',[(.55,1.17,-2.95,3.12,.25),(1.15,1.45,-3.32,3.32,.24),(1.52,1.46,-3.4,3.39,.19)],dark)
    hull('Main armored hull',[(1.17,1.78,-3.32,3.39,.24),(1.83,1.78,-3.37,3.39,.19),(2.05,1.54,-2.47,3.32,.17)],armor)
    for s in [-1,1]:
        track(s)
        for x in [-2.66,-1.80,-.90,0,.9,1.8,2.66]:
            box('Skirt armor panel',(x,s*1.73,1.66),(.86,.14,.53),armor,.025)
            for dx in [-.29,.29]:
                bolt(x+dx,s*1.81,1.84);bolt(x+dx,s*1.81,1.47)
        box('Orange glacis accent',(-2.72,s*1.27,1.99),(.58,.42,.045),orange,.013,(0,-.21,0))
    lamps(-3.38,1.32,1.75);lamps(3.39,1.30,1.72,True)
    for y in [-.47,.47]:grille(2.77,y,2.07,.75,.73)
    cyl('Turret bearing',(.25,0,2.09),1.08,.22,dark,'Z',48)
    hull('Angular turret',[(2.15,1.16,-1.70,2.28,.28),(2.45,1.55,-2.12,2.50,.42),(3.10,1.28,-1.42,2.37,.37),(3.20,1.12,-1.21,2.16,.32)],armor,.06)
    box('Gun mantlet',(-1.87,0,2.67),(.49,.65,.58),dark,.08)
    for x,r,d in [(-2.35,.22,.82),(-3.25,.17,1.13),(-4.37,.145,1.1),(-5.01,.19,.24)]:
        cyl('Main cannon section',(x,0,2.67),r,d,steel,'X',32,.012)
    cyl('Muzzle shadow',(-5.142,0,2.67),.116,.016,dark,'X',32,.002)
    for s in [-1,1]:
        for x in [1.52,2.11]:box('Turret rear stowage',(x,s*1.25,2.74),(.50,.32,.38),cloth,.055)
        box('Turret orange ID panel',(.71,s*1.46,2.67),(1.05,.034,.36),orange,.012)
        emblem(-.29,s*1.47,2.68,s)
        antenna(1.95,s*.83,3.24)
    hatch(.12,-.55,3.23,.67);hatch(.94,.46,3.23,.67);station(.55,-.56,3.36)
    box('Panoramic sensor',(1.13,.62,3.49),(.33,.35,.39),edge,.05)
    box('Sensor lens',(.95,.62,3.51),(.04,.24,.20),glass,.015)
def export(name):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'models',name+'.blend'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'models',name+'.glb'),export_format='GLB',export_apply=True)
    deps=bpy.context.evaluated_depsgraph_get();buf=bytearray();total=0
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        ev=o.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles();mat=o.data.materials[0]
        co=mat.diffuse_color[:3]; color=tuple(min(255,round((x**(1/2.2))*255)) for x in co)
        tr=o.matrix_world; nt=tr.to_3x3().inverted().transposed()
        for t in me.loop_triangles:
            for li in t.loops:
                v=me.vertices[me.loops[li].vertex_index]
                p=tr@v.co; n=(nt@me.corner_normals[li].vector).normalized()
                buf+=struct.pack('<hhhbbbBBB',*(round(x*1000) for x in p),*(round(x*127) for x in n),*color)
        total+=len(me.loop_triangles);ev.to_mesh_clear()
    with open(os.path.join(OUT,'models',name+'.js'),'w') as f:f.write('window.VV_MESHES=window.VV_MESHES||{};window.VV_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(buf).decode())+';')
    print('MODEL',name,'triangles',total)
for name,fn in [('vanguard-apc',apc),('vanguard-tank',tank)]:
    reset();fn();export(name)
