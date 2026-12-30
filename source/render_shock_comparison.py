import os,bpy
from mathutils import Matrix
source=os.path.join(os.path.dirname(__file__),'build_shock_refined.py')
exec(open(source).read().rsplit('for armed in ([True]',1)[0])
for armed in (False,True):
    name='vanguard-shock-trooper'+('-armed' if armed else '')
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'models',name+'.blend'))
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    lo=min((o.matrix_world@v.co).z for o in obs for v in o.data.vertices)
    hi=max((o.matrix_world@v.co).z for o in obs for v in o.data.vertices)
    transform=Matrix.Scale(1.95/(hi-lo),4)@Matrix.Translation((0,0,-lo))
    for o in obs:o.matrix_world=transform@o.matrix_world
    for v,ang in [('preview',(-3,-4,1.3)),('front',(-5,0,.2)),('rear',(5,0,.2)),('side',(0,-5,.2)),('rts',(-.8,0,.9))]:
        camera_render(name+'-compare-'+v,ang,44/.87 if v=='rts' else 2.23,res=640 if v in ['preview','rts'] else 560)
