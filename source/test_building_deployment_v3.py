"""Validate the exported fixed-geometry deployment animation without Blender."""
import pathlib,struct,json,re,base64,gzip,math
root=pathlib.Path(__file__).resolve().parents[1]
for role in ('heli-hub','mobile-tech-lab','standard-turret','advanced-turret'):
 p=root/'models'/('vanguard-'+role)
 raw=p.with_suffix('.glb').read_bytes()
 assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);bin=raw[28+n:]
 def read(idx):
  a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
  data=struct.unpack_from('<'+'f'*k*a['count'],bin,v.get('byteOffset',0)+a.get('byteOffset',0))
  return [data[i:i+k] for i in range(0,len(data),k)]
 clips={a['name']:a for a in g['animations']}
 assert {'Drive','Deploy','Pack'}<=clips.keys()
 if 'turret' in role:assert 'TurretTurn' in clips
 assert all(c['target']['path']!='scale' for a in clips.values() for c in a['channels'])
 def channels(name):
  a=clips[name];result={}
  for ch in a['channels']:
   s=a['samplers'][ch['sampler']];t=read(s['input']);assert len(t)==145 and abs(t[-1][0]-6)<1e-5
   result[(ch['target']['node'],ch['target']['path'])]=read(s['output'])
  return result
 d=channels('Deploy');pk=channels('Pack');assert d.keys()==pk.keys()
 assert all(d[k]==pk[k][::-1] for k in d)
 txt=p.with_suffix('.js').read_text();data=gzip.decompress(base64.b64decode(re.search(r'\]="([^"]+)"',txt)[1]))
 meta=json.loads(txt.split('VV_ARTICULATIONS[')[1].split(']=',1)[1][:-1])
 assert meta['duration']==6 and len(data)%48==0
 assert sum(x['count'] for x in meta['groups'])+meta['body']['count']==len(data)//16
 for x in meta['groups']:
  if x['mode']=='sampled':
   assert len(x['poses'])==145
   assert all(math.isfinite(v) for row in x['poses'] for v in row)
   assert abs(x['poses'][0][6]-1)<1e-5
   for row in x['poses']:assert abs(sum(v*v for v in row[3:])-1)<1e-4
 print(role,'OK',len(data)//48,'triangles,',len(d),'reversed channels')
