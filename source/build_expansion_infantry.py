"""Rigged Vanguard expansion infantry and separate fictional game props."""
import os,sys,bpy,bmesh,math
from mathutils import Vector,Matrix,Quaternion
exec(open(os.path.join(os.path.dirname(__file__),'build_support_units.py')).read().rsplit('\nmain()',1)[0])
kind=role
name='vanguard-combat-engineer' if kind=='engineer' else 'vanguard-phantom-marksman'
propname='vanguard-engineer-repair-tool' if kind=='engineer' else 'vanguard-marksman-energy-rifle'
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models','vanguard-shock-trooper-refined.blend'))
rig_setup();atlas_repack()
armor=bpy.data.objects['Fitted ballistic armor']
for p in armor.data.polygons:
    idx=armor.data.materials[p.material_index].get('atlas_index');bn=bone_for(armor,p);c=p.center
    if idx==1 and (bn.startswith('UpperArm') or bn=='Chest' and c.x<-.14):recolor_face(armor,p,4 if kind=='engineer' else 5)
groups.clear()
def part(n,loc,sz,idx,bone='Chest',be=.012):
    return tag(box(n,loc,sz,M[idx],be),bone)
if kind=='engineer':
    part('Armored field maintenance pack',(.258,0,1.38),(.24,.35,.37),5)
    part('Copper service cover',(.39,0,1.40),(.035,.31,.28),4)
    for s in (-1,1):
        part('Tool supply cartridge',(.29,s*.205,1.36),(.15,.085,.29),7)
        part('Cartridge edge',(.37,s*.205,1.36),(.02,.068,.24),2)
        part('Utility hip pouch',(.01,s*.24,1.03),(.17,.09,.16),8,'Pelvis')
        part('Amber service marker',(.411,s*.08,1.46),(.008,.04,.035),6)
    part('Chest diagnostic module',(-.195,.085,1.42),(.055,.105,.075),7)
    part('Diagnostic amber display',(-.225,.085,1.43),(.008,.08,.028),6)
    part('Helmet service stripe',(.001,0,1.93),(.12,.047,.021),4,'Head',.009)
else:
    part('Compact marksman radio pack',(.23,0,1.38),(.14,.25,.28),7)
    part('Radio orange identification band',(.31,0,1.43),(.014,.22,.038),4)
    for s in (-1,1):
        part('Slim equipment pouch',(.04,s*.22,1.03),(.12,.08,.15),8,'Pelvis')
    # Short field mantle follows rear torso, preserving armor and arm articulation.
    vs=[];fs=[]
    for j in range(7):
        z=1.57-j*.075
        for i in range(13):
            y=(i-6)*(.036+j*.0018)
            x=.17+.105*max(0,1-(y/.27)**2)+.018*math.cos(i*1.6)+.012*j
            vs.append((x,y,z))
    for j in range(6):
        for i in range(12):fs.append((j*13+i,j*13+i+1,(j+1)*13+i+1,(j+1)*13+i))
    o=tag(mesh('Folded rear camouflage mantle',vs,fs,M[8],0),'Chest')
    so=o.modifiers.new('Field cloth thickness','SOLIDIFY');so.thickness=.008
    for p in o.data.polygons:p.use_smooth=True
    part('Helmet rangefinder',(-.115,.118,1.79),(.095,.060,.055),7,'Head',.007)
    part('Rangefinder amber lens',(-.165,.118,1.79),(.01,.038,.033),6,'Head',.003)
