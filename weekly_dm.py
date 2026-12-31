#!/usr/bin/env python3
"""📬 Persönlicher Wochenbericht als Discord-Privatnachricht (mit Bild), montags ab 9 Uhr (Wiener Zeit), einmal pro Woche.

Wer ihn haben will, verbindet sich im Spiel mit /discord <Discord-Nutzer-ID> (abmelden: /discord aus).
Braucht das GitHub-Secret DISCORD_BOT_TOKEN (derselbe Bot wie für die Galerie). Der Bot muss mit dem Spieler auf einem Discord-Server sein.
Test: python weekly_dm.py --test   → schickt allen Verbundenen sofort ihren Bericht (ohne ihn als „verschickt“ zu merken).
"""
import io, json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

D = Path("docs")
STATE = D / "data" / "dm_state.json"
TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
API = "https://discord.com/api/v10"


def jl(p, d):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return d


def vnow():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Vienna"))
    except Exception:
        return datetime.now(timezone(timedelta(hours=1)))


def api(method, path, body=None, headers=None):
    h = {"Authorization": "Bot " + TOKEN, "User-Agent": "mc-stats-site (https://github.com, 1.0)"}
    data = None
    if isinstance(body, (bytes, bytearray)):
        data = bytes(body)
    elif body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(API + path, data=data, headers=h, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=30).read() or b"{}")


def send_dm(uid, text, png):
    ch = api("POST", "/users/@me/channels", {"recipient_id": uid})["id"]
    b = "----dm" + os.urandom(8).hex()
    payload = {"content": text, "attachments": [{"id": 0, "filename": "woche.png"}], "allowed_mentions": {"parse": []}}
    body = (f'--{b}\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'.encode()
            + json.dumps(payload).encode()
            + f'\r\n--{b}\r\nContent-Disposition: form-data; name="files[0]"; filename="woche.png"\r\nContent-Type: image/png\r\n\r\n'.encode()
            + png + f"\r\n--{b}--\r\n".encode())
    api("POST", f"/channels/{ch}/messages", body, {"Content-Type": f"multipart/form-data; boundary={b}"})


def week_range(today):
    """Letzte abgeschlossene Woche (Montag–Sonntag)."""
    mon = today - timedelta(days=today.weekday() + 7)
    return mon, mon + timedelta(days=6)


def delta(snaps, u, mon, sun):
    days = sorted(snaps)
    before = [d for d in days if d < mon.isoformat()]
    inside = [d for d in days if mon.isoformat() <= d <= sun.isoformat()]
    if not inside:
        return None
    a = snaps[before[-1]].get(u) if before else None
    b = snaps[inside[-1]].get(u)
    if not b:
        return None
    a = a or {k: 0 for k in b}
    return {k: max(0, (b.get(k) or 0) - (a.get(k) or 0)) for k in b if isinstance(b.get(k), (int, float))}


