const {chromium}=require('playwright');
const path=require('path');
const W=__dirname; const FPS=30;
const [start,end,step,out]=[+process.argv[2],+process.argv[3],+(process.argv[4]||1),process.argv[5]||'out'];
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1072,height:1920}});
 await p.goto('file://'+W+'/overlay.html'); await p.evaluate(()=>document.fonts.ready);
 require('fs').mkdirSync(W+'/'+out,{recursive:true});
 for(let i=start;i<=end;i+=step){
  const f=String(i).padStart(5,'0');
  await p.evaluate(async([src,t])=>{await loadFrame(src);setTime(t)},['file://'+W+'/frames/'+f+'.jpg',(i-1)/FPS]);
  await p.screenshot({path:`${W}/${out}/${f}.jpg`,type:'jpeg',quality:93});
 }
 await b.close();
})();
