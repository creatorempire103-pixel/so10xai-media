const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({deviceScaleFactor:1});const p=await ctx.newPage();
for (const [name,url,size] of JSON.parse(process.argv[2])) {
 try{ const r=await ctx.request.get(url); const ct=r.headers()['content-type']; let body=await r.body();
  if(ct.includes('svg')){ await p.setContent(`<html><body style="margin:0;background:transparent"><img id=i src="data:image/svg+xml;base64,${body.toString('base64')}" style="width:${size}px;height:${size}px;object-fit:contain"></body></html>`); await p.waitForTimeout(300);
   await (await p.$('#i')).screenshot({path:name+'.png',omitBackground:true}); console.log('svg',name);}
  else {fs.writeFileSync(name+'.'+ct.split('/')[1],body);console.log(ct,name);}
 }catch(e){console.log('fail',name,String(e).slice(0,100));}}
await b.close();})();
