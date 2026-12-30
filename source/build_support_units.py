"""Refined scout and medic, standalone fictional props, and Vanguard palette pass.
Preserves approved skeletal anatomy, wraps armor around the rear and keeps props removable.
Run with Blender --background --python source/build_support_units.py -- --role scout|medic|shock|scout-prop|medic-prop.
"""
import os,sys,math,bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,pi
src=open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0]
exec(src)
role=sys.argv[sys.argv.index('--role')+1]
# A shared warm faction palette, role accents compete neither with silhouette nor faction color.
swatches[0]=('Charcoal field textile',(.115,.105,.094),0,.87)
swatches[1]=('Earth brown armored ceramic',(.40,.333,.26),.45,.64)
swatches[2]=('Burnished warm alloy',(.47,.414,.343),.52,.55)
swatches[4]=('Burnt orange identity',(.62,.315,.135),.24,.66)
swatches[5]=('Warm brown steel',(.30,.24,.18),.52,.62)
swatches[7]=('Recessed graphite',(.174,.157,.137),.28,.70)
swatches[8]=('Brown webbing',(.225,.179,.137),0,.88)
swatches += [('Copper oxide panel',(.47,.265,.125),.33,.65),('Dark hair',(.16,.095,.055),0,.87),('Medical ivory',(.70,.65,.55),.20,.69),('Natural facial detail',(.35,.195,.13),0,.81)]
if role.startswith('scout'):
    swatches[12]=('Warm deep skin',(.43,.265,.16),0,.78)
    swatches[13]=('Dark swept hair',(.16,.095,.055),0,.86)
    swatches[14]=('Copper scout shoulder',(.53,.285,.13),.30,.65)
    swatches[15]=('Natural facial detail',(.29,.145,.10),0,.81)
if role.startswith('medic'):
    swatches[6]=('Medical cyan',(.125,.80,.92),.08,.29)
    swatches[10]=('Medical cyan core',(.58,1,.98),.06,.25)
    swatches[13]=('Medical dark oxide',(.52,.20,.10),.12,.73)
# Reuse UV layout exactly. Add new tile materials for selected panels.
def atlas_repack():
    global M,atlas,colors
    old=[im for im in bpy.data.images if im.name.startswith('Vanguard surface atlas')]
    for im in old:im.name='OldAtlas'
    mats()
    for m in M:m.use_fake_user=True
    if role.startswith('medic'):
        for i,col in [(6,(.03,.72,1.)),(10,(.32,1.,1.))]:
            p=M[i].node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*col,1)
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        for i,m in enumerate(list(o.data.materials)):
            if m and 'atlas_index' in m:o.data.materials[i]=M[m['atlas_index']]
        if 'SurfaceAtlas' in o.data.uv_layers:
            uv=o.data.uv_layers['SurfaceAtlas'];o.data.uv_layers.active=uv;uv.active_render=True
            for other in list(o.data.uv_layers):
                if other.name!='SurfaceAtlas':o.data.uv_layers.remove(other)
    for im in old:bpy.data.images.remove(im,do_unlink=True)
def bone_for(o,p):
    vs=[o.data.vertices[i] for i in p.vertices]
    w={}
    for v in vs:
        for g in v.groups:w[o.vertex_groups[g.group].name]=w.get(o.vertex_groups[g.group].name,0)+g.weight
    return max(w,key=w.get) if w else ''