def report(u, today, servers, ov):
    """Alle Zahlen für einen Spieler: dict oder None (war nicht online)."""
    mon, sun = week_range(today)
    prev_mon = mon - timedelta(days=7)
    best = None
    for sv in servers:
        st = jl(D / "data" / sv["key"] / "stats.json", {})
        p = next((x for x in st.get("players", []) if x["uuid"] == u), None)
        if p and (not best or p.get("minutes", 0) > best[0].get("minutes", 0)):
            best = (p, sv, st)
    if not best:
        return None
    p, sv, st = best
    snaps = jl(D / "data" / sv["key"] / "snapshots.json", {})
    w = delta(snaps, u, mon, sun)
    if not w or not w.get("minutes"):
        return None
    w0 = delta(snaps, u, prev_mon, prev_mon + timedelta(days=6)) or {}
    all_w = {x["uuid"]: (delta(snaps, x["uuid"], mon, sun) or {}).get("minutes", 0) for x in st.get("players", [])}
    rank = 1 + sum(1 for v in all_w.values() if v > w["minutes"])
    qd = 0
    for s2 in servers:
        q = jl(D / "data" / s2["key"] / "quests.json", {})
        for d, done in (q.get("hist") or {}).items():
            if mon.isoformat() <= d <= sun.isoformat():
                qd += sum(1 for f in (done.get(u) or []) if f)
    boss = None
    for h in jl(D / "data" / sv["key"] / "boss.json", {}).get("history") or []:
        if h.get("week") == f"{mon.isocalendar()[0]}-W{mon.isocalendar()[1]:02d}":
            rk = sorted((h.get("dmg") or {}).items(), key=lambda x: -x[1])
            pl = next((i + 1 for i, (x, _v) in enumerate(rk) if x == u), None)
            boss = {"name": h.get("name", "Boss"), "dmg": (h.get("dmg") or {}).get(u, 0), "place": pl, "won": bool(h.get("defeated"))}
    pts = sum(e["p"] for e in (jl(D / "data" / "points.json", {}).get("earned") or {}).values()
              if e.get("u") == u and mon.isoformat() <= str(e.get("t", ""))[:10] <= (sun + timedelta(days=1)).isoformat())
    se = jl(D / "data" / "season.json", {})
    sxp = (se.get("xp") or {}).get(u, 0)
    name = ((((ov.get("servers") or {}).get(sv["key"]) or {}).get("players") or {}).get(u) or {}).get("display_name") or p["name"]
    return {"p": p, "name": name, "sv": sv, "w": w, "w0": w0, "rank": rank, "n": len([v for v in all_w.values() if v > 0]), "quests": qd,
            "boss": boss, "pts": pts, "season": (se.get("emoji", ""), se.get("name", ""), min(se.get("max", 30), sxp // max(1, se.get("per", 150)))) if se and not se.get("upcoming") else None,
            "kw": mon.isocalendar()[1], "mon": mon, "sun": sun}


def image(r):
    from PIL import Image, ImageDraw
    from recap import font, face, num, fit
    W, H = 1100, 620
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(14 + 20 * t), int(20 + 8 * t), int(38 + 30 * t), 255))
    acc = (82, 229, 133)
    img.alpha_composite(face(r["p"], 120, (60, 70, 90)), (48, 44))
    d.text((196, 50), fit(d, r["name"], font(46), 620), font=font(46), fill=(255, 255, 255))
    d.text((198, 108), f"Deine Woche · KW {r['kw']} ({r['mon'].strftime('%d.%m.')} – {r['sun'].strftime('%d.%m.')})", font=font(22, False), fill=(170, 185, 210))
    d.rounded_rectangle((W - 250, 50, W - 48, 150), 18, fill=(30, 44, 70))
    d.text((W - 149, 74), f"Platz {r['rank']}", font=font(34), fill=acc, anchor="mt")
    d.text((W - 149, 118), f"von {r['n']} (Spielzeit)", font=font(18, False), fill=(170, 185, 210), anchor="mt")
    w, w0 = r["w"], r["w0"]
    tiles = [("Spielzeit", w.get("minutes", 0) / 60, w0.get("minutes", 0) / 60, lambda v: num(v, 1) + " h"),
             ("Blöcke abgebaut", w.get("blocks_mined", 0), w0.get("blocks_mined", 0), num),
             ("Mobs besiegt", w.get("entities_killed", 0), w0.get("entities_killed", 0), num),
             ("Gereist", w.get("km_travelled", 0), w0.get("km_travelled", 0), lambda v: num(v, 1) + " km"),
             ("Diamanten", w.get("diamonds", 0), w0.get("diamonds", 0), num),
             ("Tode", w.get("deaths", 0), w0.get("deaths", 0), num),
             ("Quests geschafft", r["quests"], None, num),
             ("Punkte verdient", r["pts"], None, lambda v: num(v) + " P")]
    tw, th, gx, gy, x0, y0 = 236, 118, 18, 18, 48, 200
    for i, (lab, v, v0, f) in enumerate(tiles):
        x, y = x0 + (i % 4) * (tw + gx), y0 + (i // 4) * (th + gy)
        d.rounded_rectangle((x, y, x + tw, y + th), 16, fill=(24, 34, 56))
        d.text((x + 18, y + 16), lab.upper(), font=font(15), fill=(150, 165, 190))
        d.text((x + 18, y + 44), f(v), font=font(34), fill=(255, 255, 255))
        if v0 is not None and (v or v0):
            up, good = v >= v0, (v >= v0) != (lab == "Tode")
            d.text((x + 18, y + 88), ("▲ mehr" if up else "▼ weniger") + " als letzte Woche", font=font(14, False), fill=acc if good else (248, 113, 113))
    y = y0 + 2 * (th + gy) + 6
    lines = []
    if r["boss"]:
        b = r["boss"]
        lines.append(f"Boss {b['name']}: {num(b['dmg'])} Schaden" + (f" · Platz {b['place']}" if b["place"] else "") + (" · besiegt!" if b["won"] else " · entkommen"))
    if r["season"]:
        lines.append(f"{r['season'][1]}: Stufe {r['season'][2]}")
    for i, l in enumerate(lines):
        d.text((50, y + i * 34), l, font=font(24, False), fill=(220, 228, 240))
    d.text((W - 48, H - 36), r["sv"]["name"], font=font(18, False), fill=(120, 135, 160), anchor="rm")
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "PNG")
    return buf.getvalue()


def main():
    test = "--test" in sys.argv
    if not TOKEN:
        print("Kein DISCORD_BOT_TOKEN – keine Wochenberichte.")
        return
    ov = jl(D / "overrides.json", {})
    if ov.get("weeklyDm") is False and not test:
        return
    now = vnow()
    if not test and (now.weekday() != 0 or now.hour < 9):
        return
    servers = jl(D / "servers.json", [])
    ids = {}
    for sv in servers:
        for u, v in (jl(D / "data" / sv["key"] / "moddata.json", {}).get("discord") or {}).items():
            ids[u] = v
    ids = {u: v for u, v in ids.items() if v}
    st = jl(STATE, {})
    mon, _ = week_range(now.date())
    wk = mon.isoformat()
    sent = set(st.get(wk, []))
    owner, _, repo = os.environ.get("GITHUB_REPOSITORY", "/").partition("/")
    site = os.environ.get("SITE_URL") or (f"https://{owner.lower()}.github.io/{repo}/" if repo else "")
    for u, uid in ids.items():
        if u in sent and not test:
            continue
        try:
            r = report(u, now.date(), servers, ov)
            if not r:
                sent.add(u)
                continue
            txt = f"📊 **Dein Wochenbericht, {r['name']}!** Hier ist, was du letzte Woche auf **{r['sv']['name']}** geschafft hast."
            if site:
                txt += f"\n{site}#spieler/{r['sv']['key']}/{r['name']}"
            send_dm(uid, txt, image(r))
            sent.add(u)
            print("Wochenbericht geschickt an", r["name"])
        except Exception as e:
            print("Wochenbericht nicht geschickt:", u[:8], e)
    if not test:
        st = {k: v for k, v in st.items() if k >= (mon - timedelta(days=28)).isoformat()}
        st[wk] = sorted(sent)
        STATE.write_text(json.dumps(st))


if __name__ == "__main__":
    main()
