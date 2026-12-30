"""Append accurate linear GLTF track animation channels without repeated NLA scene baking.
Used after Blender static GLB export. Source geometry and animations remain in .blend.
"""
import json,struct,math,sys
from pathlib import Path
from math import sin,cos,pi
def add_animations(path):
 p=Path(path);raw=p.read_bytes();magic,version,size=struct.unpack_from('<4sII',raw);assert magic==b'glTF' and version==2 and size==len(raw)
 n,tag=struct.unpack_from('<I4s',raw,12);assert tag==b'JSON';g=json.loads(raw[20:20+n]);bn,tag=struct.unpack_from('<I4s',raw,20+n);assert tag==b'BIN\0'
 data=bytearray(raw[28+n:28+n+bn]);g.setdefault('accessors',[]);g.setdefault('bufferViews',[])
 def accessor(rows,kind,limits=False):
  ar=[float(x) for row in rows for x in row];start=len(data);data.extend(struct.pack('<'+'f'*len(ar),*ar))
  v=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(ar)*4})
  a=len(g['accessors']);obj={'bufferView':v,'componentType':5126,'count':len(rows),'type':kind}
  if limits:obj.update(min=[min(r[0] for r in rows)],max=[max(r[0] for r in rows)])
  g['accessors'].append(obj);return a
 def anim(name):return {'name':name,'channels':[],'samplers':[]}
 def channel(a,node,path,time,rows,kind):
  s=len(a['samplers']);a['samplers'].append({'input':time,'output':accessor(rows,kind),'interpolation':'LINEAR'});a['channels'].append({'sampler':s,'target':{'node':node,'path':path}})
 def quat(axis,angle):
  v=[0.,0.,0.,cos(angle/2)];v[axis]=sin(angle/2);return v
 tt=accessor([[float(j)] for j in range(5)],'SCALAR',True);turret=anim('TurretTurn')
 td=accessor([[j/24] for j in range(49)],'SCALAR',True);drive=anim('Drive')
 L=2.82;R=.61;Z=.75;Y=1.48;P=4*L+2*pi*R;links=round(P/.20);pitch=P/links;travel=pitch*14
 def pose(d,s):
  d=d%P
  if d<2*L:return (-L+d,Z-R,-s*Y),0.
  d-=2*L
  if d<pi*R:
   a=-pi/2+d/R;return (L+R*cos(a),Z+R*sin(a),-s*Y),d/R
  d-=pi*R
  if d<2*L:return (L-d,Z+R,-s*Y),pi
  d-=2*L;a=pi/2+d/R
  return (-L+R*cos(a),Z+R*sin(a),-s*Y),pi+d/R
 for i,node in enumerate(g['nodes']):
  nm=node.get('name','')
  if nm=='TurretYaw':channel(turret,i,'rotation',tt,[quat(1,j*pi/2) for j in range(5)],'VEC4')
  elif nm.startswith('Wheel_'):channel(drive,i,'rotation',td,[quat(2,j*2*pi/48) for j in range(49)],'VEC4')
  elif nm.startswith('Track_'):
   _,side,ix=nm.split('_');side=-1 if side=='L' else 1;j=int(ix);locs=[];qs=[];prev=None
   for f in range(49):
    loc,a=pose(j*pitch+travel*f/48,side)
    if prev is not None:
     while a-prev>pi:a-=2*pi
     while a-prev<-pi:a+=2*pi
    locs.append(loc);qs.append(quat(2,a));prev=a
   channel(drive,i,'translation',td,locs,'VEC3');channel(drive,i,'rotation',td,qs,'VEC4')
 assert len(turret['channels'])==1 and len(drive['channels'])==16+4*links
 g['animations']=[turret,drive];g['buffers'][0]['byteLength']=len(data)
 j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);data.extend(b'\0'*((-len(data))%4))
 p.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(data))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print('GLB animation channels:',len(drive['channels']))
if __name__=='__main__':add_animations(sys.argv[1])
