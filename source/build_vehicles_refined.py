"""Refined fictional Vanguard vehicles. Separate hull, turret, and cinematic turntable.
The turret's origin is its yaw pivot, with a named rotation animation for Godot.
"""
import os,sys,math,bpy,numpy as np,struct,base64,json
from mathutils import Vector,Matrix
from math import sin,cos,pi
src=open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0]
exec(src)
# Original vehicle silhouettes; use same semi-realistic palette as infantry.
swatches[1]=('Earth brown armored ceramic',(.40,.333,.26),.45,.64)
swatches[5]=('Warm brown steel',(.30,.24,.18),.52,.62)
swatches += [('Armored bluegrey glass',(.12,.19,.205),.45,.34),('Oxide red lens',(.62,.10,.045),.1,.45),('Insignia and lamp',(.76,.71,.58),.12,.58)]
# Separate original movable assemblies at scene creation.
vehicle_src=open(os.path.join(os.path.dirname(__file__),'build_models.py')).read()
a=vehicle_src.index('def tank():');b=vehicle_src.index('def export(name):',a)
tank_src=vehicle_src[a:b].replace("    hull('Angular turret'","    mark_start()\n    hull('Angular turret'")
exec(tank_src)
turn_objects=set();station_orig=station
def mark_start():
    global baseline
    baseline=set(bpy.data.objects)
def station(x,y,z):
    global turn_objects
    old=set(bpy.data.objects);station_orig(x,y,z)
    if kind=='apc':
        turn_objects |= set(bpy.data.objects)-old
        # The bearing is part of the hull.
        turn_objects={o for o in turn_objects if not o.name.startswith('Remote station ring')}
def surface(o):
    n=o.data.materials[0].name.lower()
    i=1 if 'earth brown' in n else 5 if 'secondary armor' in n else 7 if 'graphite' in n else 3 if 'rubber' in n else 4 if 'burnt orange' in n else 12 if 'glazing' in n else 2 if 'gunmetal' in n else 8 if 'canvas' in n else 14 if 'insignia' in n or 'white lamps' in n else 13 if 'red lamps' in n else 1
    o.data.materials.clear();o.data.materials.append(M[i])
