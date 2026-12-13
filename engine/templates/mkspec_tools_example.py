import json
def cap(text,y=0.55,end=None,**k):
    k.setdefault("size",62)
    d=dict(type="caption",text=text,y=y); 
    if end: d["end"]=end
    d.update(k); return d
def node(src,x,y,d,start,**k):
    e=dict(type="node",src="assets/"+src,x=x,y=y,d=d,start=start); e.update(k); return e
def card(src,y,start,end=None,w=0.86,**k):
    e=dict(type="card",src="assets/"+src,y=y,w=w,start=start); 
    if end: e["end"]=end
    e.update(k); return e
def intro(n,name,logo,s,e,big_at,big_size=112):
    return dict(start=s,end=e,**{"in":"slide_up"},elements=[
        dict(type="title",small="Number 0%d"%n,big=name,big_at=big_at,y=0.10,big_size=big_size),
        node("google.png",0.5,0.93,360,s,id="g"),
        node(logo,0.5,0.55,170,s+0.05,parent="g")])
kids=[("pomelli.png",0.18,0.17),("stitch.png",0.82,0.17),("notebook.png",0.14,0.36),("antigravity.png",0.86,0.36),("aistudio.png",0.5,0.08)]
hook=[node("google.png",0.5,0.27,230,0.0,id="hub")]+[node(f,x,y,125,1.0+i*0.2,parent="hub") for i,(f,x,y) in enumerate(kids)]
S=[]
S.append(dict(start=0,end=3.75,grid=True,grid_y=0.27,bgimg="assets/bg_glow.jpg",elements=hook+[
    cap("*Google* just dropped [five AI tools]",0.55,end=1.8),
    cap("that are completely ^FREE^",0.55)]))
S.append(dict(start=3.75,end=7.0,elements=[
    dict(type="title",small="Paid apps you use",big="$0 / month",big_at=5.71,y=0.17,big_size=150),
    cap("and they can *replace* apps you're paying for",0.48,end=5.45),
    cap("every [single month]",0.48)]))
S.append(intro(1,"Pomelli","pomelli.png",7.0,8.4,7.79))
S.append(dict(start=8.4,end=13.55,**{"in":"slide_up"},elements=[
    card("c_pomelli.png",0.28,8.4),
    cap("Give it just your [website link]",0.53,end=9.6),
    cap("and it *studies* your *brand*",0.53,end=10.75),
    cap("then creates full *social media campaigns* for you",0.53)]))
S.append(intro(2,"Stitch","stitch.png",13.55,15.0,14.45))
S.append(dict(start=15.0,end=21.8,**{"in":"slide_up"},elements=[
    card("c_stitch_ui.png",0.28,15.0,end=18.45),
    cap("Type a *normal prompt*",0.53,end=15.85),
    cap("and it turns it into beautiful modern [UI designs]",0.53,end=18.45),
    card("c_stitch_designs.png",0.27,18.55,w=0.80),
    cap("for your *apps* and *websites*",0.53),
    dict(type="list",y=0.60,start=20.0,items=[{"icon":"check","text":"with the *code* ready to export"}])]))
S.append(intro(3,"Gemini Notebook","notebook.png",21.8,23.6,22.64,big_size=100))
S.append(dict(start=23.6,end=30.75,**{"in":"slide_up"},elements=[
    card("c_notebook_hero.png",0.28,23.6,end=27.05),
    cap("the new *NotebookLM*",0.53,end=24.9),
    cap("Drop in your *PDFs*, notes or videos",0.53,end=27.05),
    card("c_notebook_mindmap.png",0.25,27.15,w=0.84),
    cap("and it turns them into",0.48,end=30.75),
    dict(type="list",y=0.55,start=28.0,items=[{"icon":"spark","text":"summaries"},{"icon":"spark","text":"mind maps"},{"icon":"spark","text":"and even *slide decks*"}])]))
S.append(intro(4,"Antigravity","antigravity.png",30.75,32.45,31.64))
S.append(dict(start=32.45,end=39.2,**{"in":"slide_up"},elements=[
    card("c_antigravity.png",0.28,32.45,end=34.4),
    cap("Google's own *AI coding* platform",0.53,end=34.4),
    node("claude.png",0.32,0.27,230,35.3,end=36.3),
    node("cursor.png",0.68,0.27,230,35.95,end=36.3),
    cap("It works just like [Claude Code] and *Cursor*",0.53,end=36.3),
    card("c_agpricing.png",0.28,36.4),
    cap("the plan for individuals is ^ZERO DOLLARS^",0.53)]))
S.append(intro(5,"Google AI Studio","aistudio.png",39.2,41.45,40.17,big_size=100))
S.append(dict(start=41.45,end=45.95,**{"in":"slide_up"},elements=[
    card("c_aistudio.png",0.28,41.45),
    cap("Try every new *Gemini* model for [free]",0.53,end=43.4),
    cap("and turn *one prompt* into a working app",0.53)]))
row=["pomelli.png","stitch.png","notebook.png","antigravity.png","aistudio.png"]
S.append(dict(start=45.95,end=48.2,**{"in":"blur_flash"},grid=True,grid_y=0.30,elements=
    [node(f,0.14+i*0.18,0.30,150,45.95+i*0.07) for i,f in enumerate(row)]+[
    cap("^Five tools^",0.42),cap("*Zero* subscriptions",0.50)]))
S.append(dict(start=48.2,end=50.85,**{"in":"blur_flash"},grid=True,grid_y=0.42,bgimg="assets/bg_glow.jpg",elements=[
    cap('Comment ^"TOOLS"^',0.14),
    node("google.png",0.5,0.42,300,48.3,id="h2")]+[node(f,x,y+0.27,120,48.6+i*0.15,parent="h2") for i,(f,x,y) in enumerate([("pomelli.png",0.16,0.07),("stitch.png",0.84,0.07),("notebook.png",0.2,0.26),("antigravity.png",0.8,0.26)])]+[
    cap("and I'll send you all the *links* directly",0.66)]))
S.append(dict(start=50.85,end=55.3,**{"in":"slide_up"},grid=True,grid_y=0.42,bgimg="assets/bg_glow.jpg",elements=[
    cap("make sure you _Follow_ *so10xai*",0.14),
    node("so10xai.png",0.5,0.40,400,50.9,chip=False),
    cap("the system only sends it to ^FOLLOWERS^",0.62)]))
spec=dict(fps=30,width=2160,height=3840,bg="#F2F2F2",watermark="so10xai.com",
  music=dict(bpm=136,drop=8.4,dropouts=[13.55,21.8,30.75,39.2],breakdown=[45.95,48.2],cta=48.2),
  sfx=[],scenes=S)
json.dump(spec,open('spec.json','w'),indent=1)
