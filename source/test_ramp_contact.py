"""Check viewer and exported GLB ramp stop against wheel ground plane."""
import json,re,struct,math,base64
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for role in ('atlas-dropship','forward-command-center','mobile-command-center'):
    name='vanguard-'+role
    s=(root/'models'/f'{name}.js').read_text()
    raw=base64.b64decode(re.search(r'VV_MESHES\["[^"]+"\]="([^"]+)"',s)[1])
    meta=json.loads(re.search(r'VV_ARTICULATIONS\["[^"]+"\]=(.*);',s)[1])
    xyz=[tuple(x/1000 for x in struct.unpack_from('<hhh',raw,i)) for i in range(0,len(raw),16)]
    r=next(g for g in meta['groups'] if g['clip']=='RampOpen')
    ground=min(v[2] for i,v in enumerate(xyz) if not r['start']<=i<r['start']+r['count'])
    x,y,z=r['pivot'];a=r['travel']
    end=min(z-(v[0]-x)*math.sin(a)+(v[2]-z)*math.cos(a) for v in xyz[r['start']:r['start']+r['count']])
    assert abs(end-ground)<.003,(name,end,ground)
    raw=(root/'models'/f'{name}.glb').read_bytes()
    n=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+n]);bin=raw[28+n:]
    clip=next(c for c in gltf['animations'] if c['name']=='RampOpen')
    chan=next(c for c in clip['channels'] if c['target']['path']=='rotation')
    ac=gltf['accessors'][clip['samplers'][chan['sampler']]['output']]
    view=gltf['bufferViews'][ac['bufferView']]
    q=struct.unpack_from('<ffff',bin,view.get('byteOffset',0)+ac.get('byteOffset',0)+(ac['count']-1)*16)
    angle=2*math.atan2(-q[2],q[3])
    assert abs(angle-a)<.0001,(angle,a)
    assert gltf['nodes'][chan['target']['node']]['name']=='RearRamp'
    print(name,'contact error mm',round(abs(end-ground)*1000,3),'angle',round(math.degrees(a),2),'GLB matches')
