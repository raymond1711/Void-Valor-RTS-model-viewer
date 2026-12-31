import bpy,sys,os,math
path=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=path)
for im in bpy.data.images:
 if im.name.startswith('Vanguard surface atlas'):
  im.unpack(method='REMOVE');im.scale(256,256);im.filepath_raw='/tmp/kit-atlas-'+str(os.getpid())+'.png';im.file_format='PNG';im.save();im.pack()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
rig=bpy.data.objects.get('Vanguard Rig')
if rig:
 rig.rotation_euler.z=math.pi/2
 for t in rig.animation_data.nla_tracks:t.mute=False
else:
 im=next(i for i in bpy.data.images if i.name.startswith('Vanguard surface atlas'))
 open(path.replace('.blend','-atlas.png'),'wb').write(bytes(im.packed_file.data))
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=path.replace('.blend','.glb'),export_format='GLB',export_animations=bool(rig),export_animation_mode='NLA_TRACKS',export_apply=False,export_skins=bool(rig),export_extras=True)
