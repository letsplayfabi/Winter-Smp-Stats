"""Startet einen exaroton-Server (wird vom Workflow „Server starten“ aufgerufen, ausgelöst im Admin-Panel)."""
import json, os, re, sys, urllib.error, urllib.request

key = sys.argv[1] if len(sys.argv) > 1 else ""
if not re.fullmatch(r"[a-z0-9_-]{1,32}", key):
    sys.exit("Ungültiger Server-Schlüssel")
servers = json.load(open("servers.json"))
sv = next((s for s in servers if s["key"] == key), None)
if not sv:
    sys.exit(f"Server „{key}“ steht nicht in servers.json")
sid = os.environ.get(sv["env"], "").strip()
h = {"Authorization": f"Bearer {os.environ['EXAROTON_TOKEN'].strip()}", "User-Agent": "mc-stats-site/1.0", "Content-Type": "application/json"}
api = f"https://api.exaroton.com/v1/servers/{sid}"
info = json.loads(urllib.request.urlopen(urllib.request.Request(api, headers=h), timeout=30).read())["data"]
names = {0: "aus", 1: "online", 2: "startet", 3: "stoppt", 4: "startet neu", 5: "speichert", 6: "lädt", 7: "abgestürzt", 8: "wartet", 10: "bereitet vor"}
print(f"{sv['name']}: Status vorher = {names.get(info.get('status'), info.get('status'))}")
if info.get("status") != 0:
    print("Server ist nicht aus – nichts zu tun.")
    sys.exit(0)
for method in ("POST", "GET"):
    try:
        r = urllib.request.urlopen(urllib.request.Request(api + "/start/", data=b"{}" if method == "POST" else None, headers=h, method=method), timeout=30)
        print("Start angefordert:", r.read().decode()[:200])
        break
    except urllib.error.HTTPError as e:
        print(f"{method} /start/ → HTTP {e.code}: {e.read().decode(errors='replace')[:200]}")
else:
    sys.exit("Start fehlgeschlagen")
