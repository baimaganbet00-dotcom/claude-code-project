const {chromium}=require('playwright'); const B=process.argv[2]; const [s,e]=[+process.argv[3],+process.argv[4]];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1072,height:1920}});
await p.goto('file://'+B+'/ba/ba.html');await p.evaluate(()=>document.fonts.ready);
require('fs').mkdirSync(B+'/ba/out',{recursive:true});
for(let i=s;i<=e;i++){const f=String(i).padStart(5,'0');
 await p.evaluate(([a,bb,t])=>setFrame(a,bb,t),['file://'+B+'/out/'+f+'.jpg','file://'+B+'/frames/'+f+'.jpg',(i-1)/30]);
 await p.screenshot({path:`${B}/ba/out/${f}.jpg`,type:'jpeg',quality:93});}
await b.close();})();
