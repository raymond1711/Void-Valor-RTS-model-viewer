"""Validate GLB structure, animation and turret pivot; viewer byte geometry consistency."""
import json,struct,base64,re,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
def glb(p):
    data=p.read_bytes();magic,version,size=struct.unpack_from('<4sII',data)
    assert magic==b'glTF' and version==2 and size==len(data),p
    n,t=struct.unpack_from('<I4s',data,12);assert t==b'JSON'
    return json.loads(data[20:20+n])
for stem in ('vanguard-enforcer-female-refined','vanguard-enforcer-male-refined','vanguard-enforcer-female-refined-armed','vanguard-enforcer-male-refined-armed','vanguard-apc-refined','vanguard-tank-refined'):
    g=glb(root/'models'/f'{stem}.glb')
    assert g['images'] and all('bufferView' in im for im in g['images'])
    src=(root/'models'/f'{stem}.js').read_text()
    b=base64.b64decode(re.search(r'\]=("[A-Za-z0-9+/=]+")',src).group(1).strip('"'))
    assert len(b)%48==0 and len(b)>10000
    tri=len(b)//48
    if 'enforcer' in stem:
        assert len(g['skins'][0]['joints'])==17
        assert {'Idle','Run','Bend'}<=set(a['name'] for a in g['animations'])
    else:
        turret=next(n for n in g['nodes'] if n['name']=='TurretYaw');assert 'mesh' in turret and 'translation' in turret
        assert any(a['name']=='TurretTurn' for a in g['animations'])
        pivot=json.loads(src.split('window.VV_TURRETS[')[-1].split(']=')[1].rstrip(';'))
        assert 0<pivot['start']<len(b)//16
    print(stem,tri,'triangles,',len(g['animations']),'animations; verified')
