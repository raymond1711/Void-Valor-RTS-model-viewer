const fs=require('fs'),path=require('path'),m=require('./refine.js'),zlib=require('zlib');
const maps=Object.fromEntries(fs.readdirSync(__dirname).filter(x=>x.endsWith('.png')).map(x=>[x.slice(0,-4),fs.readFileSync(path.join(__dirname,x))]));
const list=JSON.parse(fs.readFileSync(process.argv[2]||'/tmp/vanguard-list.json'));
const out=process.argv[3]||'/tmp/vanguard-hp';fs.mkdirSync(out,{recursive:true});
for(let file of list){let result=m.glb(fs.readFileSync(file),maps);let b=Buffer.from(result.bytes);let j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));if(j.buffers[0].byteLength!==b.length-28-b.readUInt32LE(12))throw Error(file);fs.writeFileSync(path.join(out,path.basename(file).replace('.glb','-highpoly.glb')),b);console.log(file,result.originalTriangles,result.triangles,b.length,j.animations?.length||0)}