add_rigged(list(groups),'Role specific field equipment',rig)
save_export(name);render_review(name)
def build_prop(kind_ignored):
    old=set(bpy.data.objects)
    if kind=='engineer':
        prop_shell('Flared repair housing',[(-.21,.038,.035,0),(-.16,.058,.056,0),(.05,.049,.043,0),(.092,.027,.031,0)],M[5])
        box('Copper service cover',(-.055,0,.048),(.235,.105,.027),M[4],.009)
        cyl('Blunt repair emitter',(-.228,0,0),.044,.045,M[2],'X',24,.008)
        cyl('Amber visual ring',(-.252,0,0),.037,.007,M[6],'X',24,.003)
        cyl('Contact face',(-.263,0,0),.030,.015,M[7],'X',24,.005)
        box('Ergonomic tool grip',(.042,0,-.065),(.058,.052,.125),M[3],.012,(0,-.28,0))
        box('Grip base',(.07,0,-.122),(.047,.056,.021),M[4],.006,(0,-.28,0))
        box('Diagnostic screen frame',(.016,0,.067),(.10,.066,.014),M[7],.006)
        box('Diagnostic display',(.016,0,.075),(.084,.05,.005),M[6],.004)
        for s in (-1,1):box('Copper flank',(-.09,s*.052,.003),(.14,.006,.034),M[4],.006)
    else:
        prop_shell('Long angular energy rifle body',[(-.49,.031,.047,0),(-.36,.039,.058,0),(.085,.041,.057,0),(.14,.034,.045,0)],M[7])
        prop_shell('Copper upper shroud',[(-.43,.032,.019,.046),(-.36,.038,.025,.048),(-.09,.041,.027,.048),(.055,.034,.022,.045)],M[4])
        prop_shell('Slim forward visual emitter',[(-.77,.018,.019,0),(-.68,.024,.024,0),(-.42,.029,.034,0)],M[5])
        cyl('Recessed energy surface',(-.778,0,0),.014,.008,M[6],'X',16,.002)
        box('Ribbed grip',(.043,0,-.079),(.052,.052,.118),M[3],.008,(0,-.10,0))
        box('Grip base',(.044,0,-.139),(.055,.058,.018),M[5],.005)
        box('Rear stock spine',(.22,0,-.004),(.23,.05,.066),M[5],.012)
        box('Stock padded shoulder',(.34,0,-.045),(.043,.061,.14),M[3],.012)
        box('Optic mount',(-.15,0,.073),(.18,.05,.025),M[7],.005)
        cyl('Range optic',(-.15,0,.114),.035,.25,M[7],'X',20,.004)
        cyl('Amber optic lens',(-.28,0,.114),.028,.012,M[6],'X',20,.003)
        for s in (-1,1):
            box('Amber status line',(-.27,s*.041,.01),(.17,.005,.009),M[6],.002)
            for i in range(4):box('Recessed decorative seam',(-.43+i*.045,s*.037,.023),(.012,.006,.04),M[5],.002)
    bpy.context.view_layer.update()
    return sorted(set(bpy.data.objects)-old,key=lambda o:o.name)
# Use the validated wrapped-glove pose and grip alignment from our support units.
role='medic' if kind=='engineer' else 'scout'
src=open(os.path.join(os.path.dirname(__file__),'fix_support_grips.py')).read()
exec(src[src.index('def qrot'):src.index('# All grasp components')])
# Make the equipment labels clear in the editable rig.
prop.name='Equipment — removable '+('repair tool' if kind=='engineer' else 'energy rifle')
add_equipment_action()
for t in rig.animation_data.nla_tracks:
    if t.name=='Treat':t.name='Repair'
save_export(name+'-armed',True)
equip_pose()
for v,ang in [('preview',(-3,4,1.3)),('front',(-5,0,.2)),('rear',(5,0,.2)),('side',(0,-5,.2)),('rts',(-.8,0,.9))]:
    camera_render(name+'-armed-'+v,ang,44/.87 if v=='rts' else 2.45,res=560)
camera_render(name+'-armed-grip',(-.6,.9,.2),.49,target=posed_frame@V((.008,0,-.055)),res=600)
bpy.ops.wm.read_factory_settings(use_empty=True);reset();role=kind;atlas_repack()
parts=build_prop(kind);groups.clear()
for o in parts:uv_and_apply(o)
join_objects(parts,propname);save_export(propname,prop=True)
camera_render(propname+'-preview',(-.65,-.95,.36),1.48 if kind=='marksman' else .52,target=(-.2,0,0) if kind=='marksman' else (-.06,0,-.03),res=560)
print('FINISHED',name,flush=True)
