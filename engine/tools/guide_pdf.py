"""Build a SO10XAI ₹199 guide PDF from one JSON file.
usage: python3 guide_pdf.py guide.json [outdir]
guide.json = {"key":"KEY","title":"...","sub":"...","reel":"From the reel: “first line”","more":["KEY","STUDIO","TOOLS",...],
  "sections":[["steps","Heading",["text",...]], ["link","Label","https://..."], ["code","Label","command"],
              ["prompts","Heading",[["Label","prompt text"],...]], ["note","text"]]}
"""
import html, json, subprocess, os, sys
sys.path.insert(0, os.path.dirname(__file__))
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.getcwd(); os.makedirs(OUT, exist_ok=True)
GF = "file:///usr/share/fonts/truetype/google-fonts/"; IF = "file:///usr/share/fonts/opentype/inter/"
CSS = f"""
@font-face{{font-family:Pop;src:url({GF}Poppins-Bold.ttf);font-weight:700}}
@font-face{{font-family:Pop;src:url({GF}Poppins-Medium.ttf);font-weight:500}}
@font-face{{font-family:In;src:url({IF}Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:In;src:url({IF}Inter-SemiBold.otf);font-weight:600}}
@font-face{{font-family:In;src:url({IF}Inter-Bold.otf);font-weight:700}}
@font-face{{font-family:Mono;src:url(file:///usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf)}}
:root{{--red:#E61E28;--ink:#0C0C0E;--mut:#6B6B74;--line:#E7E7EA}}
@page{{size:180mm 225mm;margin:20mm 16mm 18mm}}
@page cover{{margin:0}}
*{{box-sizing:border-box}} body{{margin:0;font-family:In;color:var(--ink);font-size:10.5pt;line-height:1.5}}
.cover{{page:cover;width:180mm;height:225mm;background:var(--ink);color:#fff;position:relative;overflow:hidden;break-after:page;padding:18mm 16mm}}
.glow{{position:absolute;width:150mm;height:150mm;border-radius:50%;right:-55mm;top:-40mm;background:radial-gradient(circle,rgba(230,30,40,.55),rgba(230,30,40,0) 68%)}}
.mark{{font-family:Pop;font-weight:700;font-size:30pt;line-height:1;position:relative}} .mark sup{{color:var(--red);font-size:14pt;vertical-align:top;position:relative;top:-2pt;margin-left:1pt}}
.brand{{font-family:Pop;font-weight:500;letter-spacing:.25em;font-size:8pt;color:#bdbdc4;margin-top:3mm;position:relative}}
.kw{{display:inline-block;background:var(--red);color:#fff;font-family:Pop;font-weight:700;font-size:15pt;padding:2.2mm 6mm;border-radius:3mm;margin-top:52mm;position:relative;border:.6mm solid #fff;transform:rotate(-2deg)}}
.ctitle{{font-family:Pop;font-weight:700;font-size:27pt;line-height:1.12;margin:7mm 0 4mm;position:relative}}
.csub{{font-size:11.5pt;color:#c9c9cf;max-width:130mm;position:relative}}
.cfoot{{position:absolute;left:16mm;right:16mm;bottom:14mm;display:flex;justify-content:space-between;font-size:8.5pt;color:#9b9ba3;border-top:.3mm solid #2a2a2f;padding-top:4mm}}
.cfoot b{{color:#fff;font-weight:600}}
.hdr{{position:fixed;top:-12mm;left:0;right:0;display:flex;justify-content:space-between;font-family:Pop;font-weight:500;font-size:7.5pt;color:var(--mut);letter-spacing:.12em}}
.hdr span:first-child b{{color:var(--red)}}
.reel{{font-size:9pt;color:var(--mut);margin:0 0 5mm}}
h2{{font-family:Pop;font-weight:700;font-size:15pt;margin:7mm 0 3mm;break-after:avoid}} h2::before{{content:"";display:inline-block;width:3mm;height:3mm;background:var(--red);border-radius:.6mm;margin-right:2.5mm;vertical-align:middle;position:relative;top:-.6mm}}
ol.steps{{list-style:none;padding:0;margin:0;counter-reset:s}} ol.steps li{{counter-increment:s;position:relative;padding:1.6mm 0 1.6mm 10mm;border-bottom:.25mm solid var(--line);break-inside:avoid}}
ol.steps li::before{{content:counter(s);position:absolute;left:0;top:1.7mm;width:6.2mm;height:6.2mm;border-radius:50%;background:var(--ink);color:#fff;font-family:Pop;font-weight:700;font-size:8pt;display:flex;align-items:center;justify-content:center}}
.pr{{border:.3mm solid var(--line);border-left:1.4mm solid var(--red);border-radius:2.5mm;padding:3.5mm 4.5mm;margin:0 0 3.5mm;break-inside:avoid;background:#FAFAFB}}
.pr .lb{{font-family:Pop;font-weight:700;font-size:10.5pt;margin-bottom:1.2mm}} .pr .lb small{{font-family:In;font-weight:600;font-size:6.8pt;color:var(--red);letter-spacing:.14em;margin-left:2mm}}
.pr .tx{{font-size:10pt}}
.code{{background:var(--ink);color:#fff;border-radius:2.5mm;padding:4mm 5mm;margin:0 0 3.5mm;break-inside:avoid}} .code .lb{{font-size:7.5pt;color:#a9a9b0;letter-spacing:.12em;font-weight:600;margin-bottom:1.5mm;text-transform:uppercase}}
.code .v{{font-family:Mono;font-size:11pt;color:#fff;word-break:break-all}} .code .v.big{{font-size:22pt;color:#fff;letter-spacing:.08em}}
.lnk{{display:block;background:var(--red);color:#fff;text-decoration:none;border-radius:2.5mm;padding:4mm 5mm;margin:0 0 3.5mm;font-family:Pop;font-weight:700;font-size:11pt;break-inside:avoid}} .lnk span{{display:block;font-family:Mono;font-weight:400;font-size:8.5pt;opacity:.9;margin-top:1mm;word-break:break-all}}
.note{{font-size:8.8pt;color:var(--mut);background:#FFF3F3;border-radius:2.5mm;padding:3.5mm 4.5mm;margin:5mm 0 0;break-inside:avoid}}
.end{{break-inside:avoid;background:var(--ink);color:#fff;border-radius:4mm;padding:14mm 10mm;text-align:center;margin-top:10mm}}
.end .mark{{font-size:40pt}} .end .mark sup{{font-size:18pt}} .end h3{{font-family:Pop;font-weight:700;font-size:20pt;margin:8mm 0 2mm}} .end p{{color:#c9c9cf;margin:0 0 6mm}}
.end .h{{display:inline-block;background:var(--red);font-family:Pop;font-weight:700;font-size:14pt;padding:2.5mm 7mm;border-radius:20mm}}
.kws{{margin-top:8mm;font-size:8pt;color:#9b9ba3;letter-spacing:.1em}}
"""
def e(s): return html.escape(s)
def build(p):
    b = [f'<div class="cover"><div class="glow"></div><div class="mark">S<sup>10</sup></div><div class="brand">SO10XAI</div>'
         f'<div class="kw">{e(p["key"])}</div><div class="ctitle">{e(p["title"])}</div><div class="csub">{e(p["sub"])}</div>'
         f'<div class="cfoot"><span>Guide by <b>@so10xai</b></span><span>Grow 10X with AI</span></div></div>']
    b.append(f'<p class="reel">{e(p["reel"])}</p>')
    for s in p["sections"]:
        t = s[0]
        if t == "steps": b.append(f'<h2>{e(s[1])}</h2><ol class="steps">' + "".join(f"<li>{e(x)}</li>" for x in s[2]) + "</ol>")
        elif t == "prompts":
            b.append(f'<h2>{e(s[1])}</h2>')
            for lb, tx in s[2]: b.append(f'<div class="pr"><div class="lb">{e(lb)}<small>COPY-PASTE</small></div><div class="tx">{e(tx)}</div></div>')
        elif t == "code": b.append(f'<div class="code"><div class="lb">{e(s[1])}</div><div class="v{" big" if s[1]=="Promo code" else ""}">{e(s[2])}</div></div>')
        elif t == "link": b.append(f'<a class="lnk" href="{e(s[2])}">{e(s[1])} →<span>{e(s[2])}</span></a>')
        elif t == "note": b.append(f'<div class="note">{e(s[1])}</div>')
    keys = " · ".join(p.get("more", [p["key"]]))
    b.append(f'<div class="end"><div class="mark">S<sup>10</sup></div><h3>Want the next one?</h3><p>New AI shortcuts, tools and workflows every day.</p>'
             f'<span class="h">Follow @so10xai</span><div class="kws">MORE GUIDES: {e(keys)} · SO10XAI.COM</div></div>')
    return f'<!doctype html><html><head><meta charset="utf-8"><title>{e(p["key"])} · SO10XAI</title><style>{CSS}</style></head><body>' + "".join(b) + "</body></html>"
p = json.load(open(sys.argv[1]))
fn = f"{OUT}/{p['key']}.html"; open(fn, "w").write(build(p))
jobs = [dict(html=fn, pdf=f"{OUT}/SO10XAI-{p['key']}.pdf", png=f"{OUT}/cover-{p['key']}.png")]
json.dump(jobs, open(f"{OUT}/jobs.json", "w"))
js = """
const {chromium}=require('playwright');const jobs=require(process.argv[2]);
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:680,height:850},deviceScaleFactor:2});
for(const j of jobs){await pg.goto('file://'+j.html);await pg.waitForTimeout(150);
await pg.pdf({path:j.pdf,preferCSSPageSize:true,printBackground:true});}
await b.close();console.log('done',jobs[0].pdf)})();"""
open(f"{OUT}/r.js", "w").write(js)
subprocess.run(["node", f"{OUT}/r.js", f"{OUT}/jobs.json"], check=True)
