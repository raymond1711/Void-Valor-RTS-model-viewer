"""Small crown-only silhouette revision. Re-export existing rig without rebuilding other geometry."""
import os,bpy,numpy as np
source=os.path.join(os.path.dirname(__file__),'build_shock_refined.py')
exec(open(source).read().rsplit('for armed in ([True]',1)[0])
for armed in (False,True):
    name='vanguard-shock-trooper-refined'+('-armed' if armed else '')
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
    helmet=bpy.data.objects['Helmet and respirator']
    top=max(v.co.z for v in helmet.data.vertices)
    start=top-.145
    n=0
    for v in helmet.data.vertices:
        x,y,z=v.co
        if z<=start:continue
        t=max(0,min(1,(z-start)/.145))
        w=t*t*(3-2*t)
        # Keep the brow and visor fixed. Make the upper dome fuller with a lower, broader crown.
        v.co.x=.018+(x-.018)*(1+.22*w)-.012*w
        v.co.y=y*(1+.25*w)
        v.co.z=z-.021*w
        n+=1
    helmet.data.update()
    print('HELMET',name,'vertices adjusted',n,'top',top,'->',max(v.co.z for v in helmet.data.vertices),flush=True)
    atlas=bpy.data.images['Vanguard surface atlas • 1024'];colors=np.empty(N*N*4,dtype=np.float32);atlas.pixels.foreach_get(colors);colors=colors.reshape((N,N,4))
    rig=bpy.data.objects['Vanguard Rig'];pose_reset(rig)
    for track in rig.animation_data.nla_tracks:track.mute=True
    bpy.context.view_layer.update()
    write_mesh(name)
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
    for v,ang in [('preview',(-3,-4,1.3)),('front',(-5,0,.2)),('rear',(5,0,.2)),('side',(0,-5,.2)),('rts',(-.8,0,.9))]:
        camera_render(name+'-'+v,ang,44/.87 if v=='rts' else 2.23,res=640 if v in ['preview','rts'] else 560)
    if not armed:
        pose(rig,'Bend',12,False);bpy.context.view_layer.update();camera_render(name+'-bend',(-3,4,1.5),2.3,res=560)
