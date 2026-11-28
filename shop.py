"""⭐ Server-Punkte und Shop.

Punkte gibt es automatisch (siehe VERDIENEN), ausgegeben werden sie im Spiel mit /kaufen <id>.
Gekauftes ist rein kosmetisch und erscheint auf der Statistikseite (Titel, Namensfarbe, Banner).
Alles wird in docs/data/points.json als Kassenbuch gespeichert – jede Gutschrift und jeder Kauf genau einmal.
Preise und Belohnungen hier einfach anpassen.
"""
import json
from datetime import date, datetime, timedelta, timezone

VERDIENEN = {
    "challenge": [30, 20, 10],  # Wochen-Challenge Platz 1/2/3
    "challenge_dabei": 3,       # bei der Challenge mitgemacht
    "bingo_reihe": 25,
    "bingo_voll": 50,
    "tag_online": 2,            # pro Tag mit mindestens 5 Minuten Spielzeit
    "serie": {7: 10, 14: 15, 30: 30, 50: 50, 100: 100},
    "turnier": 40,              # Turnier der Woche gewonnen
}

# (ID, Art, Name, Preis, Wert)  –  Art: titel | farbe | banner
ARTIKEL = [
    ("t_sammler", "titel", "⭐ Sternensammler", 50, None),
    ("t_koch", "titel", "🍰 Kuchenbäcker", 40, None),
    ("t_eule", "titel", "🦉 Nachteule", 60, None),
    ("t_glueck", "titel", "🍀 Glückspilz", 60, None),
    ("t_bergmann", "titel", "⛏️ Meister-Bergmann", 80, None),
    ("t_bummler", "titel", "🧭 Weltenbummler", 80, None),
    ("t_drache", "titel", "🐉 Drachenbezwinger", 150, None),
    ("t_legende", "titel", "👑 Server-Legende", 300, None),
    ("f_gold", "farbe", "Goldgelb", 60, "#f5c542"),
    ("f_diamant", "farbe", "Diamantblau", 60, "#4ee2ec"),
    ("f_smaragd", "farbe", "Smaragdgrün", 60, "#2ecc71"),
    ("f_redstone", "farbe", "Redstone-Rot", 60, "#e53935"),
    ("f_amethyst", "farbe", "Amethyst-Lila", 60, "#b67cf2"),
    ("f_kupfer", "farbe", "Kupfer", 60, "#d9822b"),
    ("b_sonne", "banner", "🌅 Sonnenuntergang", 50, "sonne"),
    ("b_polar", "banner", "🌌 Polarlicht", 70, "polar"),
    ("b_lava", "banner", "🌋 Lava", 70, "lava"),
    ("b_diamant", "banner", "💎 Diamant", 100, "diamant"),
    ("b_regenbogen", "banner", "🌈 Regenbogen", 150, "regenbogen"),
]
ITEM = {a[0]: {"id": a[0], "art": a[1], "name": a[2], "preis": a[3], "wert": a[4]} for a in ARTIKEL}

TOUR_GAMES = ["redstone", "snake", "react", "aim", "catch", "flap", "stack", "bow", "fish", "cart", "mem", "note", "g2048", "hilo"]
REC_GAMES = ["redstone", "snake", "craftle", "whobuilt", "react", "aim", "catch", "flap", "statsguess", "stack", "bow", "fish",
             "cart", "mem", "note", "g2048", "hilo", "skin", "guess"]
REC_LOW = {"react", "mem"}


def _jl(p, d):
    try:
        return json.loads(p.read_text())
    except Exception:
        return d


def _tour_winners(D, servers, today):
    """Sieger der letzten 8 abgeschlossenen Turnierwochen (gleiche Regeln wie auf der Seite)."""
    recs = []
    for sv in servers:
        for u, G in (_jl(D / "data" / sv["key"] / "moddata.json", {}).get("records") or {}).items():
            for gi, arr in G.items():
                for sc, day, *_ in arr:
                    recs.append((u, REC_GAMES[int(gi)] if int(gi) < len(REC_GAMES) else None, sc, day))
    out = []
    mon0 = today - timedelta(days=today.weekday())
    for w in range(1, 9):
        mon = mon0 - timedelta(days=7 * w)
        ms = int(datetime(mon.year, mon.month, mon.day, tzinfo=timezone.utc).timestamp() * 1000)
        wi = round(ms / 604800000)
        game = TOUR_GAMES[(wi * 7 + 3) % len(TOUR_GAMES)]
        d0 = (mon - date(2026, 1, 1)).days & 4095
        best = {}
        for u, g, sc, day in recs:
            if g == game and ((day - d0) % 4096) <= 6 and (u not in best or (sc < best[u] if g in REC_LOW else sc > best[u])):
                best[u] = sc
        if best:
            win = (min if game in REC_LOW else max)(best, key=best.get)
            out.append((mon.isoformat(), win, game))
    return out


