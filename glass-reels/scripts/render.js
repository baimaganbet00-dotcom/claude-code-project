// Render overlay.html over every background frame. Usage:
//   node render.js <workdir> <startFrame> <endFrame> [outDir=out] [fps=30]
// <workdir> must contain overlay.html and frames/00001.jpg ...; overlay.html exposes loadFrame(src) and setTime(t).
const {chromium}=require('playwright'); const fs=require('fs');
const [W,start,end,out='out',fps='30']=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5],process.argv[6]];
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1072,height:1920}});
 await p.goto('file://'+W+'/overlay.html'); await p.evaluate(()=>document.fonts.ready);
 fs.mkdirSync(W+'/'+out,{recursive:true});
 for(let i=start;i<=end;i++){
  const f=String(i).padStart(5,'0');
  await p.evaluate(async([src,t])=>{await loadFrame(src);setTime(t)},['file://'+W+'/frames/'+f+'.jpg',(i-1)/+fps]);
  await p.screenshot({path:`${W}/${out}/${f}.jpg`,type:'jpeg',quality:93});
 }
 await b.close();
})();
