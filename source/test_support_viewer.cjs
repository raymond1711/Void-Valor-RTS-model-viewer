const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..');let state={draws:0,texture:0,dist:0};
async function run(webgl){
  const events={},elements={};let context;
  const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(_,v)=>v,getAttribLocation:(_,v)=>v,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),createTexture:()=>({}),drawArrays:(a,b,c)=>{state.draws++;state.vertices=c;state.ranges??=[];state.ranges.push([b,c,state.turn])},texImage2D:()=>state.texture++,uniform1f:(k,v)=>{if(k==='distance')state.dist=v;if(k==='turn')state.turn=v;}},{get:(t,p)=>p in t?t[p]:typeof p==='string'&&p===p.toUpperCase()?p:()=>{}});
  function el(id){if(elements[id])return elements[id];return elements[id]={id,hidden:false,textContent:'',value:id==='faction'?'all':'',style:{},clientWidth:800,clientHeight:550,children:[],dataset:{},classList:{toggle:()=>true},setAttribute(){},addEventListener(e,cb){events[e]=cb},append(...a){this.children.push(...a)},replaceChildren(){this.children=[]},querySelectorAll(){return []},getContext:()=>webgl?gl:null};}
  let document={getElementById:el,querySelector:el,createElement:n=>({tagName:n,append(){},classList:{toggle(){}},dataset:{}}),head:{append(s){try{vm.runInContext(fs.readFileSync(path.join(root,s.src.split('?')[0]),'utf8'),context);s.onload()}catch(e){if(s.onerror)s.onerror(e);else throw e}}}};
  class ImageMock {set src(p){assert(fs.existsSync(path.join(root,p.split('?')[0])));this.onload()}}
  context=vm.createContext({document,window:{},Image:ImageMock,location:{search:'?model=vanguard-velocity-scout'},URLSearchParams,console,Uint8Array,DataView,Math,devicePixelRatio:1,atob:global.atob,requestAnimationFrame:fn=>setTimeout(fn,0),ResizeObserver:class{observe(){}},setTimeout});
  vm.runInContext(fs.readFileSync(path.join(root,'catalog.js'),'utf8'),context);
  vm.runInContext(fs.readFileSync(path.join(root,'viewer.js'),'utf8'),context);
  async function wait(){await new Promise(r=>setTimeout(r,60))}
  await wait();assert(el('modelTitle').textContent.includes('Scout'));assert(!el('armed').hidden);assert(el('grip').hidden);assert(!el('bend').hidden);assert(!el('rts').hidden);assert(el('turretTools').hidden);
  if(webgl){assert(state.vertices>100000);assert(state.texture>1)}else assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
  el('armed').onclick();await wait();assert(el('glb').href.includes('scout-armed.glb'));assert(!el('grip').hidden);assert(fs.existsSync(path.join(root,el('grip').href.split('?')[0])));assert(el('bend').hidden);
  const medic=el('models').children.find(x=>x.textContent==='Vanguard Field Medic');assert(medic);medic.onclick();await wait();assert(el('armed').textContent==='Medische tool tonen');
  el('armed').onclick();await wait();assert(el('glb').href.includes('medic-armed.glb'));assert(!el('grip').hidden);assert(fs.existsSync(path.join(root,el('grip').href.split('?')[0])));assert(el('armed').textContent==='Medische tool verbergen');
  for(const name of ['Velocity Scout energiepistool','Field Medic behandelapparaat','Vanguard Shock Trooper — vernieuwd']){
    const b=el('models').children.find(x=>x.textContent===name);assert(b);b.onclick();await wait();
    if(webgl)assert(state.vertices>1000);else assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
  }
  console.log('PASS',webgl?'WebGL control mock':'non-WebGL fallback');
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exit(1)});
