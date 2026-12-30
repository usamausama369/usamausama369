#!/usr/bin/env python3
"""Own reimplementation from GUIDE.md specs. No reference code copied/run."""
import json, math, os, random, html
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
CARDS = os.path.join(ROOT, "profile", "cards")
os.makedirs(CARDS, exist_ok=True)

CFG = {
 "username":"usamausama369","name":"USAMA",
 "role":"Freelancer · Digital Creator · Video Editor · AI Enthusiast",
 "location":"Pakistan","website":"https://usamaabid.live",
 "about":["Building free web tools at usamaabid.live",
          "Learning Python, AI/ML and data science",
          "Shipped 5 live tools: Citation Maker, SafeShot, RealTake, CleanText, InvoicePro",
          "BSc Computer Science · Digital Creator"],
 "stack":[("Languages",["Python","JavaScript","HTML","CSS","Kotlin"]),
          ("Tools",["Node.js","Git","GitHub","VS Code","Android Studio"]),
          ("Platforms",["Cloudflare","Make","n8n","CapCut"])],
 "projects":[
  ("Citation Maker Pro","https://cite.usamaabid.live","APA 7, MLA 9 & HEC citations from DOI/ISBN.","JavaScript",["APA 7","DOI","Urdu RTL"]),
  ("SafeShot Pro","https://safeshot.usamaabid.live","Blur sensitive details in screenshots before sharing.","JavaScript",["Privacy","Browser-only"]),
  ("RealTake","https://realtake.usamaabid.live","Free browser tool from the usamaabid.live toolkit.","JavaScript",["Free","No signup"]),
  ("CleanText Pro","https://cleantext.usamaabid.live","Clean and fix messy text instantly in your browser.","JavaScript",["Text","RTL"]),
  ("InvoicePro","https://invoicepro.usamaabid.live","Create clean invoices and export to PDF/PNG.","JavaScript",["Invoices","PDF"])],
 "links":[("Portfolio","https://usamaabid.live"),("LinkedIn","https://www.linkedin.com/in/usama-abid-32a630431"),
          ("Instagram","https://www.instagram.com/usamaabid369"),("Email","mailto:usama@usamaabid.live")],
}
PAL = {
 "dark":{"card":"#0d1117","border":"#30363d","text":"#e6edf3","sub":"#8b949e",
         "sq":["#161b22","#0e4429","#006d32","#26a641","#39d353"],
         "av":["#161b22","#0e4429","#006d32","#26a641","#39d353","#7ee787","#aff5b4"]},
 "light":{"card":"#ffffff","border":"#d0d7de","text":"#1f2328","sub":"#59636e",
          "sq":["#ebedf0","#9be9a8","#40c463","#30a14e","#216e39"],
          "av":["#ebedf0","#c6f0cd","#9be9a8","#40c463","#30a14e","#216e39","#0e4429"]},
}
FONT="ui-monospace,'JetBrains Mono',Consolas,monospace"
CSS="""<style>
.sq{animation:pop 12s infinite}.tx{animation:fade 12s infinite}
@keyframes pop{0%{opacity:0}8%,88%{opacity:1}100%{opacity:0}}
@keyframes fade{0%{opacity:0}10%,90%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.sq,.tx{animation:none;opacity:1}}
text{font-family:"""+FONT+"""}</style>"""

def esc(s): return html.escape(s,quote=True)
def svg(w,h,p,body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'{CSS}<rect width="{w}" height="{h}" rx="14" fill="{p["card"]}" stroke="{p["border"]}"/>'
            f'{body}</svg>')
def txt(x,y,s,size,fill,delay=0,weight=400,anchor="start"):
    return (f'<text class="tx" style="animation-delay:{delay}s" x="{x}" y="{y}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(s)}</text>')
def squares(x,y,cols,rows,cell,gap,levels,p,delay0=0):
    out=[]
    for r in range(rows):
        for c in range(cols):
            lv=levels[r][c]
            d=delay0+(c+r)*0.012
            out.append(f'<rect class="sq" style="animation-delay:{d:.2f}s" x="{x+c*(cell+gap)}" y="{y+r*(cell+gap)}" '
                       f'width="{cell}" height="{cell}" rx="2" fill="{p["sq"][lv]}"/>')
    return "".join(out)

