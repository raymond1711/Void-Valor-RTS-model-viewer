"""Rebuild only the equipped variants with a genuine closed right-hand grasp.
The prop and the glove are distinct editable meshes, weighted to the same hand.
Correct alignment is evaluated in Ready/Treat pose, then inverse-transformed to bind space.
"""
import os,sys,bpy,bmesh,math
from mathutils import Vector,Matrix,Quaternion
source=os.path.join(os.path.dirname(__file__),'build_support_units.py')
exec(open(source).read().rsplit('\nmain()',1)[0])
name='vanguard-velocity-scout' if role=='scout' else 'vanguard-field-medic'
armed_name=name+'-armed'
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
rig_setup();atlas_repack()
def qrot(pb,axis,degrees):
    local=pb.bone.matrix_local.to_3x3().inverted()@V(axis)
    return Quaternion(local,math.radians(degrees))
def equip_pose():
    pose_reset(rig)
    arm=rig.pose.bones['UpperArm.R'];arm.rotation_quaternion=qrot(arm,(1,0,0),-12) @ qrot(arm,(0,1,0),9)
    elbow=rig.pose.bones['Forearm.R'];elbow.rotation_quaternion=qrot(elbow,(0,1,0),69 if role=='scout' else 61)
    hand=rig.pose.bones['Hand.R'];hand.rotation_quaternion=qrot(hand,(0,1,0),-8)
    if role=='medic':
        arm=rig.pose.bones['UpperArm.L'];arm.rotation_quaternion=qrot(arm,(1,0,0),10) @ qrot(arm,(0,1,0),10)
        setrot(rig.pose.bones['Forearm.L'],(0,1,0),25)
    bpy.context.view_layer.update()
# Remove only the open right hand, leaving left glove & wrist textile untouched.
glove=bpy.data.objects['Gloves'];group=glove.vertex_groups['Hand.R'].index
bm=bmesh.new();bm.from_mesh(glove.data);weights=bm.verts.layers.deform.verify()
doomed=[v for v in bm.verts if v[weights].get(group,0)>.5]
print('OPEN RIGHT GLOVE VERTICES REMOVED',len(doomed),flush=True)
assert len(doomed)>200
bmesh.ops.delete(bm,geom=doomed,context='VERTS');bm.to_mesh(glove.data);bm.free();glove.data.update()
# Align the device head in the posed scene; its handle passes through a wrapped grip, not along fingers.
equip_pose()
pb=rig.pose.bones['Hand.R'];deform=pb.matrix @ pb.bone.matrix_local.inverted()
wrist=pb.head.copy()
rot=Matrix.Rotation(math.radians(-7 if role=='scout' else -24),4,'Y') @ Matrix.Rotation(math.radians(7 if role=='scout' else 13),4,'Z')
wrist_local=V((.129,.006,-.077))
posed_frame=Matrix.Translation(wrist) @ rot @ Matrix.Translation(-wrist_local)
bind_frame=deform.inverted() @ posed_frame
pose_reset(rig);bpy.context.view_layer.update()
groups={}
parts=build_prop(role)
for o in parts:o.matrix_world=bind_frame@o.matrix_world;tag(o,'Hand.R')
prop=add_rigged(parts,'Equipment — removable '+('scout sidearm' if role=='scout' else 'medical scanner'),rig)
# Smooth curved segments for a four-finger wrap and opposable thumb. All are exterior glove geometry.
groups={}
def finger(name,points,radii,idx=3):
    verts=[];n=12
    for j,(pt,r) in enumerate(zip(points,radii)):
        p=V(pt);d=(V(points[min(j+1,len(points)-1)])-V(points[max(0,j-1)])).normalized()
        u=V((0,0,1))
        if abs(d.dot(u))>.90:u=V((0,1,0))
        u=(u-d*u.dot(d)).normalized();v=d.cross(u)
        for k in range(n):
            a=k*2*pi/n;verts.append(p+(u*cos(a)+v*sin(a))*r)
    faces=[tuple(range(n-1,-1,-1))]
    for j in range(len(points)-1):
        for k in range(n):faces.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    faces.append(tuple(range((len(points)-1)*n,len(points)*n)))
    o=tag(mesh(name,verts,faces,M[idx],0),'Hand.R')
    for p in o.data.polygons:p.use_smooth=True
    return o
tag(ell('Shaped palm around rear of grip',(.091,.009,-.080),(.041,.032,.044),M[3]),'Hand.R')
tag(ell('Glove wrist transition',(.119,.006,-.077),(.033,.033,.031),M[3]),'Hand.R')
# Three lower fingers contact the forward and outboard sides of the actual handle.
for i,z in enumerate((-.064,-.086,-.108)):
    # The medical grip slopes aft lower down; its finger path tracks the handle silhouette.
    dx=(.009*i if role=='medic' else .004*i)
    finger('Curled finger '+str(i+1),[(.088+dx,.025,z),(.066+dx,.040,z),(.035+dx,.041,z),(.012+dx,.030,z),(.010+dx,.003,z),(.020+dx,-.024,z)], [.012,.013,.012,.011,.010,.008])
    tag(ell('Protective glove knuckle '+str(i+1),(.060+dx,.038,z),(.019,.007,.010),M[7]),'Hand.R')
if role=='scout':
    # Rest the index along the outer shell, rather than floating outside the handle.
    finger('Index finger resting on outer housing',[(.087,.025,-.045),(.061,.040,-.036),(.031,.040,-.030),(.008,.039,-.026),(-.012,.037,-.024)],[.011,.012,.011,.010,.008])
else:
    finger('Upper gripping finger',[(.085,.024,-.042),(.065,.039,-.040),(.034,.040,-.040),(.006,.026,-.041),(.007,-.004,-.043),(.022,-.025,-.045)],[.011,.012,.011,.010,.009,.008])
finger('Opposing thumb',[(.093,-.012,-.056),(.072,-.033,-.043),(.047,-.040,-.031),(.020,-.033,-.033)],[.016,.015,.013,.009])
tag(ell('Back of glove protective pad',(.098,.027,-.080),(.030,.016,.034),M[1]),'Hand.R')
bpy.context.view_layer.update()
parts=list(groups)
for o in parts:o.matrix_world=bind_frame@o.matrix_world
new_hand=add_rigged(parts,'Right glove — fitted closed grasp',rig)
# All grasp components share the same hand bone. Keep rigid prop geometry and the new closed glove independent.
add_equipment_action()
save_export(armed_name,True)
equip_pose()
# The oblique preview now exposes the equipped right hand, and dedicated close-up renders verify both sides.
for v,ang in [('preview',(-3,4,1.3)),('front',(-5,0,.2)),('rear',(5,0,.2)),('side',(0,-5,.2)),('rts',(-.8,0,.9))]:
    camera_render(armed_name+'-'+v,ang,44/.87 if v=='rts' else 2.23,res=560)
target=posed_frame@V((.008,0,-.055))
camera_render(armed_name+'-grip',(-.6,.9,.20),.40,target=target,res=700)
camera_render(armed_name+'-grip-inner',(-.6,-.9,.26),.40,target=target,res=700)
pose_reset(rig)
print('FINISHED',armed_name, 'closed grasp and aligned device',flush=True)
