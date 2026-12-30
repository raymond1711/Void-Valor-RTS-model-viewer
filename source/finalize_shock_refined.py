"""Repack the corrected sRGB atlas and re-export the reviewed scene, without changing its rig."""
import os,bpy,numpy as np
source=os.path.join(os.path.dirname(__file__),'build_shock_refined.py')
exec(open(source).read().rsplit('for armed in ([True]',1)[0])
for armed in ([True] if '--armed-only' in sys.argv else [False,True]):
    name='vanguard-shock-trooper-refined'+('-armed' if armed else '')
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
    old=bpy.data.images['Vanguard surface atlas • 1024'];old.name='OldAtlas'
    atlas,colors=make_atlas()
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image==old:n.image=atlas
    bpy.data.images.remove(old,do_unlink=True)
    for m in bpy.data.materials:
        if 'atlas_index' in m:
            i=m['atlas_index'];col=np.array(swatches[i][1]);m.diffuse_color=(*np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4),1)
    for o in bpy.data.objects:
        if o.type=='MESH' and 'SurfaceAtlas' in o.data.uv_layers:
            uv=o.data.uv_layers['SurfaceAtlas'];o.data.uv_layers.active=uv;uv.active_render=True
            for other in list(o.data.uv_layers):
                if other.name!='SurfaceAtlas':o.data.uv_layers.remove(other)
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
