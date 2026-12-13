const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext();
for (const [n,u] of JSON.parse(process.argv[2])){const r=await ctx.request.get(u);fs.writeFileSync(n,await r.body());console.log(n,r.status());}
await b.close();})();
