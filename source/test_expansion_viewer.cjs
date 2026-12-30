const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..');let state={draws:0,texture:0,dist:0};
async function run(webgl){
  const events={},elements={};let context;
  const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getUniformLocation:(_,v)=>v,getAttribLocation:(_,v)=>v,createShader:()=>({}),createProgram:()=>({}),createBuffer:()=>({}),createTexture:()=>({}),drawArrays:(a,b,c)=>{state.draws++;state.vertices=c;state.ranges??=[];state.ranges.push([b,c,state.turn,state.pivot,state.shift])},uniform3fv:(k,v)=>{if(k==='pivot')state.pivot=Array.from(v);if(k==='shift')state.shift=Array.from(v)},texImage2D:()=>state.texture++,uniform1f:(k,v)=>{if(k==='distance')state.dist=v;if(k==='turn')state.turn=v;}},{get:(t,p)=>p in t?t[p]:typeof p==='string'&&p===p.toUpperCase()?p:()=>{}});
  function el(id){if(elements[id])return elements[id];return elements[id]={id,hidden:false,textContent:'',value:id==='faction'?'all':'',style:{},clientWidth:800,clientHeight:550,children:[],dataset:{},classList:{toggle:()=>true},setAttribute(){},addEventListener(e,cb){events[e]=cb},append(...a){this.children.push(...a)},replaceChildren(){this.children=[]},querySelectorAll(){return []},getContext:()=>webgl?gl:null};}
  let document={getElementById:el,querySelector:el,createElement:n=>({tagName:n,append(){},setAttribute(){},classList:{toggle(){}},dataset:{}}),head:{append(s){try{vm.runInContext(fs.readFileSync(path.join(root,s.src.split('?')[0]),'utf8'),context);s.onload()}catch(e){if(s.onerror)s.onerror(e);else throw e}}}};
  class ImageMock {set src(p){assert(fs.existsSync(path.join(root,p.split('?')[0])));this.onload()}}
  context=vm.createContext({document,window:{},Image:ImageMock,location:{search:'?model=vanguard-mobile-resource-harvester'},URLSearchParams,console,Uint8Array,DataView,Math,devicePixelRatio:1,atob:global.atob,requestAnimationFrame:fn=>setTimeout(()=>fn(Date.now()),5),ResizeObserver:class{observe(){}},setTimeout});
  vm.runInContext(fs.readFileSync(path.join(root,'catalog.js'),'utf8'),context);
  vm.runInContext(fs.readFileSync(path.join(root,'viewer.js'),'utf8'),context);
  async function wait(){await new Promise(r=>setTimeout(r,60))}

  await wait();
  const names=['Mobile Resource Harvester','Resource Transport Drone','Combat Engineer','Skyguard','Thunderstrike Artillery','Phantom Marksman','Atlas Dropship','Forward Command Center','Mobile Command Center','Engineer Repair Tool','Marksman Energy Rifle'];
  for(const name of names){
    el('models').children.find(x=>x.textContent===name).onclick();await wait();
    assert(el('modelTitle').textContent.includes(name));
    if(webgl){
      const id=context.window.VV_CATALOG.find(x=>x.name===name).id;
      const m=context.window.VV_CATALOG.find(x=>x.name===name);
      if(m.articulation){
        const art=context.window.VV_ARTICULATIONS[id];assert(art&&art.groups.length);
        const buttons=el('artTools').children;assert(buttons.length>=2);
        for(const b of buttons.slice(0,-1)){b.onclick();await wait();b.onclick();}
        buttons.at(-1).onclick();await wait();
        assert(state.ranges.at(-1)[1]>0);
      }else if(m.armed){el('armed').onclick();await wait();assert(context.window.VV_MESHES[m.armed.id]);el('armed').onclick();await wait();el('bend').onclick();await wait();assert(context.window.VV_MESHES[m.bend.id]);}
    }else{
      assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));
      if(!el('armed').hidden){el('armed').onclick();assert(fs.existsSync(path.join(root,el('fallback').src.split('?')[0])));}
    }
  }
  console.log('PASS',webgl?'WebGL expansion controls':'non-WebGL expansion previews');
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exit(1)});
