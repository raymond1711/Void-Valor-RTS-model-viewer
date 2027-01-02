importScripts('refine.js?v=0.40.0');
const kinds=['armor','cloth','rubber','skin','armor-rough','cloth-rough','rubber-rough','skin-rough'];
onmessage=async({data:path})=>{try{
 const get=async url=>{let r=await fetch(url);if(!r.ok)throw Error('Bestand ontbreekt: '+url);return new Uint8Array(await r.arrayBuffer())};
 const [bytes,...maps]=await Promise.all([get('../'+path),...kinds.map(k=>get(k+'.png'))]);
 const result=VV_HIGH.glb(bytes,Object.fromEntries(kinds.map((k,i)=>[k,maps[i]])));
 postMessage(result,[result.bytes.buffer]);
}catch(e){postMessage({error:e.message})}};
