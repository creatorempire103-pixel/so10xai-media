const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:1280,height:800},deviceScaleFactor:2,locale:'en-US'});const p=await ctx.newPage();
for (const [name,url,wait] of JSON.parse(process.argv[2])) {
  try{ await p.goto(url,{waitUntil:'domcontentloaded',timeout:45000}); await p.waitForTimeout(wait||6000);
       for (const t of ['OK, got it','Accept all','Got it']) { try{ await p.getByText(t,{exact:true}).first().click({timeout:800}); }catch(e){} }
       await p.waitForTimeout(800);
       await p.screenshot({path:name+'.png'}); await p.screenshot({path:name+'_full.png',fullPage:true}); console.log('ok',name,p.url());}catch(e){console.log('fail',name,String(e).slice(0,120));}
}
await b.close();})();
