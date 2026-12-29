(()=>{'use strict';
const $=id=>document.getElementById(id),canvas=$('canvas'),status=$('status'),catalog=window.VV_CATALOG;
let gl=null;try{gl=canvas.getContext('webgl',{antialias:true,alpha:true})}catch{}
if(!gl){
  canvas.hidden=true;$('fallback').hidden=false;$('views').hidden=true;$('rotate').hidden=true;$('reset').hidden=true;document.querySelector('.tip').hidden=true;
  let selected=null,armed=false;
  for(const f of [...new Set(catalog.map(x=>x.faction))]){const opt=document.createElement('option');opt.value=opt.textContent=f;$('faction').append(opt)}
  function show(m,keep=false){if(!keep)armed=false;selected=m;const asset=armed&&m.armed?m.armed:m;$('modelTitle').textContent=m.name+' · '+m.code;$('armed').hidden=!m.armed;$('armed').textContent=armed?'Wapen verbergen':'Wapen tonen';$('armed').setAttribute('aria-pressed',String(armed));$('fallback').src='previews/'+asset.id+'-preview.png?v=0.3';$('image').src=m.ref;$('glb').href=asset.glb;$('blend').href=asset.blend;status.textContent='Blender-render · WebGL niet beschikbaar';$('info').textContent=m.faction+' · '+m.type+' · Reserveweergave';list()}
  function list(){const l=$('models');l.replaceChildren();for(const m of catalog.filter(m=>$('faction').value==='all'||m.faction===$('faction').value)){const b=document.createElement('button');b.textContent=m.name;b.classList.toggle('selected',selected?.id===m.id);const s=document.createElement('small');s.textContent=m.code+' · '+m.type;b.append(s);b.onclick=()=>show(m);l.append(b)}}
  $('faction').onchange=()=>{list();if(selected&&$('faction').value!=='all'&&selected.faction!==$('faction').value)show(catalog.find(m=>m.faction===$('faction').value))};
  $('armed').onclick=()=>{if(selected?.armed){armed=!armed;show(selected,true)}};
  $('showRef').onclick=()=>{const open=$('ref').classList.toggle('open');$('showRef').setAttribute('aria-pressed',String(open));$('showRef').textContent=open?'Referentie verbergen':'Referentie tonen'};
  show(catalog[0]);return;
}
const vs=`attribute vec3 p;attribute vec3 n;attribute vec3 c;uniform vec3 center,right,up,outward;uniform float distance,aspect,ortho;varying vec3 color;varying vec3 normal;void main(){vec3 v=p*.001-center;float z=distance-dot(outward,v);float w=mix(z,distance,ortho);gl_Position=vec4(dot(right,v)*2.1/aspect,dot(up,v)*2.1,mix(1.0002*z-.02,(z-distance)*.02*w,ortho),w);color=c;normal=n;}`;
const fs=`precision mediump float;varying vec3 color;varying vec3 normal;void main(){vec3 N=normalize(normal);float key=max(dot(N,normalize(vec3(-.6,-.7,1.0))),0.0);float fill=max(dot(N,normalize(vec3(.8,.4,.6))),0.0);float side=max(dot(N,vec3(0.,0.,1.)),0.0);gl_FragColor=vec4(color*(.48+.38*key+.18*fill+.08*side),1.);}`;
function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
const prog=gl.createProgram();gl.attachShader(prog,shader(gl.VERTEX_SHADER,vs));gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));gl.useProgram(prog);
const u=Object.fromEntries(['center','right','up','outward','distance','aspect','ortho'].map(k=>[k,gl.getUniformLocation(prog,k)]));
const a=Object.fromEntries(['p','n','c'].map(k=>[k,gl.getAttribLocation(prog,k)]));const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
for(const [k,size,type,norm,offset] of [['p',3,gl.SHORT,false,0],['n',3,gl.BYTE,true,6],['c',3,gl.UNSIGNED_BYTE,true,9]]){gl.enableVertexAttribArray(a[k]);gl.vertexAttribPointer(a[k],size,type,norm,12,offset)}
gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);
let yaw=-2.35,pitch=.50,dist=13,base=13,center=[0,0,1.7],count=0,auto=false,ortho=0,current=null,armed=false,loadToken=0,frame=false,cache={};
function draw(){frame=false;const w=Math.round(canvas.clientWidth*Math.min(devicePixelRatio,2)),h=Math.round(canvas.clientHeight*Math.min(devicePixelRatio,2));if(!w||!h)return;if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);if(!count)return;
const d=[Math.cos(yaw)*Math.cos(pitch),Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch)],r=[-Math.sin(yaw),Math.cos(yaw),0],up=[-Math.cos(yaw)*Math.sin(pitch),-Math.sin(yaw)*Math.sin(pitch),Math.cos(pitch)];
gl.uniform3fv(u.center,center);gl.uniform3fv(u.right,r);gl.uniform3fv(u.up,up);gl.uniform3fv(u.outward,d);gl.uniform1f(u.distance,dist);gl.uniform1f(u.aspect,w/h);gl.uniform1f(u.ortho,ortho);gl.drawArrays(gl.TRIANGLES,0,count)}
function schedule(){if(!frame){frame=true;requestAnimationFrame(draw)}}
function defaultView(){yaw=-2.35;pitch=.50;dist=base;ortho=0;schedule()}
const views={iso:[-2.35,.50],front:[Math.PI,0],rear:[0,0],side:[-Math.PI/2,0],right:[Math.PI/2,0],top:[-Math.PI/2,Math.PI/2-.0001]};
function setView(v){[yaw,pitch]=views[v];ortho=v==='iso'?0:1;auto=false;$('rotate').setAttribute('aria-pressed','false');schedule()}
async function select(item,keepView=false){if(!keepView){armed=false;}current=item;const asset=armed&&item.armed?item.armed:item;const armBtn=$('armed');armBtn.hidden=!item.armed;armBtn.textContent=armed?'Wapen verbergen':'Wapen tonen';armBtn.setAttribute('aria-pressed',String(armed));const savedView={yaw,pitch,ortho,zoom:dist/base};const token=++loadToken;count=0;schedule();status.textContent='Model laden…';$('modelTitle').textContent=item.name+' · '+item.code;$('glb').href=asset.glb;$('blend').href=asset.blend;$('image').src=item.ref;$('info').textContent=item.faction+' · '+item.type+' · Blender conceptmodel';renderList();
try{if(!window.VV_MESHES?.[asset.id])await new Promise((resolve,reject)=>{let script=document.createElement('script');script.src=asset.mesh+'?v=0.3';script.onload=resolve;script.onerror=()=>reject(Error('Modelbestand niet gevonden'));document.head.append(script)});
if(token!==loadToken)return;let bytes=cache[asset.id];if(!bytes){const b=atob(window.VV_MESHES[asset.id]);bytes=new Uint8Array(b.length);for(let i=0;i<b.length;i++)bytes[i]=b.charCodeAt(i);cache[asset.id]=bytes}
let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity],dv=new DataView(bytes.buffer);for(let i=0;i<bytes.length;i+=12)for(let k=0;k<3;k++){let x=dv.getInt16(i+k*2,true)*.001;lo[k]=Math.min(lo[k],x);hi[k]=Math.max(hi[k],x)}center=lo.map((x,k)=>(x+hi[k])/2);base=Math.hypot(...hi.map((x,k)=>x-lo[k]))*1.25*Math.max(1,canvas.clientHeight/canvas.clientWidth);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,bytes,gl.STATIC_DRAW);count=bytes.length/12;status.textContent=Math.round(count/3).toLocaleString('nl-NL')+' driehoeken';if(keepView){yaw=savedView.yaw;pitch=savedView.pitch;ortho=savedView.ortho;dist=base*savedView.zoom;schedule()}else defaultView();
}catch(e){status.textContent=e.message}}
function renderList(){const l=$('models');l.replaceChildren();for(const m of catalog.filter(m=>$('faction').value==='all'||m.faction===$('faction').value)){const b=document.createElement('button');b.textContent=m.name;b.classList.toggle('selected',current?.id===m.id);const s=document.createElement('small');s.textContent=m.code+' · '+m.type;b.append(s);b.onclick=()=>select(m);l.append(b)}}
for(const f of [...new Set(catalog.map(x=>x.faction))]){const opt=document.createElement('option');opt.value=opt.textContent=f;$('faction').append(opt)}
$('faction').onchange=()=>{renderList();if(current&&$('faction').value!=='all'&&current.faction!==$('faction').value)select(catalog.find(m=>m.faction===$('faction').value))};
$('armed').onclick=()=>{if(current?.armed){armed=!armed;select(current,true)}};
$('views').onclick=e=>{if(e.target.dataset.view)setView(e.target.dataset.view)};$('reset').onclick=defaultView;
function zoom(f){dist=Math.max(base*.35,Math.min(base*3,dist*f));schedule()}
$('plus').onclick=()=>zoom(.83);$('minus').onclick=()=>zoom(1.2);
$('rotate').onclick=()=>{auto=!auto;$('rotate').setAttribute('aria-pressed',String(auto));if(auto){ortho=0;requestAnimationFrame(spin)}};let last=0;function spin(t){if(!auto){last=0;return}yaw+=(last?Math.min(t-last,60):0)*.00035;last=t;draw();requestAnimationFrame(spin)}
$('showRef').onclick=()=>{const open=$('ref').classList.toggle('open');$('showRef').setAttribute('aria-pressed',String(open));$('showRef').textContent=open?'Referentie verbergen':'Referentie tonen'};
let pointers=new Map();const distance=()=>{let [a,b]=[...pointers.values()];return a&&b?Math.hypot(a.x-b.x,a.y-b.y):0};
canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});auto=false;$('rotate').setAttribute('aria-pressed','false')});
canvas.addEventListener('pointermove',e=>{if(!pointers.has(e.pointerId))return;let p=pointers.get(e.pointerId),before=distance();pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===2){let after=distance();if(before&&after)zoom(before/after)}else{yaw-=(e.clientX-p.x)*.009;pitch=Math.max(-1.48,Math.min(1.56,pitch+(e.clientY-p.y)*.009));ortho=0;schedule()}});
for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>pointers.delete(e.pointerId));
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(e.deltaY*.0015))},{passive:false});
new ResizeObserver(schedule).observe(canvas);select(catalog[0]);
})();
