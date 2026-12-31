const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..');let state={draws:0,texture:0,dist:0};
async function run(webgl){
  const events={},elements={};let context;
  const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(_,v)=>v,getAttribLocation:(_,v)=>v,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),createTexture:()=>({}),drawArrays:(a,b,c)=>{state.draws++;state.vertices=c;state.ranges??=[];state.ranges.push([b,c,state.turn,state.pivot,state.shift])},uniform3fv:(k,v)=>{if(k==='pivot')state.pivot=Array.from(v);if(k==='shift')state.shift=Array.from(v)},texImage2D:()=>state.texture++,uniform1f:(k,v)=>{if(k==='distance')state.dist=v;if(k==='turn')state.turn=v;}},{get:(t,p)=>p in t?t[p]:typeof p==='string'&&p===p.toUpperCase()?p:()=>{}});
  function el(id){if(elements[id])return elements[id];return elements[id]={id,hidden:false,textContent:'',value:id==='faction'?'all':'',style:{},clientWidth:800,clientHeight:550,children:[],dataset:{},classList:{toggle:()=>true},setAttribute(){},addEventListener(e,cb){events[e]=cb},append(...a){this.children.push(...a)},replaceChildren(){this.children=[]},querySelectorAll(){return []},getContext:()=>webgl?gl:null};}
  let document={getElementById:el,querySelector:el,createElement:n=>({tagName:n,append(){},setAttribute(){},classList:{toggle(){}},dataset:{}}),head:{append(s){try{vm.runInContext(fs.readFileSync(path.join(root,s.src.split('?')[0]),'utf8'),context);s.onload()}catch(e){if(s.onerror)s.onerror(e);else throw e}}}};
  class ImageMock {set src(p){assert(fs.existsSync(path.join(root,p.split('?')[0])));this.onload()}}
  context=vm.createContext({document,window:{},Image:ImageMock,location:{search:'?model=infantry-lineup'},URLSearchParams,console,Uint8Array,DataView,Math,devicePixelRatio:1,atob:global.atob,requestAnimationFrame:fn=>setTimeout(()=>fn(Date.now()),5),ResizeObserver:class{observe(){}},setTimeout});
  vm.runInContext(fs.readFileSync(path.join(root,'catalog.js'),'utf8'),context);
  vm.runInContext(fs.readFileSync(path.join(root,'viewer.js'),'utf8'),context);
  async function wait(){await new Promise(r=>setTimeout(r,60))}


  await new Promise(r=>setTimeout(r,400));
  assert(el('modelTitle').textContent.includes('infanterievergelijking'));
  assert(!el('lineupTools').hidden&&el('downloads').hidden);
  assert(el('lineupLegend').textContent.includes('Marksman'));
  if(webgl){
    assert(state.draws>0);
    assert(state.vertices>300000);
    const rts=state.dist;el('lineupClose').onclick();await wait();assert(state.dist<rts);
    el('lineupRTS').onclick();await wait();assert(Math.abs(state.dist-rts)<.001);
    el('lineupEquip').onclick();await new Promise(r=>setTimeout(r,400));assert(state.draws>0);assert(el('lineupEquip').textContent==='Met uitrusting');
  }else{
    assert(el('fallback').src.includes('armed-rts.png'));el('lineupClose').onclick();assert(el('fallback').src.includes('armed-close.png'));
    el('lineupEquip').onclick();assert(el('fallback').src.includes('unarmed-close.png'));
  }
  el('models').children.find(x=>x.textContent==='Vanguard Shock Trooper').onclick();await wait();
  assert(el('lineupTools').hidden&&!el('downloads').hidden);
  assert(el('modelTitle').textContent.includes('Shock Trooper'));
  console.log('PASS',webgl?'WebGL seven-model lineup, scale, gear, return':'static lineup modes and return');
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exit(1)});
