const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1280,height:900},deviceScaleFactor:2,locale:'en-US'});const p=await ctx.newPage();
for (const [n,u] of JSON.parse(process.argv[2])){
 await p.goto(u,{waitUntil:'domcontentloaded',timeout:60000}); await p.waitForTimeout(6000);
 const items=await p.$$eval('article.markdown-body img, article.markdown-body video',els=>els.map(e=>({tag:e.tagName,src:e.currentSrc||e.src||(e.querySelector('source')||{}).src,w:e.naturalWidth||e.videoWidth||e.clientWidth,h:e.naturalHeight||e.videoHeight||e.clientHeight,alt:e.alt||''})));
 let k=0;
 for (const it of items){ if(!it.src) continue; if(it.tag==='IMG' && (it.w<300||it.h<120)) continue;
   try{const r=await ctx.request.get(it.src,{timeout:60000}); const ct=r.headers()['content-type']||''; const ext=ct.includes('mp4')||it.tag==='VIDEO'?'mp4':ct.includes('gif')?'gif':ct.includes('png')?'png':ct.includes('svg')?'svg':ct.includes('webp')?'webp':'jpg';
   const body=await r.body(); if(body.length<5000) continue; fs.writeFileSync(`m_${n}_${k}.${ext}`,body); console.log(n,k,it.tag,it.w,it.h,ext,body.length,it.alt.slice(0,40)); k++; if(k>=6)break;}catch(e){console.log('fail',n,String(e).slice(0,80));}
 }
}
await b.close();})();
