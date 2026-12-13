import json
def cap(text,y=0.55,end=None,**k):
    k.setdefault("size",62)
    d=dict(type="caption",text=text,y=y)
    if end: d["end"]=end
    d.update(k); return d
def node(src,x,y,d,start,**k):
    e=dict(type="node",src="assets/"+src,x=x,y=y,d=d,start=start); e.update(k); return e
def card(src,y,start,end=None,w=0.86,**k):
    e=dict(type="card",src="assets/"+src,y=y,w=w,start=start)
    if end: e["end"]=end
    e.update(k); return e
def lst(y,start,items,**k):
    e=dict(type="list",y=y,start=start,items=[{"icon":"spark","text":t} for t in items],size=56); e.update(k); return e
def intro(n,name,logo,s,e,big_at,big_size=112):
    return dict(start=s,end=e,**{"in":"slide_up"},elements=[
        dict(type="title",small="Number 0%d"%n,big=name,big_at=big_at,y=0.10,big_size=big_size),
        node("github.png",0.5,0.93,360,s,id="g"),
        node(logo,0.5,0.55,170,s+0.05,parent="g")])
kids=[("om.png",0.18,0.17),("lo.png",0.82,0.17),("rm.png",0.14,0.36),("github.png",0.86,0.36),("vl.png",0.5,0.08)]
S=[]
S.append(dict(start=0,end=5.25,grid=True,grid_y=0.27,bgimg="assets/bg_glow.jpg",elements=
    [node("claude.png",0.5,0.27,230,0.0,id="hub")]+[node(f,x,y,125,0.55+i*0.2,parent="hub") for i,(f,x,y) in enumerate(kids)]+[
    cap("These *five free* [GitHub repos]",0.55,end=1.7),
    cap("turn *Claude Code* into a full [video editing studio]",0.55)]))
S.append(intro(1,"OpenMontage","om.png",5.25,7.0,6.11,big_size=104))
S.append(dict(start=7.0,end=13.4,**{"in":"slide_up"},elements=[
    card("c_om_repo.png",0.28,7.0,end=8.1),
    cap("Give it just [one idea]",0.53,end=8.1),
    card("v_om.mp4",0.27,8.15,aspect=0.5625,w=0.84),
    lst(0.52,8.27,["and it writes the *script*","makes the *visuals*","adds the *voiceover* and *music*","and *edits* it all together"])]))
S.append(intro(2,"Lemo Opuscar","lo.png",13.4,15.35,14.28,big_size=104))
S.append(dict(start=15.35,end=20.65,**{"in":"slide_up"},elements=[
    card("c_lo_hero.png",0.27,15.35,end=17.62),
    cap("It teaches *Claude* [ninety nine] different *film styles*",0.53,end=17.62),
    card("c_lo_style1.png",0.27,17.7,end=19.1),
    card("c_lo_style2.png",0.27,19.15),
    cap("from *whiteboard explainers* to *watercolor* and [cartoons]",0.53)]))
S.append(intro(3,"Remotion","rm.png",20.65,22.3,21.55))
S.append(dict(start=22.3,end=27.45,**{"in":"slide_up"},elements=[
    card("c_rm_repo.png",0.28,22.3,end=24.15),
    cap("*Claude* builds your [motion graphics] in code",0.53,end=24.15),
    card("c_rm_studio.png",0.27,24.25),
    lst(0.55,24.4,["like animated *text*","*charts*","and smooth *transitions*"])]))
S.append(intro(4,"Earshot","github.png",27.45,28.85,28.33))
S.append(dict(start=28.85,end=33.8,**{"in":"slide_up"},elements=[
    card("c_es_repo.png",0.28,28.85,end=30.15),
    cap("which gives *Claude* [ears]",0.53,end=30.15),
    card("c_es_sheet.png",0.27,30.25),
    cap("It *listens* to sound and creates the right *sound effects* for [every cut]",0.55)]))
S.append(intro(5,"VideoLingo","vl.png",33.8,35.75,34.82))
S.append(dict(start=35.75,end=43.35,**{"in":"slide_up"},elements=[
    card("c_vl_repo.png",0.28,35.75,end=39.3),
    cap("It [clones your voice]",0.53,end=36.7),
    cap("translates your video into other *languages* like *Spanish*",0.53,end=39.3),
    card("c_vl_readme.png",0.27,39.4),
    cap("and adds the *subtitles*",0.53,end=40.6),
    cap("so your videos can reach [every corner] of the world",0.53)]))
row=["om.png","lo.png","rm.png","github.png","vl.png"]
S.append(dict(start=43.35,end=49.6,**{"in":"blur_flash"},grid=True,grid_y=0.30,elements=
    [node(f,0.14+i*0.18,0.30,150,43.4+i*0.08) for i,f in enumerate(row)]+[
    cap("With these five, you go from a *single idea*",0.44,end=45.4),
    cap("to a *finished video* in [multiple languages]",0.44,end=47.65),
    cap("without ever opening an ^EDITOR^",0.44)]))
S.append(dict(start=49.6,end=52.2,**{"in":"blur_flash"},grid=True,grid_y=0.42,bgimg="assets/bg_glow.jpg",elements=[
    cap('Comment ^"STUDIO"^',0.14),
    node("claude.png",0.5,0.42,300,49.7,id="h2")]+[node(f,x,y+0.27,120,49.95+i*0.15,parent="h2") for i,(f,x,y) in enumerate([("om.png",0.16,0.07),("lo.png",0.84,0.07),("rm.png",0.2,0.26),("vl.png",0.8,0.26)])]+[
    cap("and I'll send you all *five links*",0.66)]))
S.append(dict(start=52.2,end=56.4,**{"in":"slide_up"},grid=True,grid_y=0.42,bgimg="assets/bg_glow.jpg",elements=[
    cap("make sure you _Follow_ *so10xai*",0.14),
    node("so10xai.png",0.5,0.40,400,52.25,chip=False),
    cap("the system only sends it to ^FOLLOWERS^",0.62)]))
spec=dict(fps=30,width=2160,height=3840,bg="#F2F2F2",watermark="so10xai.com",
  music=dict(bpm=136,drop=7.0,dropouts=[13.4,20.65,27.45,33.8],breakdown=[43.35,49.6],cta=49.6),
  sfx=[],scenes=S)
json.dump(spec,open('spec.json','w'),indent=1)
