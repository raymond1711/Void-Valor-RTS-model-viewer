const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..');let state={draws:0,texture:0,dist:0};
async function run(webgl){
  const events={},elements={};let context;
  const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(_,v)=>v,getAttribLocation:(_,v)=>v,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),createTexture:()=>({}),drawArrays:(a,b,c)=>{state.draws++;state.vertices=c;state.ranges??=[];state.ranges.push([b,c,state.turn,state.pivot,state.shift])},uniform3fv:(k,v)=>{if(k==='pivot')state.pivot=Array.from(v);if(k==='shift')state.shift=Array.from(v)},texImage2D:()=>state.texture++,uniform1f:(k,v)=>{if(k==='distance')state.dist=v;if(k==='turn')state.turn=v;}},{get:(t,p)=>p in t?t[p]:typeof p==='string'&&p===p.toUpperCase()?p:()=>{}});
  function el(id){if(elements[id])return elements[id];return elements[id]={id,hidden:false,textContent:'',value:id==='faction'?'all':'',style:{},clientWidth:800,clientHeight:550,children:[],dataset:{},classList:{toggle:()=>true},setAttribute(){},addEventListener(e,cb){events[e]=cb},append(...a){this.children.push(...a)},replaceChildren(){this.children=[]},querySelectorAll(){return []},getContext:()=>webgl?gl:null};}
  let document={getElementById:el,querySelector:el,createElement:n=>({tagName:n,append(){},classList:{toggle(){}},dataset:{}}),head:{append(s){try{vm.runInContext(fs.readFileSync(path.join(root,s.src.split('?')[0]),'utf8'),context);s.onload()}catch(e){if(s.onerror)s.onerror(e);else throw e}}}};
  class ImageMock {set src(p){assert(fs.existsSync(path.join(root,p.split('?')[0])));this.onload()}}
  context=vm.createContext({document,window:{},Image:ImageMock,location:{search:'?model=vanguard-apc-refined'},URLSearchParams,console,Uint8Array,DataView,Math,devicePixelRatio:1,atob:global.atob,requestAnimationFrame:fn=>setTimeout(()=>fn(Date.now()),5),ResizeObserver:class{observe(){}},setTimeout});
  vm.runInContext(fs.readFileSync(path.join(root,'catalog.js'),'utf8'),context);
  vm.runInContext(fs.readFileSync(path.join(root,'viewer.js'),'utf8'),context);
  async function wait(){await new Promise(r=>setTimeout(r,60))}
  await wait();assert(el('modelTitle').textContent.includes('APC'));assert(!el('driveTools').hidden);assert(!el('turretTools').hidden);
  if(webgl){
    const d=context.window.VV_DRIVES['vanguard-apc-refined'];assert(d.wheels.length===8);
    el('driveAuto').onclick();await wait();assert(state.ranges.at(-1)[2]<0);
    el('turretAngle').oninput({target:{value:'90'}});await wait();
    let r=state.ranges.slice(-10);assert(r[0][2]===0);assert(Math.abs(r[1][2]-Math.PI/2)<.00001);assert(r[9][2]<0);
    el('driveReset').onclick();await wait();assert(state.ranges.at(-1)[2]===0);assert(Math.abs(state.ranges.at(-9)[2]-Math.PI/2)<.00001);
  }else{
    el('driveAuto').onclick();assert(el('fallback').src.includes('drive.webp'));assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
    el('driveReset').onclick();assert(el('fallback').src.includes('preview.png'));
  }
  const b=el('models').children.find(x=>x.textContent==='Vanguard Battle Tank');b.onclick();await wait();assert(!el('driveTools').hidden);
  if(webgl){
    const d=context.window.VV_DRIVES['vanguard-tank-refined'];assert(d.wheels.length===16);assert(d.track.links>60);
    const n=2+16+2*d.track.links;
    const before=state.ranges.slice(-n).at(-1)[4];el('driveAuto').onclick();await wait();
    const after=state.ranges.slice(-n).at(-1)[4];assert(JSON.stringify(before)!==JSON.stringify(after));
    el('turretAngle').oninput({target:{value:'135'}});await wait();assert(Math.abs(state.ranges.slice(-n)[1][2]-Math.PI*0.75)<.00001);
    el('driveReset').onclick();await wait();assert.deepStrictEqual(state.ranges.slice(-n).at(-1)[4],before);
  }else{el('driveAuto').onclick();assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));assert(el('fallback').src.includes('drive.webp'));}
  const heli=el('models').children.find(x=>x.textContent==='Vanguard Attack Helicopter');heli.onclick();await wait();assert(el('driveTools').hidden);assert(!el('rotorTools').hidden);
  console.log('PASS',webgl?'WebGL control mock':'non-WebGL fallback');
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exit(1)});