def apply(D, servers, today):
    """Bucht neue Punkte und Käufe und schreibt Kontostand + Ausrüstung in jede stats.json."""
    lp = D / "data" / "points.json"
    L = _jl(lp, {"earned": {}, "spent": {}})
    earned, spent = L.setdefault("earned", {}), L.setdefault("spent", {})
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    V = VERDIENEN

    def gut(key, u, pts, txt):
        if key not in earned and pts:
            earned[key] = {"u": u, "p": pts, "txt": txt, "t": now}

    for sv in servers:
        k, nm = sv["key"], sv["name"]
        for h in _jl(D / "data" / k / "challenge.json", {}).get("history") or []:
            for i, (u, _n, v) in enumerate(h.get("ranking") or []):
                pts = V["challenge"][i] if i < len(V["challenge"]) else V["challenge_dabei"]
                gut(f"chal:{k}:{h['week']}:{u}", u, pts, f"Wochen-Challenge {h['week']} ({nm}): Platz {i + 1}")
        b = _jl(D / "data" / k / "bingo.json", {})
        for w in b.get("winners") or []:
            full = w["type"] == "full"
            gut(f"bingo:{k}:{b.get('week')}:{w['uuid']}:{w['type']}", w["uuid"], V["bingo_voll" if full else "bingo_reihe"],
                f"Bingo {'volle Karte' if full else 'Reihe'} ({nm})")
        for u, q in (_jl(D / "data" / k / "streaks.json", {}).get("p") or {}).items():
            last, cur = q.get("last"), q.get("cur", 0)
            if not last:
                continue
            gut(f"day:{u}:{last}", u, V["tag_online"], f"Online am {last[8:]}.{last[5:7]}.")
            start = (date.fromisoformat(last) - timedelta(days=cur - 1)).isoformat()
            for m, pts in V["serie"].items():
                if cur >= m:
                    gut(f"serie:{k}:{u}:{m}:{start}", u, pts, f"{m} Tage Serie ({nm})")
    for mon, u, game in _tour_winners(D, servers, today):
        gut(f"tour:{mon}", u, V["turnier"], f"Turnier der Woche gewonnen ({game})")

    # Käufe und Ausrüstung von der Mod (alle Server, nach Zeit sortiert)
    md = [_jl(D / "data" / sv["key"] / "moddata.json", {}) for sv in servers]
    bal = {}
    for e in earned.values():
        bal[e["u"]] = bal.get(e["u"], 0) + e["p"]
    owned = {}
    for s in spent.values():
        if s.get("ok"):
            bal[s["u"]] = bal.get(s["u"], 0) - s["preis"]
            owned.setdefault(s["u"], set()).add(s["item"])
    buys = sorted((b for m in md for b in (m.get("buys") or []) if isinstance(b, dict)), key=lambda b: b.get("t", 0))
    for b in buys:
        bid, u, it = str(b.get("id", "")), str(b.get("u", "")), ITEM.get(b.get("item"))
        if not bid or bid in spent or not it:
            continue
        ok = it["id"] not in owned.get(u, set()) and bal.get(u, 0) >= it["preis"]
        spent[bid] = {"u": u, "item": it["id"], "preis": it["preis"], "ok": ok, "t": now}
        if ok:
            bal[u] = bal.get(u, 0) - it["preis"]
            owned.setdefault(u, set()).add(it["id"])
    equip = {}
    for m in md:
        for u, e in (m.get("equip") or {}).items():
            equip.setdefault(u, {}).update(e or {})
    lp.write_text(json.dumps(L, ensure_ascii=False, separators=(",", ":")))

    log = {}
    for e in earned.values():
        log.setdefault(e["u"], []).append(e)
    shop = {}
    for u in set(bal) | set(owned):
        own = owned.get(u, set())
        e = equip.get(u, {})
        t = e.get("title") if e.get("title") in own and e["title"] in ITEM and ITEM[e["title"]]["art"] == "titel" else None
        c = e.get("color") if e.get("color") in own and e["color"] in ITEM and ITEM[e["color"]]["art"] == "farbe" else None
        shop[u] = {"bal": bal.get(u, 0), "owned": sorted(i for i in own if i in ITEM), "title": ITEM[t]["name"] if t else None, "color": ITEM[c]["wert"] if c else None,
                   "log": [{"p": x["p"], "txt": x["txt"], "t": x["t"]} for x in sorted(log.get(u, []), key=lambda x: x["t"])[-8:]]}
    for sv in servers:
        sp = D / "data" / sv["key"] / "stats.json"
        st = _jl(sp, None)
        if st:
            for p in st.get("players", []):
                p["shop"] = shop.get(p["uuid"], {"bal": 0, "owned": []})
            st["shopSeen"] = max([b.get("t", 0) for b in buys] or [0])
            sp.write_text(json.dumps(st, ensure_ascii=False, separators=(",", ":")))
    (D / "data" / "shop.json").write_text(json.dumps({"items": list(ITEM.values()), "earn": V}, ensure_ascii=False, separators=(",", ":")))