def merge(objects,name,pivot=(0,0,0)):
    # Bake bevels to a single efficient mesh while preserving separate turret articulation.
    for o in objects:
        for mod in o.modifiers:
            if mod.type=='BEVEL':mod.segments=1
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get();verts=[];faces=[];matids=[];smooth=[]
    for o in objects:
        ev=o.evaluated_get(deps);me=ev.to_mesh();base=len(verts);tr=o.matrix_world
        verts.extend(tuple(tr@v.co-Vector(pivot)) for v in me.vertices)
        for p in me.polygons:
            faces.append(tuple(base+j for j in p.vertices));matids.append(o.data.materials[p.material_index].get('atlas_index',1));smooth.append(p.use_smooth)
        ev.to_mesh_clear()
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
    for m in M:me.materials.append(m)
    uv=me.uv_layers.new(name='SurfaceAtlas');uv.active_render=True
    for p,i,sm in zip(me.polygons,matids,smooth):
        p.material_index=i;p.use_smooth=sm
        axis=max(range(3),key=lambda j:abs(p.normal[j]));a,b=[j for j in range(3) if j!=axis]
        offset=.50+.12*sin(p.center.z*9+p.center.y*5+p.center.x*4)
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co
            u=max(.04,min(.96,offset+(v[a]-p.center[a])*.32))
            w=max(.04,min(.96,.50+(v[b]-p.center[b])*.32))
            uv.data[li].uv=((i%4+u)/4,(i//4+w)/4)
    for o in objects:bpy.data.objects.remove(o,do_unlink=True)
    obj.location=pivot
    return obj
def details():
    # More substantial armor plates, layered edge treatment, visible fasteners, rear detail.
    for s in (-1,1):
        if kind=='apc':
            for x in (-2.85,-1.85,-.85,.15,1.15,2.15,3.0):
                box('Overlapping raised side armor',(x,s*1.465,1.69),(.78,.13,.24),edge,.035)
                box('Burnished edge line',(x,s*1.535,1.77),(.60,.016,.027),steel,.006)
            for x in (-1.1,.1,1.22):
                box('Lower roof-side armor',(x,s*1.26,2.44),(.94,.115,.22),armor,.035,(s*.25,0,0))
            box('Rear armored pillar',(3.60,s*1.13,2.03),(.20,.29,1.01),edge,.05)
            box('Ramp amber marker',(3.72,s*.70,2.24),(.023,.055,.23),orange,.008)
        else:
            for x in (-2.66,-1.75,-.85,.05,.95,1.85,2.72):
                box('Overlapping skirt reinforcement',(x,s*1.825,1.54),(.83,.095,.30),edge,.031)
                box('Exposed panel bevel',(x,s*1.884,1.65),(.67,.022,.035),steel,.005)
            box('Rear protective corner',(3.38,s*1.42,1.60),(.22,.38,.48),edge,.045)
            box('Rear amber marking',(3.50,s*1.42,1.6),(.025,.20,.075),orange,.005)
    # separately moving applique plates
    old=set(bpy.data.objects)
    if kind=='apc':
        for s in (-1,1):
            box('Station armor side shroud',(-.46,s*.25,3.01),(.65,.075,.28),armor,.035)
            box('Station edge cap',(-.46,s*.285,3.12),(.53,.025,.04),steel,.006)
    else:
        for s in (-1,1):
            for x in (-.96,.00,.96):
                box('Turret layered flank armor',(x,s*1.42,2.59),(.83,.14,.30),edge,.035,(s*-.18,0,0))
                box('Turret upper facet',(x,s*1.26,2.93),(.84,.09,.13),armor,.027,(s*.22,0,0))
    turn_objects.update(set(bpy.data.objects)-old)
def viewer_export(name,hull_obj,turret_obj):
    bpy.context.view_layer.update();buf=bytearray();counts=[]
    for obj in (hull_obj,turret_obj):
        me=obj.data;me.calc_loop_triangles();uv=me.uv_layers.active.data;tr=obj.matrix_world
        for t in me.loop_triangles:
            for li in t.loops:
                p=tr@me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;u,w=uv[li].uv
                col=colors[min(N-1,int(w*N)),min(N-1,int(u*N)),:3];col=np.clip(col,0,1)
                buf+=struct.pack('<hhhbbbBBBHH',*(round(x*1000) for x in p),*(round(x*127) for x in n),*(round(float(x)*255) for x in col),round(u*65535),round(w*65535))
        counts.append(len(me.loop_triangles)*3)
    with open(os.path.join(ROOT,'models',name+'.js'),'w') as f:f.write('window.VV_MESHES=window.VV_MESHES||{};window.VV_MESHES['+json.dumps(name)+']='+json.dumps(base64.b64encode(buf).decode())+';window.VV_TURRETS=window.VV_TURRETS||{};window.VV_TURRETS['+json.dumps(name)+']='+json.dumps({'start':counts[0],'pivot':list(turret_obj.location)})+';')
    print('VEHICLE',name,counts,'pivot',tuple(turret_obj.location),flush=True)
    with open(os.path.join(ROOT,'models',name+'-atlas.png'),'wb') as f:f.write(bytes(atlas.packed_file.data))
def shot(name,yaw=0,view='preview'):
    scene=bpy.context.scene
    target=Vector((-.20,0,1.65));angle={'preview':(-9,-12,6),'front':(-12,0,.4),'rear':(12,0,.4),'side':(0,-12,.4),'rts':(-.8,0,.9)}[view]
    bpy.ops.object.camera_add(location=target+Vector(angle));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=44/(1.18 if kind=='tank' else 1) if view=='rts' else (11.4 if kind=='tank' else 8.6);scene.camera=cam
    scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.use_denoising=False
    scene.render.resolution_x=640;scene.render.resolution_y=480;scene.render.resolution_percentage=100
    if scene.world is None:scene.world=bpy.data.worlds.new('Neutral studio')
    scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.105,.105,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
    lights=[]
    for loc,power,size in [((-9,-12,15),3870,12),((3,9,9),2610,9),((6,-9,12),2070,9)]:
        bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler();lights.append(l)
    scene.view_settings.view_transform='AgX';scene.render.filepath=os.path.join(ROOT,'previews',name+'.png');bpy.ops.render.render(write_still=True)
    for o in lights+[cam]:bpy.data.objects.remove(o,do_unlink=True)
kind='tank' if '--tank' in sys.argv else 'apc'
name='vanguard-'+kind+'-refined'
if '--render-only' in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
    turret_obj=bpy.data.objects['TurretYaw']
    turret_obj.rotation_euler.z=0;bpy.context.view_layer.update()
    for view in ('preview','front','rear','side','rts'):shot(name+'-'+view,view=view)
    turret_obj.rotation_euler.z=pi/2;bpy.context.view_layer.update();shot(name+'-turret',view='preview')
    sys.exit(0)
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models','vanguard-'+kind+'.blend'))
# Original material globals are selected from the existing Blender file.
armor=bpy.data.materials['Vanguard earth brown'];edge=bpy.data.materials['Secondary armor'];dark=bpy.data.materials['Graphite'];rubber=bpy.data.materials['Rubber'];orange=bpy.data.materials['Burnt orange'];steel=bpy.data.materials['Gunmetal'];glass=bpy.data.materials['Armored glazing'];cloth=bpy.data.materials['Canvas']
mats();turn_objects=set()
if kind=='apc':
    pivot=(-.46,0,2.77)
    turn_objects={o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('Remote station body','Remote gun','Orange ID plate','Optics'))}
else:
    pivot=(.25,0,2.09)
    prefixes=('Angular turret','Gun mantlet','Main cannon section','Muzzle shadow','Turret rear stowage','Turret orange ID panel','Vanguard emblem','Panoramic sensor','Sensor lens','Antenna base','Radio antenna','Hatch frame','Armored hatch','Hatch handle','Remote station ring','Remote station body','Remote gun','Orange ID plate','Optics')
    turn_objects={o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(prefixes)}
assert len(turn_objects)>2,turn_objects
print('MOVABLE',kind,len(turn_objects),flush=True)
details()
all_objs=[o for o in bpy.data.objects if o.type=='MESH']
for o in all_objs:surface(o)
hull_obj=merge([o for o in all_objs if o not in turn_objects],'Hull • fixed')
turret_obj=merge(list(turn_objects),'TurretYaw',pivot)
viewer_export(name,hull_obj,turret_obj)
# Blender/Godot yaw pivot: move the entire turret mesh around its actual base.
turret_obj.rotation_mode='XYZ'
for frame,angle in [(0,0),(24,pi/2),(48,pi),(72,3*pi/2),(96,2*pi)]:
    turret_obj.rotation_euler.z=angle;turret_obj.keyframe_insert('rotation_euler',frame=frame,group='TurretYaw')
act=turret_obj.animation_data.action;act.name='TurretTurn';turret_obj.animation_data.action=None
track=turret_obj.animation_data.nla_tracks.new();track.name='TurretTurn';track.strips.new('TurretTurn',0,act);track.mute=True
turret_obj.rotation_euler.z=0;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=96;bpy.context.scene.render.fps=24
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
track.mute=False;bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_apply=False)
track.mute=True;turret_obj.rotation_euler.z=0;bpy.context.view_layer.update()
for view in ('preview','front','rear','side','rts'):shot(name+'-'+view,view=view)
turret_obj.rotation_euler.z=pi/2;bpy.context.view_layer.update();shot(name+'-turret',view='preview')
print('FINISHED',name,flush=True)
