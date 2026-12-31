import os,sys,bpy,math
exec(open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
mats()
# Fictional deployable cover prop; compact game-scale silhouette.
parts=[]
def add(n,p,d,i,b=.02):
 o=box(n,p,d,M[i],b);parts.append(o);return o
for y in (-.72,0,.72):
 add('Ground stabilizer',(0,y,.07),(.62,.27,.12),7)
 add('Hinged cover segment',(0,y,.52),(.19,.69,.79),1)
 add('Lower bumper',(-.12,y,.26),(.14,.66,.20),5)
 add('Orange upper lip',(-.11,y,.87),(.10,.67,.085),4)
 add('Recessed center panel',(-.121,y,.60),(.055,.48,.30),5)
 add('Top status marker',(-.115,y,.91),(.055,.13,.025),6)
for y in (-.36,.36):add('Panel connector',(0,y,.53),(.22,.08,.54),7)
for o in parts:uv_and_apply(o)
o=join_objects(parts,'CE4_barricade');o['visual_tag']='CE4_barricade'
name='vanguard-tech-barricade'
write_mesh(name)
camera_render(name+'-preview',(-3,4,1.3),2.6,target=(0,0,.5),res=400)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,'models',name+'.glb'),export_format='GLB',export_extras=True)
