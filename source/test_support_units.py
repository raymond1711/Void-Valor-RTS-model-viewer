"""Structural export validation for the v0.6 support models and palette update."""
import json,struct,base64,re,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
def glb(p):
    data=p.read_bytes();magic,version,size=struct.unpack_from('<4sII',data)
    assert magic==b'glTF' and version==2 and size==len(data),p
    n,t=struct.unpack_from('<I4s',data,12);assert t==b'JSON'
    return json.loads(data[20:20+n])
for stem in ('vanguard-velocity-scout','vanguard-velocity-scout-armed','vanguard-field-medic','vanguard-field-medic-armed','vanguard-scout-sidearm','vanguard-medical-tool','vanguard-shock-trooper-refined','vanguard-shock-trooper-refined-armed'):
    g=glb(root/'models'/f'{stem}.glb')
    assert g['images'] and all('bufferView' in im for im in g['images'])
    src=(root/'models'/f'{stem}.js').read_text()
    b=base64.b64decode(re.search(r'\]=("[A-Za-z0-9+/=]+")',src).group(1).strip('"'))
    assert len(b)%48==0 and len(b)>10000
    tri=len(b)//48
    if 'sidearm' not in stem and 'medical-tool' not in stem:
        assert len(g['skins'][0]['joints'])==17
        clips=set(a['name'] for a in g['animations']);assert {'Idle','Run','Bend'}<=clips
        if stem=='vanguard-velocity-scout-armed':assert 'Ready' in clips
        if stem=='vanguard-field-medic-armed':assert 'Treat' in clips
        equipment=[o for o in g['nodes'] if o['name'].startswith('Equipment')]
        if 'shock' not in stem:assert bool(equipment)==stem.endswith('-armed')
    else:assert 'skins' not in g
    print(stem,tri,'triangles,',len(g.get('animations',[])),'animations; verified')
