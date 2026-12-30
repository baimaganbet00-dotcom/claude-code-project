const {chromium}=require('playwright'); const D=process.argv[2]; const [s,e]=[+process.argv[3],+process.argv[4]]; const out=process.argv[5]||'out16';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+D+'/anim16.html');await p.evaluate(()=>document.fonts.ready);require('fs').mkdirSync(D+'/'+out,{recursive:true});
for(let i=s;i<=e;i++){await p.evaluate(t=>setTime(t),(i-1)/60*3);await p.screenshot({path:`${D}/${out}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:94});}
await b.close();})();
