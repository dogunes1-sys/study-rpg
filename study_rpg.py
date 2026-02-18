from flask import Flask, request, redirect, render_template_string
import json, os, math, datetime

app = Flask(__name__)
FILE="save.json"

# ---------- DATA ----------
def load():
    if not os.path.exists(FILE):
        return {"xp":0,"streak":0,"last":None,"quests":[],"history":[]}
    return json.load(open(FILE))

def save(d):
    json.dump(d, open(FILE,"w"))

def level(xp):
    return int(math.sqrt(xp/50))

# ---------- HTML ----------
HTML="""
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;text-align:center;background:#111;color:#fff}
.card{background:#1e1e1e;padding:15px;margin:10px;border-radius:15px}
button{padding:10px 20px;border:none;border-radius:10px;background:#4caf50;color:white}
input{padding:8px;border-radius:8px;border:none}
</style>

<h1>🎮 Study RPG</h1>

<div class=card>
XP: {{xp}} <br>
Level: {{lvl}} <br>
Streak: {{streak}} 🔥
</div>

<div class=card>
<h3>⏱ Çalışma Ekle</h3>
<form action=/study method=post>
Dakika <input name=min>
<button>Kaydet</button>
</form>
</div>

<div class=card>
<h3>👹 Boss Battle (Deneme)</h3>
<form action=/boss method=post>
Net <input name=net>
<button>Savaşı Bitir</button>
</form>
</div>

<div class=card>
<h3>📜 Görev Ekle</h3>
<form action=/addquest method=post>
<input name=q>
<button>Ekle</button>
</form>

{% for q in quests %}
<p>{{q}} 
<a href="/done?q={{q}}">✔</a></p>
{% endfor %}
</div>

<div class=card>
<h3>🛒 Market</h3>
<a href="/buy?item=film">Film İzle (-50xp)</a><br>
<a href="/buy?item=game">Oyun (-100xp)</a><br>
<a href="/buy?item=dayoff">Tatıl (-200xp)</a>
</div>

<div class=card>
<h3>📊 Grafik</h3>
{{graph|safe}}
</div>
"""

# ---------- GRAPH ----------
def graph(data):
    bars=""
    for h in data[-7:]:
        bars+=f"<div style='background:#4caf50;margin:4px;height:20px;width:{h}px'></div>"
    return bars

# ---------- ROUTES ----------
@app.route("/")
def home():
    d=load()
    return render_template_string(
        HTML,
        xp=d["xp"],
        lvl=level(d["xp"]),
        streak=d["streak"],
        quests=d["quests"],
        graph=graph(d["history"])
    )

# study
@app.route("/study",methods=["POST"])
def study():
    d=load()
    m=int(request.form["min"])

    if m>=90: xp=60
    elif m>=50: xp=25
    elif m>=25: xp=10
    else: xp=2

    today=str(datetime.date.today())

    if d["last"]:
        diff=(datetime.date.today()-datetime.date.fromisoformat(d["last"])).days
        if diff==1: d["streak"]+=1
        elif diff>1: d["streak"]=1
    else:
        d["streak"]=1

    if d["streak"]==3: xp+=30
    if d["streak"]==7: xp+=100

    d["xp"]+=xp
    d["last"]=today
    d["history"].append(xp)

    save(d)
    return redirect("/")

# boss
@app.route("/boss",methods=["POST"])
def boss():
    d=load()
    net=int(request.form["net"])
    gain=net*5
    d["xp"]+=gain
    d["history"].append(gain)
    save(d)
    return redirect("/")

# add quest
@app.route("/addquest",methods=["POST"])
def addq():
    d=load()
    d["quests"].append(request.form["q"])
    save(d)
    return redirect("/")

# complete quest
@app.route("/done")
def done():
    d=load()
    q=request.args.get("q")
    if q in d["quests"]:
        d["quests"].remove(q)
        d["xp"]+=40
        d["history"].append(40)
    save(d)
    return redirect("/")

# shop
@app.route("/buy")
def buy():
    d=load()
    item=request.args.get("item")

    cost={"film":50,"game":100,"dayoff":200}
    if d["xp"]>=cost[item]:
        d["xp"]-=cost[item]

    save(d)
    return redirect("/")

app.run(host="0.0.0.0",port=5000)