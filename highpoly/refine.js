/* Void & Valor: deterministic non-destructive Vanguard high-detail mesh / PBR pass. */
(function(root){
'use strict';
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v)),norm=(a)=>{const l=Math.hypot(...a)||1;return a.map(x=>x/l)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
function midpoint(p,q,n,m){
 const avg=p.map((v,i)=>(v+q[i])*.5), nn=norm(n),mm=norm(m);
 if(dot(nn,mm)<.70)return avg;
 const d=avg.map((v,i)=>v-p[i]), e=avg.map((v,i)=>v-q[i]);
 const off=nn.map((v,i)=>-.5*(v*dot(d,nn)+mm[i]*dot(e,mm)));
 const max=Math.hypot(...d)*.18, ol=Math.hypot(...off)||1;
 return avg.map((v,i)=>v+off[i]*Math.min(.8,max/ol));
}
function legacy(bytes,stride){
 const result=new Uint8Array(bytes.length*4),a=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),b=new DataView(result.buffer);
 let out=0;
 function read(i){return {p:[0,1,2].map(k=>a.getInt16(i+2*k,true)),n:[0,1,2].map(k=>a.getInt8(i+6+k)/127),c:[0,1,2].map(k=>a.getUint8(i+9+k)),uv:stride===16?[a.getUint16(i+12,true),a.getUint16(i+14,true)]:[]}}
 function mid(x,y){return {p:midpoint(x.p,y.p,x.n,y.n),n:norm(x.n.map((v,i)=>v+y.n[i])),c:x.c.map((v,i)=>(v+y.c[i])*.5),uv:x.uv.map((v,i)=>(v+y.uv[i])*.5)}}
 function write(v){v.p.forEach((x,i)=>b.setInt16(out+2*i,clamp(Math.round(x),-32768,32767),true));v.n.forEach((x,i)=>b.setInt8(out+6+i,clamp(Math.round(x*127),-127,127)));v.c.forEach((x,i)=>b.setUint8(out+9+i,Math.round(x)));v.uv.forEach((x,i)=>b.setUint16(out+12+2*i,Math.round(x),true));out+=stride}
 for(let i=0;i<bytes.length;i+=stride*3){let x=read(i),y=read(i+stride),z=read(i+2*stride),xy=mid(x,y),yz=mid(y,z),zx=mid(z,x);for(let v of [x,xy,zx,xy,y,yz,zx,yz,z,xy,yz,zx])write(v)}
 return result;
}
function ranges(v){if(Array.isArray(v))return v.map(ranges);if(v&&typeof v==='object')return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,(k==='start'||k==='count')&&typeof x==='number'?x*4:ranges(x)]));return v}
const types={SCALAR:1,VEC2:2,VEC3:3,VEC4:4},ctors={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
function glb(bytes,maps){
 const arr=bytes instanceof Uint8Array?bytes:new Uint8Array(bytes),dv=new DataView(arr.buffer,arr.byteOffset,arr.byteLength),jl=dv.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(arr.subarray(20,20+jl))),old=arr.subarray(28+jl,28+jl+dv.getUint32(20+jl,true));
 if(dv.getUint32(0,true)!==0x46546c67)throw Error('Geen GLB');
 const chunks=[old];let offset=old.byteLength;const align=()=>{let x=(4-offset%4)%4;if(x){chunks.push(new Uint8Array(x));offset+=x}};
 function append(data,target){align();const k=j.bufferViews.length;j.bufferViews.push({buffer:0,byteOffset:offset,byteLength:data.byteLength,...(target?{target}:{})});chunks.push(new Uint8Array(data.buffer,data.byteOffset,data.byteLength));offset+=data.byteLength;return k}
 function read(i){const a=j.accessors[i],b=j.bufferViews[a.bufferView],C=ctors[a.componentType],n=types[a.type];if(!C||!n||a.sparse)throw Error('Niet ondersteunde accessor');const d=new DataView(old.buffer,old.byteOffset+(b.byteOffset||0)+(a.byteOffset||0));const out=new C(a.count*n),step=b.byteStride||n*C.BYTES_PER_ELEMENT,fn={5121:'getUint8',5123:'getUint16',5125:'getUint32',5126:'getFloat32'}[a.componentType];for(let x=0;x<a.count;x++)for(let y=0;y<n;y++)out[x*n+y]=d[fn](x*step+y*C.BYTES_PER_ELEMENT,true);return out}
 function add(data,ty,component,target,bounds=false){const n=types[ty],a={bufferView:append(data,target),componentType:component,count:data.length/n,type:ty};if(bounds){a.min=Array(n).fill(Infinity);a.max=Array(n).fill(-Infinity);for(let i=0;i<data.length;i++){a.min[i%n]=Math.min(a.min[i%n],data[i]);a.max[i%n]=Math.max(a.max[i%n],data[i])}}j.accessors.push(a);return j.accessors.length-1}
 const total=j.meshes.reduce((s,m)=>s+m.primitives.reduce((t,p)=>t+j.accessors[p.indices].count/3,0),0);
 // One curvature-aware pass, except small accessories receive a second pass.
 const passes=total<4500?2:1;
 let final=0;
 for(const mesh of j.meshes)for(const p of mesh.primitives){
  if((p.mode??4)!==4||p.targets)throw Error('Onverwachte primitive');
  let attrs=Object.fromEntries(Object.entries(p.attributes).map(([k,i])=>[k,{data:read(i),type:j.accessors[i].type,ct:j.accessors[i].componentType}]));
  if(!attrs.TEXCOORD_0){let a=attrs.POSITION.data, uv=new Float32Array(a.length/3*2);for(let i=0;i<a.length/3;i++){uv[i*2]=(a[i*3]+a[i*3+2]*.37)*3;uv[i*2+1]=(a[i*3+1]+a[i*3+2]*.73)*3}attrs.TEXCOORD_0={data:uv,type:'VEC2',ct:5126}}
  let idx=read(p.indices);
  for(let pass=0;pass<passes;pass++){
    const n=attrs.POSITION.data.length/3,edges=new Map(), pairs=[], next=new Uint32Array(idx.length*4);
    function edge(a,b){let lo=Math.min(a,b),hi=Math.max(a,b),key=lo*n+hi;if(edges.has(key))return edges.get(key);let v=n+pairs.length;edges.set(key,v);pairs.push([lo,hi]);return v}
    for(let i=0;i<idx.length;i+=3){let a=idx[i],b=idx[i+1],c=idx[i+2],x=edge(a,b),y=edge(b,c),z=edge(c,a);next.set([a,x,z,x,b,y,z,y,c,x,y,z],i*4)}
    const originals=attrs;let newattrs={};
    for(let [k,a] of Object.entries(attrs)){const size=types[a.type],C=ctors[a.ct],d=new C((n+pairs.length)*size);d.set(a.data);for(let t=0;t<pairs.length;t++){let [i,l]=pairs[t],v=n+t, get=(x)=>Array.from(a.data.subarray(x*size,(x+1)*size)),x=get(i),y=get(l),z=x.map((x,h)=>(x+y[h])*.5);if(k==='POSITION'){const a=originals.NORMAL.data;z=midpoint(x,y,Array.from(a.subarray(i*3,i*3+3)),Array.from(a.subarray(l*3,l*3+3)))}else if(k==='NORMAL')z=norm(z);else if(k==='JOINTS_0'||k==='WEIGHTS_0'){const js=originals.JOINTS_0.data,ws=originals.WEIGHTS_0.data,m=new Map();for(let it of [i,l])for(let h=0;h<4;h++)m.set(js[it*4+h],(m.get(js[it*4+h])||0)+ws[it*4+h]*.5);let pairs=[...m].sort((a,b)=>b[1]-a[1]).slice(0,4);while(pairs.length<4)pairs.push([0,0]);const sum=pairs.reduce((s,p)=>s+p[1],0)||1;z=k==='JOINTS_0'?pairs.map(p=>p[0]):pairs.map(p=>p[1]/sum)}d.set(z,v*size)}newattrs[k]={...a,data:d}}
    attrs=newattrs;idx=next;
  }
  p.attributes=Object.fromEntries(Object.entries(attrs).map(([k,a])=>[k,add(a.data,a.type,a.ct,34962,k==='POSITION')]));
  p.indices=add(idx,'SCALAR',5125,34963);final+=idx.length/3;
 }
 j.images??=[];j.textures??=[];j.samplers??=[];const sampler=j.samplers.length;j.samplers.push({magFilter:9729,minFilter:9987,wrapS:10497,wrapT:10497});
 const entries={};
 for(let [name,png] of Object.entries(maps)){const view=append(png),im=j.images.length;j.images.push({name:'Vanguard '+name,bufferView:view,mimeType:'image/png'});entries[name]=j.textures.length;j.textures.push({sampler,source:im})}
 for(const m of j.materials||[]){const name=(m.name||'').toLowerCase();if(/visor|glaz|glass|lens|energy|lamp|emissi|hot core|facial detail|insignia/.test(name))continue;const kind=/skin/.test(name)?'skin':/textile|scarf|webbing|hair|cloth/.test(name)?'cloth':/rubber|sole/.test(name)?'rubber':'armor';if(entries[kind]!==undefined)m.normalTexture={index:entries[kind],scale:kind==='armor'?.55:.35};if(entries[kind+'-rough']!==undefined){m.pbrMetallicRoughness??={};m.pbrMetallicRoughness.metallicRoughnessTexture={index:entries[kind+'-rough']}}}
 // Compact unreferenced old geometry; retain images, animation/accessor and skin data.
 let keepA=new Set();for(let m of j.meshes)for(let p of m.primitives){keepA.add(p.indices);Object.values(p.attributes).forEach(x=>keepA.add(x))}for(let s of j.skins||[])if(s.inverseBindMatrices!==undefined)keepA.add(s.inverseBindMatrices);for(let a of j.animations||[])for(let s of a.samplers){keepA.add(s.input);keepA.add(s.output)}
 let remap=new Map(),acc=[];j.accessors.forEach((a,i)=>{if(keepA.has(i)){remap.set(i,acc.length);acc.push(a)}});j.accessors=acc;
 for(let m of j.meshes)for(let p of m.primitives){p.indices=remap.get(p.indices);for(let k in p.attributes)p.attributes[k]=remap.get(p.attributes[k])}for(let s of j.skins||[])if(s.inverseBindMatrices!==undefined)s.inverseBindMatrices=remap.get(s.inverseBindMatrices);for(let a of j.animations||[])for(let s of a.samplers){s.input=remap.get(s.input);s.output=remap.get(s.output)}
 align();let merged=new Uint8Array(offset),pos=0;for(let c of chunks){merged.set(c,pos);pos+=c.length}
 let keepV=new Set([...j.accessors.map(a=>a.bufferView),...j.images.map(i=>i.bufferView).filter(i=>i!==undefined)]),vmap=new Map(),views=[],parts=[],length=0;
 j.bufferViews.forEach((v,i)=>{if(!keepV.has(i))return;let pad=(4-length%4)%4;if(pad){parts.push(new Uint8Array(pad));length+=pad}let data=merged.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);vmap.set(i,views.length);views.push({...v,byteOffset:length});parts.push(data);length+=data.length});j.bufferViews=views;j.accessors.forEach(a=>a.bufferView=vmap.get(a.bufferView));j.images.forEach(i=>{if(i.bufferView!==undefined)i.bufferView=vmap.get(i.bufferView)});let pad=(4-length%4)%4;parts.push(new Uint8Array(pad));length+=pad;j.buffers[0].byteLength=length;
 j.asset.generator=(j.asset.generator||'')+' | Void & Valor Vanguard high detail';j.extras={...j.extras,vanguardHighPoly:{originalTriangles:total,triangles:final,method:'curvature-aware subdivision, PBR surface detail'}};
 const json=new TextEncoder().encode(JSON.stringify(j)),jsonLen=(json.length+3)&~3,output=new Uint8Array(28+jsonLen+length),out=new DataView(output.buffer);out.setUint32(0,0x46546c67,true);out.setUint32(4,2,true);out.setUint32(8,output.length,true);out.setUint32(12,jsonLen,true);out.setUint32(16,0x4e4f534a,true);output.fill(32,20,20+jsonLen);output.set(json,20);out.setUint32(20+jsonLen,length,true);out.setUint32(24+jsonLen,0x004e4942,true);pos=28+jsonLen;for(let part of parts){output.set(part,pos);pos+=part.length}
 return {bytes:output,originalTriangles:total,triangles:final};
}
root.VV_HIGH={glb,legacy,ranges};
if(typeof module!=='undefined')module.exports=root.VV_HIGH;
})(typeof window==='undefined'?globalThis:window);