def recolor_face(o,p,newidx):
    oldidx=o.data.materials[p.material_index].get('atlas_index',0)
    if oldidx==newidx:return
    if M[newidx].name not in o.data.materials:o.data.materials.append(M[newidx])
    p.material_index=list(o.data.materials).index(M[newidx])
    uv=o.data.uv_layers.active
    for i in p.loop_indices:
        u,v=uv.data[i].uv
        uv.data[i].uv=((u*4-oldidx%4+newidx%4)/4,(v*4-oldidx//4+newidx//4)/4)
def cut_faces(o,fn):
    bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table()
    doomed=[f for f in bm.faces if fn(f)]
    if doomed:bmesh.ops.delete(bm,geom=doomed,context='FACES')
    unused=[v for v in bm.verts if not v.link_faces]
    if unused:bmesh.ops.delete(bm,geom=unused,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
def add_rigged(parts,name,rig):
    for o in parts:
        uv_and_apply(o);set_geo_weights(o)
    o=join_objects(parts,name)
    o.parent=rig;mod=o.modifiers.new('Smooth skeletal skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
    return o
def rig_setup():
    global segments,groups,rig
    rig=bpy.data.objects['Vanguard Rig'];pose_reset(rig)
    rig.rotation_euler.z=0
    for t in rig.animation_data.nla_tracks:t.mute=True
    segments={b.name:(b.head_local.copy(),b.tail_local.copy(),b.parent.name if b.parent else None) for b in rig.data.bones}
    groups={}
    bpy.context.view_layer.update()
def add_collar():
    z=segments['Head'][0].z
    tag(torso('Scout textile collar',[(z-.083,.01,.095,.091),(z-.030,.01,.086,.084),(z+.015,.014,.073,.075)],M[0]),'Chest')
def scout_shape():
    # Narrow fitted armor relative to actual bone axes, while retaining a continuous base mesh.
    # This avoids moving plates away from the torso or introducing artificial ball joints.
    armor=bpy.data.objects['Fitted ballistic armor'];body=bpy.data.objects['Body • continuous deforming uniform'];headobj=bpy.data.objects['Face and hair']
    # Remove the heavy red scarf and the outer bulky cargo panels. Preserve all remaining plate topology.
    oldmat=list(armor.data.materials)
    cut_faces(armor,lambda f:oldmat[f.material_index].get('atlas_index')==14 or (f.calc_center_median().z>.73 and f.calc_center_median().z<.99 and abs(f.calc_center_median().y)>.29))
    # Hair is replaced only beyond the crown by a sculpted sweeping ponytail, keeping the face.
    hm=list(headobj.data.materials)
    cut_faces(headobj,lambda f:hm[f.material_index].get('atlas_index')==13 and f.calc_center_median().x>.125 and f.calc_center_median().z<1.90)
    for p in body.data.polygons:
        if body.data.materials[p.material_index].get('atlas_index')==12:recolor_face(body,p,0)
    for p in armor.data.polygons:
        idx=armor.data.materials[p.material_index].get('atlas_index');bn=bone_for(armor,p);c=p.center
        if idx==1 and (bn.startswith(('UpperArm','Shin','Forearm')) or bn=='Chest' and c.x<-.105):recolor_face(armor,p,14)
    # Amber eyes on dark skin; the old dark iris material is preserved in sockets, only forward eye highlights change.
    for p in headobj.data.polygons:
        if headobj.data.materials[p.material_index].get('atlas_index')==2 and p.center.x<-.07:recolor_face(headobj,p,10)
    # Add a new fitted collar and swept ponytail. Curved tapered sections, original character retains her face.
    groups.clear();add_collar()
    z=segments['Head'][0].z
    def strand(name,pts,radii,idx):
        verts=[];sides=9
        for j,(pt,r) in enumerate(zip(pts,radii)):
            p=V(pt);d=(V(pts[min(j+1,len(pts)-1)])-V(pts[max(0,j-1)])).normalized()
            u=V((0,1,0));u=(u-d*u.dot(d)).normalized();v=d.cross(u)
            for k in range(sides):
                a=k*2*pi/sides;verts.append(p+(u*cos(a)+v*sin(a))*r)
        faces=[tuple(range(sides-1,-1,-1))]
        for j in range(len(pts)-1):
            for k in range(sides):faces.append((j*sides+k,j*sides+(k+1)%sides,(j+1)*sides+(k+1)%sides,(j+1)*sides+k))
        faces.append(tuple(range((len(pts)-1)*sides,len(pts)*sides)))
        o=tag(mesh(name,verts,faces,M[idx],0),'Head')
        for p in o.data.polygons:p.use_smooth=True
    for i in range(7):
        y=(i-3)*.016
        strand('Swept ponytail strand '+str(i),[(.10,y*.42,z+.25),(.17,y*.88,z+.23),(.22,y,z+.155),(.245,y*1.1,z+.065),(.225,y*.85,z-.035),(.26,y*.48,z-.095)], [.019,.027,.029,.026,.018,.004],13)
    add_rigged(list(groups),'Scout collar and swept hair',rig)
    # Anatomically fitted radial scale along the bones: lighter shoulders, arms and boots.
    def deform(v,weights,typ):
        p=v.copy()
        delta=V((0,0,0));total=0
        for bn,w in weights:
            if bn not in segments or not bn.startswith(('UpperArm','Forearm','Thigh','Shin','Foot')):continue
            a,b,_=segments[bn];d=b-a;t=(p-a).dot(d)/d.length_squared;axis=a+d*t
            f=.84 if typ=='body' else .75 if bn.startswith(('UpperArm','Forearm','Shin','Thigh')) else .82
            delta+=(axis+(p-axis)*f-p)*w;total+=w
        p+=delta
        # Slim athletic female form; keep hips and rounded head recognizable.
        h=p.z;waist=math.exp(-((h-1.20)/.20)**2);shoulder=math.exp(-((h-1.56)/.20)**2)
        p.y*=1-.09*waist-.06*shoulder
        if h<1.66 and abs(p.y)<.26:p.x*=.88
        return p*.94
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        typ='body' if o==body else 'armor'
        for v in o.data.vertices:
            w=[(o.vertex_groups[g.group].name,g.weight) for g in v.groups]
            v.co=deform(v.co,w,typ)
        o.data.update()
    active(rig);bpy.ops.object.mode_set(mode='EDIT')
    for b in rig.data.edit_bones:
        b.head=deform(b.head,[], 'body');b.tail=deform(b.tail,[],'body')
    bpy.ops.object.mode_set(mode='OBJECT');rig_setup()
    # Reduce high-density facial union without sacrificing the rest of the rig.
    active(headobj);dec=headobj.modifiers.new('Efficient scout facial surface','DECIMATE');dec.ratio=.52
    # apply before armature using modifier order
    bpy.ops.object.modifier_move_up(modifier=dec.name);apply(headobj,dec)
def scout_light_pass():
    armor=bpy.data.objects['Fitted ballistic armor'];old=list(armor.data.materials)
    # Omit the thick heavy-infantry thigh shells and cargo blocks; exposed textile and fitted light plates.
    cut_faces(armor,lambda f:.64<f.calc_center_median().z<.93 and abs(f.calc_center_median().y)>.045 and old[f.material_index].get('atlas_index') in (1,2,7))
    groups.clear()
    for side in ('L','R'):
        A='Thigh.'+side;a,b,_=segments[A];d=(b-a).normalized()
        u=V((-.38,-1 if side=='L' else 1,0));u=(u-d*u.dot(d)).normalized();v=d.cross(u)
        verts=[];angles=np.linspace(-.75,.75,7)
        for t,r in ((.15,.095),(.21,.105),(.50,.084),(.70,.068)):
            for ang in angles:verts.append(a.lerp(b,t)+r*(u*cos(ang)+v*sin(ang)))
        faces=[(j*7+i,j*7+i+1,(j+1)*7+i+1,(j+1)*7+i) for j in range(3) for i in range(6)]
        o=tag(mesh('Light scout thigh plate '+side,verts,faces,M[14],0),A)
        so=o.modifiers.new('Thin field ceramic','SOLIDIFY');so.thickness=.008;so.offset=0
        be=o.modifiers.new('Chamfered edge','BEVEL');be.width=.002;be.segments=1
    add_rigged(list(groups),'Light scout lateral thigh plates',rig)
    # Reduce upper shoulder mass around the true upper-arm centerline.
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        for v in o.data.vertices:
            if o==armor:
                for g in v.groups:
                    bn=o.vertex_groups[g.group].name
                    if bn.startswith('UpperArm') and g.weight>.5:
                        a,b,_=segments[bn];d=b-a;t=(v.co-a).dot(d)/d.length_squared;axis=a+d*t
                        v.co=axis+(v.co-axis)*.88
            z=v.co.z;q=max(0,min(1,(z-1.47)/.16));v.co.z-=.058*q*q*(3-2*q)
        o.data.update()
    active(rig);bpy.ops.object.mode_set(mode='EDIT')
    for b in rig.data.edit_bones:
        for key in ('head','tail'):
            v=getattr(b,key).copy();q=max(0,min(1,(v.z-1.47)/.16));v.z-=.058*q*q*(3-2*q);setattr(b,key,v)
    bpy.ops.object.mode_set(mode='OBJECT');rig_setup()
def surface_cross(obj,c,axis,direction,bone,idx,span=.038,width=.014):
    # Project a shallow painted marking onto the curved armor surface, not a floating block.
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
    axes=[i for i in range(3) if i!=axis]
    for w,h in ((span,width),(width,span)):
        verts=[];faces=[]
        for i in range(5):
            for j in range(5):
                p=V(c);p[axis]=direction*2
                p[axes[0]]+=w*(i/4-.5);p[axes[1]]+=h*(j/4-.5)
                ray=V((0,0,0));ray[axis]=-direction
                hit,n,face,dist=tree.ray_cast(p,ray)
                if hit is None:return
                verts.append(hit+n*.0018)
        for i in range(4):
            for j in range(4):
                k=i*5+j;faces.append((k,k+5,k+6,k+1))
        tag(mesh('Conformed medical recognition cross',verts,faces,M[idx],0),bone)
def medic_design():
    helmet=bpy.data.objects['Helmet and respirator'];armor=bpy.data.objects['Fitted ballistic armor']
    # Warm off-white head and shoulder plates; preserve dark joints and cyan visor.
    for p in helmet.data.polygons:
        idx=helmet.data.materials[p.material_index].get('atlas_index')
        if idx in (1,2) and p.center.z>1.79:recolor_face(helmet,p,14)
    for p in armor.data.polygons:
        idx=armor.data.materials[p.material_index].get('atlas_index');bn=bone_for(armor,p)
        if idx in (1,2,12) and bn.startswith('UpperArm') and p.center.z>1.43:recolor_face(armor,p,14)
    groups.clear()
    # Rear treatment pack follows chest, with separate storage and recognizable medical plus.
    solid('Medical pack padded harness',(.188,0,1.385),(.115,.36,.49),7,'Chest',.035)
    solid('Molded medical pack',(.269,0,1.37),(.19,.35,.45),5,'Chest',.045)
    solid('Burnt orange front compartment',(.373,0,1.39),(.065,.25,.29),4,'Chest',.023)
    solid('Treatment pack ivory marking horizontal',(.412,0,1.39),(.008,.142,.041),14,'Chest',.004)
    solid('Treatment pack ivory marking vertical',(.412,0,1.39),(.008,.041,.142),14,'Chest',.004)
    solid('Storage compartment below',(.354,0,1.185),(.09,.27,.11),8,'Chest',.015)
    for s in (-1,1):
        solid('Rear utility cartridge',(.275,s*.191,1.35),(.11,.075,.29),7,'Chest',.015)
        solid('Medical case latch',(.406,s*.082,1.22),(.023,.037,.03),2,'Chest',.004)
        solid('Vanguard medical hip pouch',(-.045,s*.201,1.016),(.14,.08,.137),4,'Pelvis',.017)
        solid('Hip pouch ivory marking',(-.117,s*.222,1.03),(.009,.051,.016),14,'Pelvis',.002)
        solid('Hip pouch ivory marking',(-.117,s*.222,1.03),(.009,.017,.051),14,'Pelvis',.002)
        # Medical markings adhere to outer shoulder protection rather than hovering.
        b='UpperArm.L' if s<0 else 'UpperArm.R'
        a,c,_=segments[b];p=a.lerp(c,.13);y=s*(abs(p.y)+.112)
        surface_cross(armor,(0,s*.269,1.51),0,-1,b,13,.065,.022)
        surface_cross(armor,(.0,0,1.51),1,s,b,13,.065,.022)
    # Helmet role mark on both sides, inside existing curved crown silhouette.
    for s in (-1,1):
        surface_cross(helmet,(.012,0,1.854),1,s,'Head',13,.047,.015)
    solid('Compact field instrumentation',(-.183,.095,1.425),(.04,.085,.075),5,'Chest',.008)
    solid('Monitor cyan indicator',(-.208,.095,1.44),(.006,.057,.020),6,'Chest',.002)
    add_rigged(list(groups),'Medical treatment pack and markings',rig)
def shock_palette():
    # Keep approved geometry exactly; select copper-oxide shoulder and breast accents to echo the scout.
    o=bpy.data.objects['Fitted ballistic armor']
    for p in o.data.polygons:
        idx=o.data.materials[p.material_index].get('atlas_index');bn=bone_for(o,p)
        if idx==1 and (bn.startswith('UpperArm') and p.center.z>1.48 or bn=='Chest' and p.center.x<-.158):recolor_face(o,p,12)
def build_prop(kind):
    # Fictional exterior-only game props, nonfunctional geometry.
    old=set(bpy.data.objects)
    if kind=='scout':
        prop_shell('Compact angular shell',[(-.17,.029,.034,0),(-.145,.037,.041,0),(.025,.037,.043,0),(.065,.032,.035,0)],M[7])
        prop_shell('Burnt orange upper cover',[(-.10,.036,.018,.031),(-.07,.040,.026,.031),(.047,.036,.024,.031),(.065,.028,.018,.031)],M[14])
        prop_shell('Tapered lower grip',[(-.008,.026,.026,-.036),(.038,.024,.028,-.057),(.06,.024,.049,-.088)],M[3])
        box('Grip base',(.044,0,-.139),(.055,.058,.018),M[5],.005,(0,-.15,0))
        box('Recessed amber energy surface',(-.174,0,0),(.007,.036,.042),M[6],.003)
        for s in (-1,1):
            box('Amber status line',(-.073,s*.037,-.012),(.073,.004,.008),M[6],.002)
            for i in range(3):box('Decorative housing seams',(-.024+i*.018,s*.040,.034),(.007,.004,.018),M[7],.002,(0,-.25,0))
        box('Upper silhouette accent',(-.12,0,.048),(.038,.026,.01),M[2],.003)
        box('Rear silhouette accent',(.040,0,.054),(.028,.028,.008),M[7],.002)
        # Compact grip, deliberately no functional internals.
        box('Protective lower frame',(-.024,0,-.058),(.072,.025,.052),M[7],.007)
    else:
        prop_shell('Rounded field scanner housing',[(-.095,.043,.039,0),(-.07,.048,.045,0),(.055,.044,.042,0),(.081,.027,.032,0)],M[4])
        cyl('Blunt treatment head',(-.11,0,0),.052,.035,M[14],'X',24,.008)
        cyl('Soft cyan visual ring',(-.129,0,0),.044,.006,M[6],'X',24,.003)
        cyl('Rounded contact face',(-.135,0,0),.039,.012,M[7],'X',24,.005)
        box('Ergonomic medical grip',(.042,0,-.065),(.058,.052,.125),M[3],.012,(0,-.28,0))
        box('Grip lower shell',(.07,0,-.122),(.047,.056,.021),M[14],.006,(0,-.28,0))
        box('Recessed diagnostic display',(.01,0,.045),(.10,.066,.014),M[7],.006)
        box('Cyan display glass',(.01,0,.053),(.084,.05,.005),M[6],.004)
        box('Display medical icon horizontal',(-.005,0,.057),(.032,.009,.002),M[10],.001)
        box('Display medical icon vertical',(-.005,0,.057),(.009,.032,.002),M[10],.001)
        for s in (-1,1):box('Ivory medical flank',(.035,s*.045,.003),(.06,.006,.034),M[14],.006)
    bpy.context.view_layer.update()
    return sorted(set(bpy.data.objects)-old,key=lambda o:o.name)
def attach_prop(kind):
    global groups
    groups={}
    parts=build_prop(kind)
    # Position the grip in the right palm, aligned with the actual anatomical hand axis.
    a,b,_=segments['Hand.R'];p=a.lerp(b,.55);direction=(b-a).normalized()
    orient=V((0,0,-1)).rotation_difference(direction).to_matrix().to_4x4()
    grip=V((.042,0,-.085) if kind=='scout' else (.04,0,-.075))
    xf=Matrix.Translation(p)@orient@Matrix.Translation(-grip)
    for o in parts:o.matrix_world=xf@o.matrix_world;tag(o,'Hand.R')
    return add_rigged(parts,'Equipment — removable '+('scout sidearm' if kind=='scout' else 'medical scanner'),rig)
def equip_pose():
    pose_reset(rig)
    setrot(rig.pose.bones['UpperArm.R'],(0,1,0),12)
    setrot(rig.pose.bones['Forearm.R'],(0,1,0),57 if role=='scout' else 48)
    setrot(rig.pose.bones['Hand.R'],(0,1,0),-12)
    if role=='medic':
        setrot(rig.pose.bones['UpperArm.L'],(0,1,0),12)
        setrot(rig.pose.bones['Forearm.L'],(0,1,0),20)
    bpy.context.view_layer.update()
def add_equipment_action():
    n='Ready' if role=='scout' else 'Treat'
    rig.animation_data_create();a=bpy.data.actions.new(n);rig.animation_data.action=a
    for f in (0,12,24):
        equip_pose()
        if role=='medic':setrot(rig.pose.bones['Hand.R'],(0,1,0),-12+8*sin(pi*f/24))
        for b in rig.pose.bones:b.keyframe_insert('rotation_quaternion',frame=f,group=b.name);b.keyframe_insert('location',frame=f,group=b.name)
    rig.animation_data.action=None
    t=rig.animation_data.nla_tracks.new();t.name=n;t.strips.new(n,0,a);t.mute=True
    pose_reset(rig);bpy.context.view_layer.update()
def render_review(name,armed=False,prop=False):
    if prop:
        camera_render(name+'-preview',(-.65,-.95,.36),.44,target=(-.02,0,-.035),res=520);return
    for v,ang in [('preview',(-3,-4,1.3)),('front',(-5,0,.2)),('rear',(5,0,.2)),('side',(0,-5,.2)),('rts',(-.8,0,.9))]:
        camera_render(name+'-'+v,ang,44/.87 if v=='rts' else 2.23,res=480)
    if not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();camera_render(name+'-bend',(-3,4,1.5),2.3,res=480);pose_reset(rig);bpy.context.view_layer.update()
def save_export(name,armed=False,prop=False):
    bpy.context.view_layer.update()
    if armed and role in ('scout','medic'):equip_pose()
    write_mesh(name)
    if armed and role in ('scout','medic'):pose_reset(rig);bpy.context.view_layer.update()
    if not prop and not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();write_mesh(name+'-bend');pose_reset(rig);bpy.context.view_layer.update()
    # Editable scene uses the same axis conventions as previous viewer model.
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
    if not prop:
        rig.rotation_euler.z=pi/2
        for t in rig.animation_data.nla_tracks:t.mute=False
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_animations=not prop,export_animation_mode='NLA_TRACKS',export_apply=False,export_skins=not prop)
    if not prop:
        rig.rotation_euler.z=0
        for t in rig.animation_data.nla_tracks:t.mute=True
        pose_reset(rig);bpy.context.view_layer.update()
    print('EXPORTED',name,flush=True)
def main():
    if role.endswith('-prop'):
        bpy.ops.wm.read_factory_settings(use_empty=True);reset();atlas_repack()
        parts=build_prop(role.split('-')[0]);groups.clear()
        for o in parts:uv_and_apply(o)
        join_objects(parts,'Medical field scanner' if role.startswith('medic') else 'Scout compact sidearm')
        name='vanguard-medical-tool' if role.startswith('medic') else 'vanguard-scout-sidearm'
        save_export(name,prop=True);render_review(name,prop=True)
        return
    if role=='shock':
        armed='--armed' in sys.argv
        name='vanguard-shock-trooper-refined'+('-armed' if armed else '')
        bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'));rig_setup();atlas_repack();shock_palette()
        save_export(name,armed);render_review(name,armed);return
    base='vanguard-enforcer-female-refined' if role=='scout' else 'vanguard-shock-trooper-refined'
    name='vanguard-velocity-scout' if role=='scout' else 'vanguard-field-medic'
    # Medic uses pre-palette geometry archived by the launcher.
    path=os.path.join(ROOT,'models',base+'.blend') if role=='scout' else os.path.join(ROOT,'models','vanguard-shock-trooper-refined.blend')
    bpy.ops.wm.open_mainfile(filepath=path);rig_setup();atlas_repack()
    if role=='scout':scout_shape();scout_light_pass()
    else:medic_design()
    save_export(name)
    # Preserve unarmed preview and equipped version, then render both.
    render_review(name)
    equip=attach_prop(role);add_equipment_action()
    save_export(name+'-armed',True);equip_pose();render_review(name+'-armed',True);pose_reset(rig)
    print('FINISHED',name,flush=True)
main()
