# Holt plans.json (Freigabelink aus OneDrive) und legt pro Ansicht <slug>/index.html + <slug>/plan.enc ab.
import json, os, re, shutil, sys, urllib.request
url = os.environ.get("PLAN_URL", "").strip()
if not url: sys.exit("Secret PLAN_URL fehlt")
if url.startswith("http") and "download=1" not in url: url += ("&" if "?" in url else "?") + "download=1"
raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
data = json.loads(raw.decode("utf-8-sig"))
sites = data.get("sites") or {}
if data.get("v") != 1 or not isinstance(sites, dict): sys.exit("plans.json ungueltig")
tpl = open("vorlage/index.html", encoding="utf-8").read()
for slug, enc in sites.items():
    if not re.fullmatch(r"[a-z0-9-]{3,60}", slug) or not isinstance(enc, dict) or enc.get("v") != 2: continue
    os.makedirs(slug, exist_ok=True)
    open(os.path.join(slug, ".kd"), "w").write("")
    p = os.path.join(slug, "index.html")
    if not os.path.exists(p) or open(p, encoding="utf-8").read() != tpl: open(p, "w", encoding="utf-8").write(tpl)
    p = os.path.join(slug, "plan.enc")
    try: alt = json.load(open(p)).get("h")
    except Exception: alt = None
    if alt != enc.get("h"): json.dump(enc, open(p, "w"))
for d in os.listdir("."):
    if os.path.isdir(d) and os.path.exists(os.path.join(d, ".kd")) and d not in sites: shutil.rmtree(d)
print("Ansichten:", ", ".join(sites))