# avatar grid: text JSON (pushable) preferred, photo fallback for local regen
GRID=os.path.join(ROOT,"profile","avatar-grid.json")
PHOTO=os.path.join(ROOT,"profile","avatar.jpg")
def avatar_levels():
    if os.path.exists(GRID):
        return json.load(open(GRID))["levels"]
    im=Image.open(PHOTO).convert("L")
    w,h=im.size; side=min(w,int(h*0.75))
    im=im.crop(((w-side)//2,0,(w+side)//2,side)).resize((40,40))
    px=list(im.getdata()); lo,hi=min(px),max(px)
    return [[0 if px[r*40+c]>205 else max(1,min(6,6-int((px[r*40+c]-lo)/max(1,hi-lo)*6))) for c in range(40)] for r in range(40)]
AV=avatar_levels()
PIXEL={"U":["10001","10001","10001","10001","10001","10001","01110"],
       "S":["01111","10000","10000","01110","00001","00001","11110"],
       "A":["01110","10001","10001","11111","10001","10001","10001"],
       "M":["10001","11011","10101","10101","10001","10001","10001"]}

def header(p,theme):
    body=[]
    cell,gap=8,1.6
    for r in range(40):
        for c in range(40):
            lv=AV[r][c]
            body.append(f'<rect class="sq" style="animation-delay:{(c+r)*0.008:.2f}s" x="{36+c*(cell+gap)}" y="{18+r*(cell+gap)}" width="{cell}" height="{cell}" rx="2" fill="{p["av"][lv]}"/>')
    x=470
    for ch in CFG["name"]:
        for r,row in enumerate(PIXEL[ch]):
            for c,b in enumerate(row):
                if b=="1":
                    body.append(f'<rect class="sq" style="animation-delay:{0.4+c*0.03+r*0.02:.2f}s" x="{x+c*22}" y="{80+r*22}" width="19" height="19" rx="4" fill="{p["sq"][4]}"/>')
        x+=6*22
    body.append(txt(470,292,"Freelancer · Digital Creator · Video Editor",25,p["text"],0.9,600))
    body.append(txt(470,330,"AI Enthusiast",25,p["text"],1.0,600))
    body.append(txt(470,368,f'📍 {CFG["location"]}   ·   {CFG["website"]}',22,p["sub"],1.1))
    body.append(txt(470,402,f'github.com/{CFG["username"]}',20,p["sq"][3],1.3))
    return svg(1280,420,p,"".join(body))

def about(p):
    body=[txt(48,58,"$ git log --oneline",26,p["sq"][3],0,700)]
    dates=["now","this week","shipped","background"]
    for i,(m,d) in enumerate(zip(CFG["about"],dates)):
        y=118+i*42
        body.append(f'<circle class="sq" style="animation-delay:{i*0.25}s" cx="70" cy="{y-8}" r="8" fill="{p["sq"][4]}"/>')
        if i<3: body.append(f'<line x1="70" y1="{y}" x2="70" y2="{y+34}" stroke="{p["sq"][2]}" stroke-width="3"/>')
        body.append(txt(100,y,m,23,p["text"],i*0.25))
        body.append(txt(1230,y,d,19,p["sub"],i*0.25,anchor="end"))
    return svg(1280,290,p,"".join(body))

def stack(p):
    body=[txt(48,56,"Tech Stack",28,p["text"],0,700)]
    y=86
    for title,items in CFG["stack"]:
        body.append(txt(48,y+34,title,20,p["sub"],0))
        x=230
        for i,it in enumerate(items):
            w=max(120,len(it)*15+36)
            body.append(f'<rect class="sq" style="animation-delay:{i*0.12}s" x="{x}" y="{y}" width="{w}" height="52" rx="10" fill="{p["sq"][1]}" stroke="{p["sq"][3]}"/>')
            body.append(txt(x+w/2,y+34,it,21,p["text"],i*0.12,600,anchor="middle"))
            x+=w+16
        y+=72
    return svg(1280,y+16,p,"".join(body))

DATA_PATH=os.path.join(ROOT,"profile","data","github.json")
REAL=json.load(open(DATA_PATH)) if os.path.exists(DATA_PATH) else None
SAMPLE=(REAL["stats"] if REAL else {"Commits":128,"PRs":12,"Issues":8,"Stars":24,"Repos":9})
LANGS=([tuple(x) for x in REAL["languages"]] if REAL and REAL.get("languages")
       else [("JavaScript",46),("Python",28),("HTML",14),("CSS",8),("Kotlin",4)])
BADGE="" if REAL else "Sample data"
def stats(p):
    body=[txt(36,52,"GitHub Stats",26,p["text"],0,700),
          txt(594,52,BADGE,16,p["sub"],0,anchor="end")]
    mx=max(SAMPLE.values())
    for i,(k,v) in enumerate(SAMPLE.items()):
        x=50+i*112; hgt=30+150*math.log10(v+1)/math.log10(mx+1)
        body.append(txt(x+34,300-hgt-14,str(v),24,p["text"],i*0.15,700,anchor="middle"))
        body.append(f'<rect class="sq" style="animation-delay:{i*0.15}s" x="{x}" y="{300-hgt}" width="68" height="{hgt}" rx="6" fill="{p["sq"][3]}"/>')
        body.append(txt(x+34,292,k,17,p["sub"],i*0.15,anchor="middle"))
    return svg(630,310,p,"".join(body))
def languages(p):
    body=[txt(36,52,"Languages",26,p["text"],0,700),
          txt(594,52,BADGE,16,p["sub"],0,anchor="end")]
    levels=[]; n=0
    flat=[]
    for li,(name,pct) in enumerate(LANGS): flat += [1+li%4]*pct
    flat=(flat+[0]*100)[:100]
    for r in range(10): levels.append(flat[r*10:(r+1)*10])
    body.append(squares(40,80,10,10,19,3,levels,p))
    for i,(name,pct) in enumerate(LANGS):
        y=104+i*40
        body.append(f'<rect x="310" y="{y-15}" width="16" height="16" rx="3" fill="{p["sq"][1+i%4]}"/>')
        body.append(txt(338,y,f"{name}  {pct}%",20,p["text"],i*0.12))
    return svg(630,310,p,"".join(body))

def streak(p):
    if REAL and REAL.get("calendar"):
        cal=REAL["calendar"]  # list of weeks, each 7 levels
        levels=[[cal[c][r] if c<len(cal) and r<len(cal[c]) else 0 for c in range(52)] for r in range(7)]
    else:
        rnd=random.Random(42)
        levels=[[rnd.choice([0,0,1,2,3,4]) for _ in range(52)] for _ in range(7)]
    body=[txt(48,54,"Contribution Streak",28,p["text"],0,700),
          txt(1232,54,BADGE,16,p["sub"],0,anchor="end"),
          squares(48,92,52,7,17,4,levels,p),
          txt(48,292,(f'Total {REAL["total_contributions"]}   ·   Current streak {REAL["current_streak"]} days   ·   Longest streak {REAL["longest_streak"]} days' if REAL else "Total (sample)   ·   Current streak (sample)   ·   Longest streak (sample)"),20,p["sub"],0.6)]
    return svg(1280,320,p,"".join(body))

def projects_head(p):
    return svg(1280,84,p,txt(48,55,"Featured Projects — live & free",30,p["text"],0,700))
def project(p,pr):
    name,url,desc,lang,tags=pr
    body=[txt(36,58,name,27,p["sq"][3],0,700),
          txt(36,98,desc,19,p["text"],0.15),
          txt(36,150,f"● {lang}    "+"  ".join("#"+t for t in tags),18,p["sub"],0.3),
          txt(36,182,url.replace("https://",""),17,p["sub"],0.4)]
    return svg(630,205,p,"".join(body))
def links(p):
    body=[]
    for i,(label,url) in enumerate(CFG["links"]):
        x=16+i*316
        body.append(f'<rect class="sq" style="animation-delay:{i*0.15}s" x="{x}" y="14" width="296" height="74" rx="12" fill="{p["sq"][1]}" stroke="{p["sq"][3]}"/>')
        body.append(txt(x+148,60,label,24,p["text"],i*0.15,700,anchor="middle"))
    return svg(1280,102,p,"".join(body))
def footer(p):
    lv=[[4]*40]
    body=[txt(48,58,"$ git push origin main",25,p["sq"][3],0,700),
          squares(48,92,40,1,17,4,lv,p,0.3),
          txt(48,140,"Everything up-to-date ✓",21,p["sub"],1.0)]
    return svg(1280,165,p,"".join(body))

BUILDERS=[("header",header),("about",lambda p,t=None:about(p)),("stack",lambda p,t=None:stack(p)),
          ("stats",lambda p,t=None:stats(p)),("languages",lambda p,t=None:languages(p)),
          ("streak",lambda p,t=None:streak(p)),("projects-head",lambda p,t=None:projects_head(p)),
          ("links",lambda p,t=None:links(p)),("footer",lambda p,t=None:footer(p))]
for theme,p in PAL.items():
    for name,fn in BUILDERS:
        s=fn(p,theme) if name=="header" else fn(p)
        open(os.path.join(CARDS,f"{name}-{theme}.svg"),"w").write(s)
    for i,pr in enumerate(CFG["projects"]):
        open(os.path.join(CARDS,f"project-{i+1}-{theme}.svg"),"w").write(project(p,pr))

def pic(name,width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="profile/cards/{name}-dark.svg">'
            f'<img width="{width}" src="profile/cards/{name}-light.svg" alt="{name}"></picture>')
readme=["<!-- Generated by render.py. Stats update daily via GitHub Actions. -->"]
for n in ["header","about","stack"]: readme.append(pic(n))
readme.append(pic("stats","49%")+" "+pic("languages","49%"))
readme.append(pic("streak")); readme.append(pic("projects-head"))
for i,pr in enumerate(CFG["projects"]):
    readme.append(f'<a href="{pr[1]}">{pic(f"project-{i+1}","49%")}</a>')
readme.append(pic("links")); readme.append(pic("footer"))
readme.append(f'<sub>Usama Abid — Freelancer · Digital Creator · Video Editor · AI Enthusiast, Pakistan. '
              f'Free tools: <a href="https://usamaabid.live">usamaabid.live</a> · '
              + " · ".join(f'<a href="{p[1]}">{p[0]}</a>' for p in CFG["projects"]) + "</sub>")
open(os.path.join(ROOT,"README.md"),"w").write("\n\n".join(readme)+"\n")
json.dump(CFG,open(os.path.join(ROOT,"profile","config.json"),"w"),indent=1,ensure_ascii=False)
print("cards:",len(os.listdir(CARDS)))
