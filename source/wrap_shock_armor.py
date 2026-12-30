"""Fit curved rear protection to the existing rounded-helmet pilot without changing its rig."""
import os,bpy,numpy as np
source=os.path.join(os.path.dirname(__file__),'build_shock_refined.py')
exec(open(source).read().rsplit('for armed in ([True]',1)[0])
def rear_shell(name,bone,t0,t1,rx,ry,half,kind=1):
    a,b=map(V,segments[bone][:2]);d=(b-a).normalized()
    u=V((1,0,0));u=(u-d*u.dot(d)).normalized();v=d.cross(u)
    angles=np.linspace(-half,half,11);ts=[t0,t0+.035,t1-.035,t1];verts=[]
    for t,mul in zip(ts,[.88,1,1,.85]):
        for ang in angles:verts.append(a.lerp(b,t)+u*(rx*mul*cos(ang))+v*(ry*mul*sin(ang)))
    faces=[(j*11+i,j*11+i+1,(j+1)*11+i+1,(j+1)*11+i) for j in range(3) for i in range(10)]
    o=tag(mesh(name,verts,faces,M[kind],0),bone)
    # Back shell follows the same joint as its forward counterpart, with mobility gaps.
    so=o.modifiers.new('Ceramic thickness','SOLIDIFY');so.thickness=.010;so.offset=0
    be=o.modifiers.new('Chamfered rear edge','BEVEL');be.width=.003;be.segments=1
    o.data.materials.append(M[2]);so.material_offset_rim=1
    return o
def fit(rig):
    global groups,segments,M
    groups={};segments={b.name:(b.head_local.copy(),b.tail_local.copy(),b.parent.name if b.parent else None) for b in rig.data.bones}
    M=[next(m for m in bpy.data.materials if m.get('atlas_index',-1)==i) for i in range(12)]
    f=(segments['Chest'][0].z-segments['Spine'][0].z)/.25;dz=segments['Chest'][0].z-1.40*f
    def p(x,y,z):return (x*f,y*f,z*f+dz)
    def plate(name,pts,normal,depth,bone,kind=1):
        return contour(name,[p(*pt) for pt in pts],normal,depth*f,kind,bone,.003)
    # Broad shoulder blade protection connected to the existing middle rear plate.
    for s in (-1,1):
        plate('Rear shoulder blade wing',[(.104,s*.052,1.485),(.093,s*.135,1.515),(.067,s*.204,1.475),(.104,s*.207,1.388),(.155,s*.153,1.335),(.166,s*.076,1.365)],(.88,s*.43,.08),.019,'Chest')
        plate('Wrapped rib and flank armor',[(.150,s*.103,1.366),(.107,s*.196,1.405),(.018,s*.222,1.37),(-.052,s*.198,1.29),(.076,s*.175,1.244),(.133,s*.125,1.25)],(.55,s*.83,0),.017,'Spine')
        plate('Lower kidney plate',[(.125,s*.059,1.265),(.111,s*.139,1.278),(.075,s*.160,1.23),(.085,s*.131,1.156),(.125,s*.048,1.166)],(.85,s*.50,0),.016,'Spine',1)
        pipe('Rear amber flank ID',p(.15,s*.145,1.35),p(.142,s*.137,1.30),.0045,4,'Spine')
    for z,w,x,b in [(1.224,.117,.141,'Spine'),(1.165,.108,.13,'Spine'),(1.105,.105,.135,'Pelvis')]:
        plate('Overlapping lumbar armor',[(x,-w,z+.028),(x,w,z+.028),(x,w*.84,z-.026),(x,-w*.84,z-.026)],(1,0,0),.016,b)
    # Add fitted posterior shells to form a full armor silhouette without locking the joints.
    for suffix in ('L','R'):
        A,B,C='Thigh.'+suffix,'Shin.'+suffix,'Foot.'+suffix
        rear_shell('Posterior thigh ballistic shell',A,.16,.73,.108*f,.103*f,1.90)
        rear_shell('Calf wrap armor',B,.14,.87,.088*f,.081*f,1.90)
        rear_shell('Heel and ankle armor',C,.03,.64,.071*f,.066*f,1.75,7)
        A,B='UpperArm.'+suffix,'Forearm.'+suffix
        rear_shell('Rear pauldron crown',A,-.13,.37,.117*f,.111*f,1.53)
        rear_shell('Rear overlapping shoulder lame',A,.21,.53,.106*f,.101*f,1.68)
        rear_shell('Rear upper arm splint',A,.47,.77,.073*f,.072*f,1.46,7)
        rear_shell('Forearm wraparound shell',B,.14,.90,.075*f,.066*f,1.77)
    new=list(groups)
    for o in new:
        uv_and_apply(o);set_geo_weights(o)
    # Consolidate rear plates into current armor mesh; retain existing material and bone groups.
    armor=bpy.data.objects['Fitted ballistic armor'];active(armor)
    for o in new:o.select_set(True)
    bpy.ops.object.join();armor.name='Fitted ballistic armor'
    return len(new)

for armed in (False,True):
    name='vanguard-shock-trooper-refined'+('-armed' if armed else '')
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
    atlas=bpy.data.images['Vanguard surface atlas • 1024'];colors=np.empty(N*N*4,dtype=np.float32);atlas.pixels.foreach_get(colors);colors=colors.reshape((N,N,4))
    rig=bpy.data.objects['Vanguard Rig'];pose_reset(rig)
    for track in rig.animation_data.nla_tracks:track.mute=True
    bpy.context.view_layer.update()
    print('ADDED',name,fit(rig),'rear elements',flush=True)
    bpy.context.view_layer.update();write_mesh(name)
    if not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();write_mesh(name+'-bend');pose_reset(rig);bpy.context.view_layer.update()
    active(rig);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
    rig.rotation_euler.z=pi/2
    for track in rig.animation_data.nla_tracks:track.mute=False
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_nla_strips=True,export_apply=False,export_skins=True)
    rig.rotation_euler.z=0
    for track in rig.animation_data.nla_tracks:track.mute=True
    pose_reset(rig);bpy.context.view_layer.update()
    for v,ang in [('rear',(5,0,.2)),('side',(0,-5,.2)),('preview',(-3,-4,1.3)),('front',(-5,0,.2)),('rts',(-.8,0,.9))]:
        camera_render(name+'-'+v,ang,44/.87 if v=='rts' else 2.23,res=640 if v in ['preview','rts'] else 560)
    if not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();camera_render(name+'-bend',(-3,4,1.5),2.3,res=560)
