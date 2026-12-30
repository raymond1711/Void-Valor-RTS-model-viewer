const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..');let state={draws:0,texture:0,dist:0};
async function run(webgl){
  const events={},elements={};let context;
  const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(_,v)=>v,getAttribLocation:(_,v)=>v,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),createTexture:()=>({}),drawArrays:(a,b,c)=>{state.draws++;state.vertices=c;state.ranges??=[];state.ranges.push([b,c,state.turn])},texImage2D:()=>state.texture++,uniform1f:(k,v)=>{if(k==='distance')state.dist=v;if(k==='turn')state.turn=v;}},{get:(t,p)=>p in t?t[p]:typeof p==='string'&&p===p.toUpperCase()?p:()=>{}});
  function el(id){if(elements[id])return elements[id];return elements[id]={id,hidden:false,textContent:'',value:id==='faction'?'all':'',style:{},clientWidth:800,clientHeight:550,children:[],dataset:{},classList:{toggle:()=>true},setAttribute(){},addEventListener(e,cb){events[e]=cb},append(...a){this.children.push(...a)},replaceChildren(){this.children=[]},querySelectorAll(){return []},getContext:()=>webgl?gl:null};}
  let document={getElementById:el,querySelector:el,createElement:n=>({tagName:n,append(){},classList:{toggle(){}},dataset:{}}),head:{append(s){try{vm.runInContext(fs.readFileSync(path.join(root,s.src.split('?')[0]),'utf8'),context);s.onload()}catch(e){if(s.onerror)s.onerror(e);else throw e}}}};
  class ImageMock {set src(p){assert(fs.existsSync(path.join(root,p.split('?')[0])));this.onload()}}
  context=vm.createContext({document,window:{},Image:ImageMock,location:{search:'?model=vanguard-attack-helicopter'},URLSearchParams,console,Uint8Array,DataView,Math,devicePixelRatio:1,atob:global.atob,requestAnimationFrame:fn=>setTimeout(()=>fn(Date.now()),5),ResizeObserver:class{observe(){}},setTimeout});
  vm.runInContext(fs.readFileSync(path.join(root,'catalog.js'),'utf8'),context);
  vm.runInContext(fs.readFileSync(path.join(root,'viewer.js'),'utf8'),context);
  async function wait(){await new Promise(r=>setTimeout(r,60))}
  await wait();assert(el('modelTitle').textContent.includes('Helicopter'));assert(!el('rotorTools').hidden);assert(!el('models').children.some(x=>x.textContent.includes('origineel')));assert(el('turretTools').hidden);
  if(webgl){
    assert(state.ranges.at(-3)[0]===0);
    assert(state.ranges.at(-2)[0]>0);assert(state.ranges.at(-1)[0]>state.ranges.at(-2)[0]);
    el('rotorAuto').onclick();await wait();
    assert(state.ranges.at(-2)[2]>0);assert(Math.abs(state.ranges.at(-1)[2]-state.ranges.at(-2)[2]*3)<.001);assert(state.ranges.at(-3)[2]===0);
    el('rotorReset').onclick();await wait();assert(state.ranges.at(-1)[2]===0);assert(state.ranges.at(-2)[2]===0);
  }else{
    el('rotorAuto').onclick();assert(el('fallback').src.includes('rotor.png'));assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
    el('rotorReset').onclick();assert(el('fallback').src.includes('preview.png'));
  }
  const b=el('models').children.find(x=>x.textContent==='Vanguard Battle Tank');b.onclick();await wait();assert(el('rotorTools').hidden);assert(!el('turretTools').hidden);
  console.log('PASS',webgl?'WebGL control mock':'non-WebGL fallback');
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exit(1)});
