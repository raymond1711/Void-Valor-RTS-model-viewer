/* Void & Valor — embedded GLB skeletal preview for animated organic models.
   Self-contained; the original viewer handles all existing rigid models. */
(()=>{
'use strict';
const $=id=>document.getElementById(id), canvas=$('skinCanvas'), original=$('canvas'), fallback=$('fallback'), box=$('artTools'), status=$('status');
const VERT=`#version 300 es
precision highp float;
in vec3 position;in vec3 normal;in vec2 uv0;in vec4 joints;in vec4 weights;
uniform mat4 vp;uniform mat4 bones[32];
out vec3 worldPos;out vec3 worldNormal;out vec2 uv;
void main(){
 mat4 s=weights.x*bones[int(joints.x)]+weights.y*bones[int(joints.y)]+weights.z*bones[int(joints.z)]+weights.w*bones[int(joints.w)];
 vec4 p=s*vec4(position,1.);worldPos=p.xyz;worldNormal=mat3(s)*normal;uv=uv0;gl_Position=vp*p;
}`;
const FRAG=`#version 300 es
precision highp float;
in vec3 worldPos;in vec3 worldNormal;in vec2 uv;
uniform sampler2D baseTex,normalTex;uniform vec4 baseColor;uniform vec3 emission;uniform float hasColor,hasNormal,normalScale,roughness,groundClip,blendMode;
out vec4 outColor;
void main(){
 if(groundClip>.5 && worldPos.y<0.) discard;
 vec4 texel=texture(baseTex,uv);
 vec4 albedo=baseColor*mix(vec4(1.),vec4(pow(max(texel.rgb,vec3(0.)),vec3(2.2)),texel.a),hasColor);
 if(albedo.a<(blendMode>.5?.003:.12))discard;
 vec3 N=normalize(worldNormal);
 if(!gl_FrontFacing)N=-N;
 if(hasNormal>.5){
  vec3 dp1=dFdx(worldPos),dp2=dFdy(worldPos);vec2 du1=dFdx(uv),du2=dFdy(uv);
  vec3 T=dp1*du2.y-dp2*du1.y;vec3 B=dp2*du1.x-dp1*du2.x;
  float det=du1.x*du2.y-du1.y*du2.x;
  if(abs(det)>0.0000001&&length(T)>0.000001&&length(B)>0.000001){
    T=normalize(T)*sign(det);T=normalize(T-N*dot(N,T));B=normalize(cross(N,T))*sign(det);
    vec3 n=texture(normalTex,uv).rgb*2.-1.;N=normalize(mat3(T,B,N)*vec3(n.xy*normalScale,n.z));
  }
 }
 float key=max(0.,dot(N,normalize(vec3(.65,1.,.75))));
 float fill=max(0.,dot(N,normalize(vec3(-.8,.4,.7))));
 float rim=max(0.,dot(N,normalize(vec3(.1,.45,-1.))));
 vec3 linear=albedo.rgb*(.43+.64*key+.26*fill+.15*rim)+emission;
 vec3 tone=linear/(1.+.26*linear);
 outColor=vec4(pow(max(tone,vec3(0.)),vec3(1./2.2)),albedo.a);
}`;
let gl=null,program=null,uniforms={},attrs={},white=null,flatNormal=null;
let active=false,generation=0,model=null,item=null,frame=0,last=0;
let clip=null,time=0,playing=true,speed=1,spin=false,yaw=.65,pitch=.23,dist=2.7,ortho=false,rts=false,base=2.7;
let clipSelect,playButton,seek,clock,speedSelect;
const I=()=>new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>{let l=Math.hypot(...a)||1;return a.map(v=>v/l)};
function trs(t,q,s){
 const [x,y,z,w]=q,x2=x+x,y2=y+y,z2=z+z,xx=x*x2,xy=x*y2,xz=x*z2,yy=y*y2,yz=y*z2,zz=z*z2,wx=w*x2,wy=w*y2,wz=w*z2;
 return new Float32Array([(1-yy-zz)*s[0],(xy+wz)*s[0],(xz-wy)*s[0],0,(xy-wz)*s[1],(1-xx-zz)*s[1],(yz+wx)*s[1],0,(xz+wy)*s[2],(yz-wx)*s[2],(1-xx-yy)*s[2],0,t[0],t[1],t[2],1]);
}
function shader(type,source){const sh=gl.createShader(type);gl.shaderSource(sh,source);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh}
function tex1(rgba){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(rgba));gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);return t}
function init(){
 if(program)return;
 gl=canvas.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:false});
 if(!gl)throw Error('WebGL 2 is niet beschikbaar.');
 program=gl.createProgram();const vs=shader(gl.VERTEX_SHADER,VERT),fs=shader(gl.FRAGMENT_SHADER,FRAG);
 gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);gl.deleteShader(vs);gl.deleteShader(fs);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 gl.useProgram(program);
 for(const a of ['position','normal','uv0','joints','weights'])attrs[a]=gl.getAttribLocation(program,a);
 for(const u of ['vp','bones[0]','baseTex','normalTex','baseColor','emission','hasColor','hasNormal','normalScale','roughness','groundClip','blendMode'])uniforms[u]=gl.getUniformLocation(program,u);
 gl.uniform1i(uniforms.baseTex,0);gl.uniform1i(uniforms.normalTex,1);
 white=tex1([255,255,255,255]);flatNormal=tex1([128,128,255,255]);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.clearColor(0,0,0,0);
}
const dims={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
const typed={5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
async function load(path,parts,encoding){
 const read=async p=>{const r=await fetch(p+'?v=0.39.3');if(!r.ok)throw Error('GLB niet gevonden ('+r.status+')');return r.arrayBuffer()};
 let file;if(parts?.length){const buffers=await Promise.all(parts.map(read));const bytes=new Uint8Array(buffers.reduce((sum,b)=>sum+b.byteLength,0));let at=0;for(const b of buffers){bytes.set(new Uint8Array(b),at);at+=b.byteLength}file=bytes.buffer}else file=await read(path);
 if(encoding==='gzip'){if(typeof DecompressionStream==='undefined')throw Error('Deze browser kan de gecomprimeerde GLB niet openen.');file=await new Response(new Blob([file]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}
 const header=new DataView(file);
 if(header.getUint32(0,true)!==0x46546c67||header.getUint32(4,true)!==2)throw Error('Ongeldig GLB-bestand.');
 let offset=12,j=null,bin=null;
 while(offset+8<=file.byteLength){const n=header.getUint32(offset,true),type=header.getUint32(offset+4,true);if(offset+8+n>file.byteLength)throw Error('Onvolledig GLB-bestand');if(type===0x4e4f534a)j=JSON.parse(new TextDecoder().decode(new Uint8Array(file,offset+8,n)));if(type===0x004e4942)bin=file.slice(offset+8,offset+8+n);offset+=8+n}
 if(!j||!bin)throw Error('GLB zonder meshdata.');
 const buffers=[],textures=[],vaos=[];let disposed=false;
 const dispose=()=>{if(disposed)return;disposed=true;for(const b of buffers)gl.deleteBuffer(b);for(const t of textures)gl.deleteTexture(t);for(const v of vaos)gl.deleteVertexArray(v)};
 const accessCache=new Map();
 function accessor(i){
  if(accessCache.has(i))return accessCache.get(i);
  const a=j.accessors[i],b=j.bufferViews[a.bufferView],T=typed[a.componentType],n=dims[a.type],len=a.count*n,off=(b.byteOffset||0)+(a.byteOffset||0),stride=b.byteStride||n*T.BYTES_PER_ELEMENT;
  if(!T||!n||a.sparse)throw Error('Niet-ondersteund GLB-accessor.');
  let values;
  if(stride===n*T.BYTES_PER_ELEMENT&&off%T.BYTES_PER_ELEMENT===0)values=new T(bin,off,len);
  else{values=new T(len);for(let k=0;k<a.count;k++){const row=new T(bin.slice(off+k*stride,off+k*stride+n*T.BYTES_PER_ELEMENT));values.set(row,k*n)}}
  const out={a,values,n};accessCache.set(i,out);return out;
 }
 try{
 const meshIndex=j.nodes.findIndex(n=>n.mesh!==undefined&&n.skin!==undefined);if(meshIndex<0)throw Error('Rig ontbreekt.');
 const mn=j.nodes[meshIndex],skin=j.skins[mn.skin],joints=skin.joints;
 if(joints.length>32)throw Error('Meer dan 32 bones wordt niet ondersteund.');
 const inverse=accessor(skin.inverseBindMatrices).values;
 const parents=Array(j.nodes.length).fill(-1);j.nodes.forEach((n,i)=>(n.children||[]).forEach(ch=>parents[ch]=i));
 const defaults=j.nodes.map(n=>({translation:n.translation||[0,0,0],rotation:n.rotation||[0,0,0,1],scale:n.scale||[1,1,1],matrix:n.matrix?new Float32Array(n.matrix):null}));
 // Embedded textures: retain glTF UV orientation (do not vertically flip).
 const texData=[];
 for(const t of j.textures||[]){
  const im=j.images[t.source],bv=j.bufferViews[im.bufferView],data=new Uint8Array(bin,bv.byteOffset||0,bv.byteLength);
  const decoded=await createImageBitmap(new Blob([data],{type:im.mimeType||'image/png'}),{colorSpaceConversion:'none'});
  const g=gl.createTexture();textures.push(g);gl.bindTexture(gl.TEXTURE_2D,g);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,decoded);decoded.close();gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);texData.push(g);
 }
 const prims=[];let triangles=0;
 const attrNames={POSITION:'position',NORMAL:'normal',TEXCOORD_0:'uv0',JOINTS_0:'joints',WEIGHTS_0:'weights'};
 for(const meshNode of j.nodes.filter(n=>n.mesh!==undefined&&n.skin===mn.skin)) for(const primitive of j.meshes[meshNode.mesh].primitives){
  if(primitive.mode!==undefined&&primitive.mode!==4)continue;
  const vao=gl.createVertexArray();vaos.push(vao);gl.bindVertexArray(vao);
  for(const [name,target] of Object.entries(attrNames)){
   const loc=attrs[target],idx=primitive.attributes[name];if(loc<0)continue;
   if(idx===undefined){gl.disableVertexAttribArray(loc);gl.vertexAttrib4f(loc,0,0,0,target==='weights'?1:0);continue}
   const {a,values,n}=accessor(idx),buffer=gl.createBuffer();buffers.push(buffer);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,values,gl.STATIC_DRAW);gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,n,a.componentType,!!a.normalized,0,0);
  }
  const ind=accessor(primitive.indices),ib=gl.createBuffer();buffers.push(ib);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ind.values,gl.STATIC_DRAW);
  const material=j.materials[primitive.material]||{},p=material.pbrMetallicRoughness||{},ext=material.extensions?.KHR_materials_emissive_strength?.emissiveStrength||1;
  prims.push({blend:material.alphaMode==='BLEND'&&['Network • soft green haze','Void • protective haze','Void • translucent wings','Void • field haze'].includes(material.name),vao,count:ind.a.count,type:ind.a.componentType,color:p.baseColorFactor||[1,1,1,1],tex:texData[p.baseColorTexture?.index],normal:texData[material.normalTexture?.index],normalScale:material.normalTexture?.scale??1,roughness:p.roughnessFactor??1,emission:(material.emissiveFactor||[0,0,0]).map(x=>x*ext)});
  triangles+=ind.a.count/3;
 }
 gl.bindVertexArray(null);
 const clips=(j.animations||[]).map(a=>{
  let duration=0;
  let channels=a.channels.map(c=>{const s=a.samplers[c.sampler],times=accessor(s.input).values,vals=accessor(s.output);duration=Math.max(duration,times[times.length-1]);return {node:c.target.node,path:c.target.path,times,values:vals.values,n:vals.n,interpolation:s.interpolation||'LINEAR'}});
  return {name:a.name,duration,channels};
 });
 return {j,defaults,parents,joints,inverse,prims,clips,triangles,dispose};
 }catch(e){dispose();throw e}
}
function sample(c,t){
 const a=c.times,last=a.length-1,n=c.n,v=c.values;
 if(t<=a[0])return Array.from(v.subarray(0,n));
 if(t>=a[last])return Array.from(v.subarray(last*n,(last+1)*n));
 let lo=0,hi=last;while(hi-lo>1){let mid=(lo+hi)>>1;if(a[mid]<=t)lo=mid;else hi=mid}
 const x=c.interpolation==='STEP'?0:(t-a[lo])/(a[hi]-a[lo]),av=Array.from(v.subarray(lo*n,(lo+1)*n)),bv=Array.from(v.subarray(hi*n,(hi+1)*n));
 if(c.path==='rotation'){
  let d=av.reduce((r,q,i)=>r+q*bv[i],0);if(d<0){d=-d;for(let i=0;i<4;i++)bv[i]=-bv[i]}
  if(d>.9995)return norm(av.map((v,i)=>v+(bv[i]-v)*x));
  let th=Math.acos(Math.max(-1,Math.min(1,d))),st=Math.sin(th);return av.map((v,i)=>(v*Math.sin((1-x)*th)+bv[i]*Math.sin(x*th))/st);
 }
 return av.map((v,i)=>v+(bv[i]-v)*x);
}
function palette(t){
 const poses=model.defaults.map(p=>({...p}));
 if(clip)for(const c of clip.channels)poses[c.node][c.path]=sample(c,t);
 const matrices=Array(poses.length);
 function world(i){if(matrices[i])return matrices[i];const p=poses[i],local=p.matrix||trs(p.translation,p.rotation,p.scale),parent=model.parents[i];return matrices[i]=parent<0?local:mul(world(parent),local)}
 const result=new Float32Array(32*16);
 for(let i=0;i<model.joints.length;i++)result.set(mul(world(model.joints[i]),model.inverse.subarray(i*16,i*16+16)),i*16);
 for(let i=model.joints.length;i<32;i++)result.set(I(),i*16);return result;
}
function framing(){const f=item?.clipViews?.[clip?.name];return {center:f?.center||item?.viewCenter||[0,(item?.heightM||1.7)*.5,0],scale:f?.scale||item?.viewScale||item?.heightM||1.7}}
function camera(){
 let center=framing().center,c=Math.cos(pitch),towards=[Math.sin(yaw)*c,Math.sin(pitch),Math.cos(yaw)*c],eye=center.map((x,i)=>x+towards[i]*dist);
 let right=norm(cross([0,1,0],towards)),up=cross(towards,right),view=new Float32Array([right[0],up[0],towards[0],0,right[1],up[1],towards[1],0,right[2],up[2],towards[2],0,-dot(right,eye),-dot(up,eye),-dot(towards,eye),1]);
 const aspect=canvas.width/canvas.height,near=.015,far=180;
 let proj;
 if(ortho){const v=dist*Math.tan(Math.PI/10),s=v*aspect;proj=new Float32Array([1/s,0,0,0,0,1/v,0,0,0,0,-2/(far-near),0,0,0,-(far+near)/(far-near),1])}
 else{const f=1/Math.tan(Math.PI/10);proj=new Float32Array([f/aspect,0,0,0,0,f,0,0,0,0,(far+near)/(near-far),-1,0,0,2*far*near/(near-far),0])}
 return mul(proj,view);
}
function draw(){
 if(!active||!model||canvas.hidden)return;
 const dpr=Math.min(devicePixelRatio||1,2),w=Math.max(1,Math.round(canvas.clientWidth*dpr)),h=Math.max(1,Math.round(canvas.clientHeight*dpr));
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.useProgram(program);
 gl.uniformMatrix4fv(uniforms.vp,false,camera());gl.uniformMatrix4fv(uniforms['bones[0]'],false,palette(time));gl.uniform1f(uniforms.groundClip,item?.groundClip?1:0);
 gl.disable(gl.BLEND);gl.depthMask(true);
 const renderPrimitive=p=>{
  gl.uniform1f(uniforms.blendMode,p.blend?1:0);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,p.tex||white);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,p.normal||flatNormal);
  gl.uniform4fv(uniforms.baseColor,p.color);gl.uniform3fv(uniforms.emission,p.emission);gl.uniform1f(uniforms.hasColor,p.tex?1:0);gl.uniform1f(uniforms.hasNormal,p.normal?1:0);gl.uniform1f(uniforms.normalScale,p.normalScale);gl.uniform1f(uniforms.roughness,p.roughness);
  gl.bindVertexArray(p.vao);gl.drawElements(gl.TRIANGLES,p.count,p.type,0);
 };
 for(const p of model.prims)if(!p.blend)renderPrimitive(p);
 if(model.prims.some(p=>p.blend)){
  gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
  for(const p of model.prims)if(p.blend)renderPrimitive(p);
  gl.depthMask(true);gl.disable(gl.BLEND);
 }
 gl.bindVertexArray(null);
}
const labels={Manifestation:'Uit rift manifesteren',Damaged:'Beschadigd',Destroy:'Vernietiging',Summon_Worker:'Rift Weaver oproepen',Build_Area:'Bouwgebied',Regeneration_Field:'Regeneratieveld',Open_Book:'Altaarboek openen',Invoke_Unit:'Humanoïde oproepen',Dual_Invocation:'Twee units oproepen',Research_Pulse:'Onderzoeksritueel',Eternal_Knowledge:'Eternal Knowledge',Channel_1_Heralds:'1 Herald actief',Channel_2_Heralds:'2 Heralds actief',Channel_3_Heralds:'3 Heralds actief',Channel_4_Heralds:'4 Heralds actief',Channel_5_Heralds:'5 Heralds actief',Invoke_Herald:'Heralds achtereenvolgens oproepen',Invoke_Herald_1:'Herald 1 oproepen',Invoke_Herald_2:'Herald 2 oproepen',Invoke_Herald_3:'Herald 3 oproepen',Invoke_Herald_4:'Herald 4 oproepen',Invoke_Herald_5:'Herald 5 oproepen',Release_Ground:'Bugs uitvliegen – grond',Release_Air:'Bugs uitvliegen – lucht',Return_Bugs:'Bugs keren terug',Connect_Wall:'Twee beacons – Void-muur',Wall_Crossing_Pulse:'Passage – schade over tijd',Disconnect_Field:'Muurverbinding verbroken',Dimensional_Collapse:'Dimensional Collapse',Manifest_Beast:'Corruption-unit manifesteren',Dual_Manifestation:'Twee zware units',Hatch_Aerial:'Vliegunit manifesteren',Dual_Brood:'Twee vliegunits',Build_Channel:'Gebouw manifesteren',Dimensional_Restoration:'Repareren',Ritual_Channel:'Inkomstenritueel',Walk_To_Socket:'Naar rituele positie lopen',Invocation:'Oproepen',Formation:'Zwermformatie',Dive_Attack:'Duikaanval op grond',Air_Combat:'Luchtgevecht',Endless_Infestation:'Regeneratie – nieuwe bug',Turn:'Draaien',Ascend:'Stijgen',Descend:'Dalen',Tail_Aim_Ground:'Staart richten op grond',Tail_Aim_Air:'Staart richten op lucht',Tail_Shot_Ground:'Angelprojectiel – grond',Tail_Shot_Air:'Angelprojectiel – lucht',Corrosive_Sting:'Corrosive Sting',Charge:'Staart opladen',Abyssal_Barrage_Ground:'Abyssal Barrage – grond (5)',Abyssal_Barrage_Air:'Abyssal Barrage – lucht (5)',Crash:'Neerstorten',Burrow_Locomotion:'Golvend in en uit de grond',Dive:'Onderduiken',Emerge:'Bovenkomen',Bite:'Beet',Corrupted_Saliva:'Corrupt slijm',Abyssal_Ambush:'Abyssal Ambush',Heavy_Walk:'Zware loop',Raise_Arms:'Armen heffen',Ground_Slam:'Grondslag en shockwave',Cataclysmic_Rupture:'Cataclysmic Rupture',Heavy_Melee:'Zware vuistslag',Block:'Schild blokkeren',Plant_Shield:'Schild op de grond plaatsen',Abyssal_Bastion:'Abyssal Bastion – beschermingsveld',Retrieve_Shield:'Schild ophalen',Aim:'Richten',Draw_String:'Boogpees aanspannen',Materialize_Arrow:'Pijl materialiseren',Fire_Arrow:'Void-pijl afvuren',Void_Penetration:'Void Penetration',Mark_of_Oblivion:'Mark of Oblivion',Echo_Volley:'Echo Volley',Echo_Bombardment:'Echo Bombardment',Combine_Arrows:'Pijlen samenvoegen',Mode_In:'Artilleriestand inschakelen',Mode_Out:'Terug naar salvo-modus',Endless_Echoes_Volley:'Endless Echoes – terugkaatsen',Endless_Echoes_Bombardment:'Endless Echoes – tweede explosie',Lightning_Attack:'Void-bliksem',Sword_Attack:'Void-zwaard',Personal_Rift:'Persoonlijke rift',Leap_Landing:'Sprong en landing',Hover_Move:'Zwevend bewegen',Orb_Attack:'Void-orb',Mind_Control:'Geest overnemen',Dual_Orbs:'Dubbele orb',Psychic_Singularity:'Psychic Singularity',Dual_Control:'Twee doelen overnemen',Parallel_Heal:'Dubbele genezing',Abyssal_Rebirth:'Abyssal Rebirth',Idle:'Stilstaan',Walk:'Lopen',Run:'Rennen',Build:'Bouwen',Excavate:'Wortel opgraven',HealTree:'Boom genezen',Dismantle:'Afbreken',LifeSurge:'Levensenergie',Throw:'Projectiel gooien',Melee:'Melee',SolarFlare:'Vuurstoot',Thornlash:'Doornslag',Grenade:'Energiegranaat',VerdantEruption:'Verdant Eruption',Aim:'Richten',FireArrow:'Magische vuurpijl',SolarLance:'Solar Lance',SummonSpirits:'Vuurwezentjes oproepen',Heal:'Genezen',PhoenixBlessing:'Phoenix Blessing',SpiritExpansion:'Vier vuurwezentjes (upgrade)',Fireball:'Vuurbol',SeismicSlam:'Grondslag',BranchThrow:'Tak omhoog werpen',RapidRegrowth:'Snelle takgroei',BindingResin:'Bindende hars',ExtendedBranches:'Verlengde takken',CanopyBarrage:'Canopy Barrage (3 takken)',SeedVolley:'Zaadbol (6 wezentjes)',FertileSeedPods:'Zaadbol (8 wezentjes)',OvergrowthSeed:'Overgrowth Seed (12 wezentjes)',Flight:'Vliegen',Attack:'Aanval',ExpandedColony:'Uitgebreide zwerm',BurningWings:'Brandende vleugels',EmberVortex:'Ember Vortex',GroundIdle:'Grondmodus',GroundTentacle:'Tentakelaanval (grond)',Takeoff:'Opstijgen en rotor uitklappen',Hover:'Hoveren',AirTentacle:'Tentakelaanval (lucht)',Land:'Landen en rotor invouwen',PredatoryDescent:'Predatory Descent',RotorGrowth:'Rotor-upgrade',GraspingTendrils:'Grasping Tendrils',Grow:'Uit de grond groeien',WorkerBirth:'Worker creëren',Wither:'Afsterven',Dormant:'Afgestorven',Restore:'Herstellen',HeartOfLife:'Heart of Life',RootSanctuary:'Root Sanctuary',Reactivate:'Wortel reactiveren',RootResilience:'Root Resilience',Reclaimers1:'Niveau 1 · één Reclaimer',Reclaimers2:'Niveau 2 · twee Reclaimers',Reclaimers3:'Niveau 3 · drie Reclaimers',Reclaimers4:'Niveau 4 · vier Reclaimers',Reclaimers5:'Niveau 5 · vijf Reclaimers',MaxHarvest:'Maximale energiewinning',UnitBirth:'Eenheid creëren',SolarConvergence:'Solar Convergence',VerdantConvergence:'Verdant Convergence',Damaged:'Beschadigd',Repair:'Herstellen',Shotgun:'Vuurballen (5)',WildfireVolley:'Wildfire Volley (7)',RapidBloom:'Rapid Bloom',NetworkThree:'Netwerk · 3 beacons',NetworkFour:'Netwerk · 4 beacons',PhotosyntheticOvergrowth:'Photosynthetic Overgrowth',Research:'Onderzoeksritueel',StoneheartRitual:'Stoneheart Ritual'};
function updateTime(){if(seek&&clip){seek.value=String(time);clock.textContent=time.toFixed(2)+' / '+clip.duration.toFixed(2)+' s'}}
function tick(now){
 frame=0;if(!active||!model)return;
 const dt=last?Math.min((now-last)/1000,.1):0;last=now;
 if(playing&&clip?.duration>0){time=(time+dt*speed)%clip.duration;updateTime()}
 if(spin)yaw+=dt*.42;
 draw();if(playing||spin)frame=requestAnimationFrame(tick);else last=0;
}
function schedule(){if(!frame)frame=requestAnimationFrame(tick);}
function setClip(name){const ratio=dist/Math.max(.001,base);clip=model.clips.find(c=>c.name===name)||model.clips[0];if(item.clipViews&&!rts){base=framing().scale*2.18*Math.max(1,canvas.clientHeight/Math.max(1,canvas.clientWidth));dist=base*Math.max(.4,Math.min(4,ratio))}time=0;last=0;seek.max=String(clip.duration||1);seek.value='0';updateTime();schedule()}
function setPlay(v){playing=v;playButton.textContent=v?'Pauzeren':'Afspelen';playButton.setAttribute('aria-pressed',String(v));last=0;schedule()}
function controls(){
 box.replaceChildren();box.hidden=false;
 const label=document.createElement('label');label.textContent='Animatie';
 clipSelect=document.createElement('select');clipSelect.setAttribute('aria-label','Animatie');clipSelect.style.cssText='width:auto;min-width:146px;margin:0';
 for(const c of model.clips){const o=document.createElement('option');o.value=c.name;o.textContent=labels[c.name]||c.name;clipSelect.append(o)}
 clipSelect.value=model.clips.find(c=>c.name==='Idle')?.name||model.clips[0].name;
 clipSelect.onchange=()=>{setClip(clipSelect.value);setPlay(true)};
 playButton=document.createElement('button');playButton.onclick=()=>setPlay(!playing);
 const restart=document.createElement('button');restart.textContent='Opnieuw';restart.onclick=()=>{time=0;updateTime();schedule()};
 seek=document.createElement('input');seek.type='range';seek.min='0';seek.step='.01';seek.setAttribute('aria-label','Animatie tijdlijn');seek.style.minWidth='120px';seek.oninput=()=>{time=Number(seek.value);setPlay(false);updateTime();schedule()};
 clock=document.createElement('output');clock.style.cssText='font-size:12px;min-width:112px;color:var(--muted)';
 speedSelect=document.createElement('select');speedSelect.setAttribute('aria-label','Afspeelsnelheid');speedSelect.style.cssText='width:auto;margin:0';
 for(const s of [.25,.5,1,1.5,2]){const o=document.createElement('option');o.value=s;o.textContent=s+'×';speedSelect.append(o)}speedSelect.value='1';speedSelect.onchange=()=>{speed=Number(speedSelect.value)};
 box.append(label,clipSelect,playButton,restart,seek,clock,speedSelect);
 if(item.levelModels?.length){const ll=document.createElement('label');ll.textContent=item.levelControlLabel||'Onderzoekslevel';const ls=document.createElement('select');ls.setAttribute('aria-label',item.levelControlLabel||'Onderzoekslevel');for(const v of item.levelModels){const opt=document.createElement('option');opt.value=String(v.level);opt.textContent='L'+v.level+' – '+v.label;ls.append(opt)}ls.value=String(item.selectedLevel||1);ls.onchange=()=>{const v=item.levelModels.find(x=>x.level===Number(ls.value));if(v)document.dispatchEvent(new CustomEvent('vv-level-change',{detail:{...item,...v,selectedLevel:v.level}}));};box.prepend(ll,ls);}
 for(const prop of item.props||[]){const a=document.createElement('a');a.textContent=prop.label+' · GLB';a.href=prop.path;a.download='';a.className='action';box.append(a)}if(item.detailRef){const a=document.createElement('a');a.textContent=item.detailRefLabel||'Reclaimer-referentie';a.href=item.detailRef;a.className='action';a.target='_blank';a.rel='noopener';box.append(a)}setClip(clipSelect.value);setPlay(true);
}
function reset(){if(!active)return;yaw=.65;pitch=item?.viewPitch??.23;ortho=false;rts=false;base=framing().scale*2.18*Math.max(1,canvas.clientHeight/Math.max(1,canvas.clientWidth));dist=base;spin=false;$('rotate').setAttribute('aria-pressed','false');schedule()}
function view(v){if(!active||!model)return;const angles={iso:[.65,.23],front:[0,0],rear:[Math.PI,0],side:[-Math.PI/2,0],right:[Math.PI/2,0],top:[0,Math.PI/2-.0001],rts:[.6,.844]};if(!angles[v])return;[yaw,pitch]=angles[v];ortho=v!=='iso';rts=v==='rts';dist=rts?44:base;spin=false;$('rotate').setAttribute('aria-pressed','false');schedule()}
function zoom(f){if(!active||!model)return;if(rts){rts=false;dist=base*3}dist=Math.max(base*.4,Math.min(base*4,dist*f));schedule()}
function rotate(){if(!active||!model)return;spin=!spin;ortho=false;$('rotate').setAttribute('aria-pressed',String(spin));last=0;schedule()}
function close(){
 if(!active)return;
 active=false;generation++;if(frame)cancelAnimationFrame(frame);frame=0;last=0;
 if(model)model.dispose();model=null;clip=null;playing=false;spin=false;
 canvas.hidden=true;original.hidden=false;fallback.hidden=true;box.replaceChildren();box.hidden=true;
 $('rotate').setAttribute('aria-pressed','false');
}
async function open(entry){
 close();active=true;const token=++generation;item=entry;
 original.hidden=true;canvas.hidden=false;fallback.hidden=true;box.replaceChildren();box.hidden=true;clip=null;time=0;speed=1;playing=false;spin=false;
 try{
  init();reset();
  const next=await load(entry.glb,entry.glbParts,entry.glbEncoding);
  if(!active||token!==generation){next.dispose();return}
  model=next;controls();reset();
  status.textContent=model.triangles.toLocaleString('nl-NL')+' driehoeken · '+model.joints.length+' bones · '+model.clips.length+' animaties';
  $('info').textContent=entry.faction+' · '+entry.type+' · '+entry.heightM.toFixed(2)+' m · Blender-prototype · echte GLB-skeletanimaties';
  schedule();
 }catch(e){if(token!==generation)return;canvas.hidden=true;fallback.hidden=false;fallback.src=entry.preview+'?v=0.39.3';box.hidden=true;status.textContent='GLB-weergave niet beschikbaar · Blender-render';$('info').textContent=entry.faction+' · '+entry.type+' · '+e.message+' Download GLB voor de animaties.';console.error(e)}
}
const pointers=new Map();
function separation(){const [a,b]=[...pointers.values()];return a&&b?Math.hypot(a.x-b.x,a.y-b.y):0}
canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});spin=false;$('rotate').setAttribute('aria-pressed','false')});
canvas.addEventListener('pointermove',e=>{const p=pointers.get(e.pointerId);if(!p)return;const before=separation();pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===2){const after=separation();if(before&&after)zoom(before/after)}else{yaw-=(e.clientX-p.x)*.009;pitch=Math.max(-1.48,Math.min(1.569,pitch+(e.clientY-p.y)*.009));ortho=false;schedule()}});
for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>pointers.delete(e.pointerId));
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(e.deltaY*.0015))},{passive:false});
new ResizeObserver(()=>{if(active&&model)schedule()}).observe(canvas);
window.VV_SKIN={get active(){return active},open,close,reset,view,zoom,rotate};
})();



