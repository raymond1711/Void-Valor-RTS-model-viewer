"""Refined heavy infantry, using the Shock Trooper's continuous body and skin pipeline."""
import os,sys
source=open(os.path.join(os.path.dirname(__file__),'build_shock_refined.py')).read().rsplit('for armed in ([True]',1)[0]
female='--female' in sys.argv
armed='--armed' in sys.argv
name='vanguard-enforcer-'+('female' if female else 'male')+'-refined'+('-armed' if armed else '')
source=source.replace("name='vanguard-shock-trooper-refined'+('-armed' if armed else '')","name=globals()['asset_name']")
source=source.replace("    # collar and armored helmet", "    # collar and armored helmet",1)
start=source.index('    # collar and armored helmet')
end=source.index('    # webbing and covered pelvis',start)
source=source[:start]+'    heavy_head()\n'+source[end:]
source=source.replace('body=body_union()','body=body_union();heavy_body(body);rear_armor()')
source=source.replace('(.09,0,-.106)','(.20,0,-.125)').replace('(-.20,0,-.075)','(-.18,0,-.12)').replace('(-.38,0,1.27)','(-.38,0,1.29)')
source=source.replace('palette(False);weapon(False)','palette(True);weapon(True)').replace("Energy blaster • ","Plasma cannon • ").replace("startswith('Energy blaster')","startswith('Plasma cannon')").replace("'Helmet and respirator'","'Face and hair'")
# Use a single shared atlas; avoid repeated identical files in the catalog.
source=source.replace("    if not name.endswith('bend'):", "    if not name.endswith('bend'):")
# reshape after weighting and before normalization, including the bone positions
source=source.replace('    rig=create_armature()','    heavy_shape(objs)\n    rig=create_armature()')
# Faster matched studio renders, maintain several views.
source=source.replace("scene.cycles.samples=12 if name.endswith('preview') or name.endswith('bend') else 6","scene.cycles.samples=6")
exec(source)
asset_name=name
swatches += [('Warm skin',(.65,.43,.30),0,.76),('Dark brown hair',(.23,.135,.079),0,.85),('Rust red scarf',(.46,.13,.075),0,.91),('Facial detail',(.42,.22,.17),0,.80)]
swatches[1]=('Brown graphite ceramic',(.32,.276,.23),.38,.58)
swatches[5]=('Burnished brown alloy',(.28,.205,.145),.49,.62)
# Posterior shells use the already approved Shock Trooper geometry.
wrap=open(os.path.join(os.path.dirname(__file__),'wrap_shock_armor.py')).read()
exec(wrap[wrap.index('def rear_shell'):wrap.index('def fit(')])
def heavy_head():
    palette(True)
    before=set(bpy.data.objects);head(True,female);bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-before:
        if o.name.startswith('Neck'):
            bpy.data.objects.remove(o,do_unlink=True);continue
        n=o.name
        idx=14 if 'scarf' in n.lower() else 13 if any(k in n.lower() for k in ('hair','lock','fringe','eyebrow','stubble')) else 15 if 'lip' in n.lower() else 3 if 'iris' in n.lower() or 'socket' in n.lower() else 2 if n.startswith('Eye') else 12
        o.data.materials.clear();o.data.materials.append(M[idx]);tag(o,'Chest' if idx==14 else 'Head')
def heavy_body(o):
    o.data.materials.clear();o.data.materials.append(M[0]);o.data.materials.append(M[12])
    for p in o.data.polygons:
        c=o.matrix_world@p.center
        if c.z>1.55 and abs(c.y)<.085:p.material_index=1
        for s in ('L','R'):
            a,b=segments['UpperArm.'+s][:2];f,g=segments['Forearm.'+s][:2]
            d,t=bone_dist(c,a,b);e,u=bone_dist(c,f,g)
            if (d<.105 and .30<t<1.17) or (e<.075 and -.09<u<.30):p.material_index=1
def rear_armor():
    for s in (-1,1):
        contour('Rear shoulder blade wing',[(.104,s*.052,1.485),(.093,s*.135,1.515),(.067,s*.204,1.475),(.104,s*.207,1.388),(.155,s*.153,1.335),(.166,s*.076,1.365)],(.88,s*.43,.08),.019,1,'Chest')
        contour('Wrapped flank armor',[(.150,s*.103,1.366),(.107,s*.196,1.405),(.018,s*.222,1.37),(-.052,s*.198,1.29),(.076,s*.175,1.244),(.133,s*.125,1.25)],(.55,s*.83,0),.017,1,'Spine')
    for z,w,x,b in [(1.224,.117,.141,'Spine'),(1.165,.108,.13,'Spine'),(1.105,.105,.135,'Pelvis')]:
        frontal('Overlapping lumbar armor',x,[(-w,z+.028),(w,z+.028),(w*.84,z-.026),(-w*.84,z-.026)],.016,1,b,True)
    for s in ('L','R'):
        rear_shell('Posterior thigh armor','Thigh.'+s,.16,.73,.108,.103,1.90)
        rear_shell('Calf wrap armor','Shin.'+s,.14,.87,.088,.081,1.90)
        rear_shell('Rear pauldron crown','UpperArm.'+s,-.13,.37,.117,.111,1.53)
        rear_shell('Rear shoulder lame','UpperArm.'+s,.21,.53,.106,.101,1.68)
        rear_shell('Forearm wraparound shell','Forearm.'+s,.14,.90,.075,.066,1.77)
def heavy_shape(objs):
    # Slightly narrower shoulders and waist, fuller hips, naturally shaped torso on female variant.
    def transform(v):
        x,y,z=v
        if female:
            waist=math.exp(-((z-1.11)/.17)**2)
            hips=math.exp(-((z-.91)/.18)**2)
            shoulders=math.exp(-((z-1.45)/.22)**2)
            y*=1-.15*waist+.10*hips-.10*shoulders
            if x<0 and abs(y)<.17:x-=.018*math.exp(-((z-1.39)/.12)**2)
        else:
            y*=1+.045*math.exp(-((z-1.43)/.23)**2)
        return V((x,y,z))
    for o in objs:
        if o.name.startswith('Weapon'):continue
        for v in o.data.vertices:v.co=transform(v.co)
    for k,(a,b,p) in list(segments.items()):segments[k]=(transform(a),transform(b),p)
make(armed)
