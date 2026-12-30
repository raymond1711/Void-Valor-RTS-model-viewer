const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..');let state={draws:0,texture:0,dist:0};
async function run(webgl){
  const events={},elements={};let context;
  const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(_,v)=>v,getAttribLocation:(_,v)=>v,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),createTexture:()=>({}),drawArrays:(a,b,c)=>{state.draws++;state.vertices=c},texImage2D:()=>state.texture++,uniform1f:(k,v)=>{if(k==='distance')state.dist=v;}},{get:(t,p)=>p in t?t[p]:typeof p==='string'&&p===p.toUpperCase()?p:()=>{}});
  function el(id){if(elements[id])return elements[id];return elements[id]={id,hidden:false,textContent:'',value:id==='faction'?'all':'',style:{},clientWidth:800,clientHeight:550,children:[],dataset:{},classList:{toggle:()=>true},setAttribute(){},addEventListener(e,cb){events[e]=cb},append(...a){this.children.push(...a)},replaceChildren(){this.children=[]},querySelectorAll(){return []},getContext:()=>webgl?gl:null};}
  let document={getElementById:el,querySelector:el,createElement:n=>({tagName:n,append(){},classList:{toggle(){}},dataset:{}}),head:{append(s){try{vm.runInContext(fs.readFileSync(path.join(root,s.src.split('?')[0]),'utf8'),context);s.onload()}catch(e){if(s.onerror)s.onerror(e);else throw e}}}};
  class ImageMock {set src(p){assert(fs.existsSync(path.join(root,p.split('?')[0])));this.onload()}}
  context=vm.createContext({document,window:{},Image:ImageMock,location:{search:'?model=vanguard-shock-trooper-refined'},URLSearchParams,console,Uint8Array,DataView,Math,devicePixelRatio:1,atob:global.atob,requestAnimationFrame:fn=>setTimeout(fn,0),ResizeObserver:class{observe(){}},setTimeout});
  vm.runInContext(fs.readFileSync(path.join(root,'catalog.js'),'utf8'),context);
  vm.runInContext(fs.readFileSync(path.join(root,'viewer.js'),'utf8'),context);
  async function wait(){await new Promise(r=>setTimeout(r,60))}
  await wait();assert(el('modelTitle').textContent.includes('vernieuwd'));assert(!el('bend').hidden);
  if(webgl){assert(state.vertices>80000);assert(state.texture>1)}
  else assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
  el('bend').onclick();await wait();assert(!el('bend').hidden);
  if(webgl)assert(state.vertices>80000);else assert(el('fallback').src.includes('bend.png'));
  el('bend').onclick();await wait();
  el('armed').onclick();await wait();assert(el('bend').hidden);assert(el('glb').href.includes('refined-armed'));
  el('views').onclick({target:{dataset:{view:'rts'}}});await wait();
  if(webgl)assert(Math.abs(state.dist-1.05*44/.87)<0.001);else assert(el('fallback').src.includes('rts.png'));
  el('compare').onclick();await wait();assert(!el('modelTitle').textContent.includes('vernieuwd'));assert(el('glb').href.includes('trooper-armed.glb'));
  if(!webgl)assert(el('fallback').src.includes('armed-compare-rts.png'));
  for(const name of ['Vanguard APC — origineel','Vanguard Battle Tank — origineel','Frontline Enforcer — vrouw — origineel','Shock Trooper energiewapen']){
    const b=el('models').children.find(x=>x.textContent===name);assert(b);b.onclick();await wait();assert(el('modelTitle').textContent.includes(name));
    if(webgl)assert(state.vertices>1000);else assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
  }
  console.log('PASS',webgl?'WebGL control mock':'non-WebGL fallback');
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exit(1)});
