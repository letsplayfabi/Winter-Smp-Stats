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
    "spieler_des_monats": 50,
}
WETTE_MAX = 100        # höchster Einsatz pro Wette
WETTE_BONUS = 1.5      # richtige Tipps: Einsatz × 1,5 + Anteil am Topf der falschen Tipps
GESCHENK_MAX = 200     # höchstens so viel pro Geschenk

# (ID, Art, Name, Preis, Wert)  –  Art: titel | farbe | banner | rahmen | effekt | design (ganzes Profil-Design)
ARTIKEL = [
    ("t_gaffelgamer", "titel", "GaffelGamer", 30, None),
    ("t_gumbeldumbel", "titel", "GumbelDumbel", 50, None),
    ("t_rainer", "titel", "Rainer", 60, None),
    ("t_gooner", "titel", "Gooner", 80, None),
    ("t_schlotenbummerer", "titel", "Schlotenbummerer", 100, None),
    ("t_mastergooner", "titel", "Master Gooner", 120, None),
    ("t_lgfam", "titel", "Lg an die Fam", 300, None),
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
    ("r_gold", "rahmen", "🥇 Goldrahmen", 250, "gold"),
    ("r_diamant", "rahmen", "💎 Diamantrahmen", 400, "diamant"),
    ("r_netherit", "rahmen", "⬛ Netheritrahmen", 600, "netherit"),
    ("e_glitzer", "effekt", "✨ Glitzer-Name", 120, "glitzer"),
    ("e_regenbogen", "effekt", "🌈 Regenbogen-Name", 200, "regenbogen"),
    ("d_nether", "design", "🔥 Nether", 150, "nether"),
    ("d_wasser", "design", "🌊 Unterwasser", 150, "wasser"),
    ("d_kirsch", "design", "🌸 Kirschblüte", 150, "kirsch"),
    ("d_eis", "design", "❄️ Eispalast", 150, "eis"),
    ("d_end", "design", "🌌 End", 200, "end"),
    ("d_deepdark", "design", "🦇 Deep Dark", 250, "deepdark"),
    ("d_gold", "design", "👑 Goldschatz", 300, "gold"),
]
# Einmalige / limitierte Artikel: ID → wie oft es ihn insgesamt gibt
MAX = {"t_gaffelgamer": 1}
# alte IDs → neue IDs (damit schon Gekauftes erhalten bleibt)
ALIAS = {  # alte IDs → neue IDs (damit schon Gekauftes erhalten bleibt)
    "t_lavataucher": "t_gaffelgamer",
    "t_respawn": "t_gumbeldumbel",
    "t_grabstein": "t_rainer",
    "t_lebenserwartung": "t_rainer",
    "t_zombiefutter": "t_gooner",
    "t_loch": "t_gooner",
    "t_creeperliebe": "t_schlotenbummerer",
    "t_organspender": "t_mastergooner",
    "t_darwin": "t_mastergooner",
    "t_untot": "t_lgfam",
    "t_sammler": "t_gumbeldumbel",
    "t_koch": "t_gaffelgamer",
    "t_eule": "t_rainer",
    "t_glueck": "t_rainer",
    "t_bergmann": "t_gooner",
    "t_bummler": "t_gooner",
    "t_drache": "t_mastergooner",
    "t_legende": "t_lgfam",
    "t_keksdieb": "t_gaffelgamer",
    "t_sternenfaenger": "t_gumbeldumbel",
    "t_nachtwandler": "t_rainer",
    "t_kleeblatt": "t_rainer",
    "t_tiefengraeber": "t_gooner",
    "t_weltenwanderer": "t_gooner",
    "t_creeperschreck": "t_schlotenbummerer",
    "t_redstonegenie": "t_mastergooner",
    "t_drachenfluesterer": "t_mastergooner"}
ITEM = {a[0]: {"id": a[0], "art": a[1], "name": a[2], "preis": a[3], "wert": a[4]} for a in ARTIKEL}

TOUR_GAMES = ["redstone", "snake", "react", "aim", "catch", "flap", "stack", "bow", "fish", "cart", "mem", "note", "g2048", "hilo"]
# Ab der ersten Woche 2027 (Mo 4.1.) sind auch die neuen Spiele dabei – gleiche Regel wie tourGame() in index.html
TOUR_NEW = ["pixel", "shield", "crit", "cooldown", "door", "switch", "chest", "path", "recipe", "mobseq", "diff", "logic", "tower", "trade"]
TOUR_FROM = date(2027, 1, 4)


def tour_game(mon, wi, pick=None):
    # im Admin selbst gewählt (overrides.tourPick = {"2026-12-21": "snake"} – Schlüssel ist der Montag)
    if pick and pick.get(mon.isoformat()) in REC_GAMES:
        return pick[mon.isoformat()]
    if mon < TOUR_FROM:
        return TOUR_GAMES[(wi * 7 + 3) % len(TOUR_GAMES)]
    L = TOUR_GAMES + TOUR_NEW
    return L[(wi * 11 + 3) % len(L)]
REC_GAMES = ["redstone", "snake", "craftle", "whobuilt", "react", "aim", "catch", "flap", "statsguess", "stack", "bow", "fish",
             "cart", "mem", "note", "g2048", "hilo", "skin", "guess", "pixel", "shield", "creeper", "crit", "cooldown", "door", "switch", "chest", "path", "recipe", "mobseq", "diff", "logic", "tower", "where", "trade"]  # nur hinten anhängen, nie umsortieren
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
    pick = _jl(D / "overrides.json", {}).get("tourPick") or {}
    mon0 = today - timedelta(days=today.weekday())
    for w in range(1, 9):
        mon = mon0 - timedelta(days=7 * w)
        ms = int(datetime(mon.year, mon.month, mon.day, tzinfo=timezone.utc).timestamp() * 1000)
        wi = round(ms / 604800000)
        game = tour_game(mon, wi, pick)
        d0 = (mon - date(2026, 1, 1)).days & 4095
        best = {}
        for u, g, sc, day in recs:
            if g == game and ((day - d0) % 4096) <= 6 and (u not in best or (sc < best[u] if g in REC_LOW else sc > best[u])):
                best[u] = sc
        if best:
            win = (min if game in REC_LOW else max)(best, key=best.get)
            out.append((mon.isoformat(), win, game))
    return out


def _pointlog(D, servers, md, earned, spent):
    """Punkte-Verlauf für die Webseite: pro Spieler [Zeit, +/-Punkte, Text], neueste zuletzt (max. 300)."""
    names = {}
    for sv in servers:
        for p in (_jl(D / "data" / sv["key"] / "stats.json", {}) or {}).get("players", []):
            names[p.get("uuid")] = p.get("name")
    lab = {}
    for m in md:
        for o in (m.get("market") or []) + (m.get("requests") or []):
            if isinstance(o, dict) and o.get("id"):
                lab[str(o["id"])] = f"{o.get('cnt', 1)}× {o.get('label', 'Item')}" if o.get("cnt", 1) > 1 else o.get("label", "Item")
    log = {}
    for e in earned.values():
        if e.get("p"):
            log.setdefault(e["u"], []).append([e.get("t", ""), e["p"], e.get("txt", "")])
    for k, s in spent.items():
        if not s.get("ok") or not s.get("preis"):
            continue
        it = s.get("item")
        if it in ITEM:
            txt = "Gekauft: " + ITEM[it]["name"]
        elif it == "geschenk":
            to = (earned.get("gift:" + k) or {}).get("u")
            txt = "Geschenk an " + (names.get(to) or "jemanden")
        elif it == "wette":
            txt = "Wette auf " + (names.get(s.get("on")) or "jemanden")
        elif it == "boerse":
            txt = "Börse: " + lab.get(k[3:], "Item") + " gekauft"
        elif it == "suchauftrag":
            txt = "Suchauftrag: " + lab.get(k[3:], "Item")
        else:
            txt = "Ausgegeben"
        log.setdefault(s["u"], []).append([s.get("t", ""), -s["preis"], txt])
    out = {u: sorted(v, key=lambda x: x[0])[-300:] for u, v in log.items()}
    (D / "data" / "pointlog.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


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

    # Spieler des Monats (abgeschlossene Monate)
    md = [_jl(D / "data" / sv["key"] / "moddata.json", {}) for sv in servers]
    month = today.strftime("%Y-%m")
    som_votes = {}
    for m in md:
        for mo, VV in (m.get("som") or {}).items():
            som_votes.setdefault(mo, {}).update(VV)
    som_win = {}
    for mo, VV in som_votes.items():
        cnt = {}
        for voter, t in VV.items():
            if t != voter:
                cnt[t] = cnt.get(t, 0) + 1
        if cnt:
            top = max(cnt.values())
            som_win[mo] = sorted(u for u, c in cnt.items() if c == top)
            if mo < month:
                for u in som_win[mo]:
                    gut(f"som:{mo}:{u}", u, VERDIENEN["spieler_des_monats"], f"Spieler des Monats {mo[5:]}/{mo[:4]}")

    # Server-Börse: Käufer zahlt, Verkäufer bekommt die Punkte (das Item hat die Mod schon übergeben)
    for m in md:
        for o in m.get("market") or []:
            if o.get("st") == "sold" and o.get("id") and f"mk:{o['id']}" not in spent:
                spent[f"mk:{o['id']}"] = {"u": o["buyer"], "item": "boerse", "preis": o["price"], "ok": True, "t": now}
                earned[f"mksell:{o['id']}"] = {"u": o["u"], "p": o["price"], "txt": f"Börse: {o.get('label', 'Item')} an {o.get('bname', 'jemanden')} verkauft", "t": now}

    # Suchaufträge: beim Erstellen reserviert, zurückgezogen → zurück, erfüllt → an den Lieferanten
    for m in md:
        for o in m.get("requests") or []:
            if not o.get("id"):
                continue
            if f"rq:{o['id']}" not in spent:
                spent[f"rq:{o['id']}"] = {"u": o["u"], "item": "suchauftrag", "preis": o["price"], "ok": True, "t": now}
            if o.get("st") == "back" and f"rqback:{o['id']}" not in earned:
                earned[f"rqback:{o['id']}"] = {"u": o["u"], "p": o["price"], "txt": f"Suchauftrag zurückgezogen: {o.get('label', 'Item')}", "t": now}
            if o.get("st") in ("done", "taken") and f"rqsell:{o['id']}" not in earned:
                earned[f"rqsell:{o['id']}"] = {"u": o["seller"], "p": o["price"], "txt": f"Suchauftrag: {o['cnt']}× {o.get('label', 'Item')} an {o.get('name', 'jemanden')} geliefert", "t": now}

    # Käufe und Ausrüstung von der Mod (alle Server, nach Zeit sortiert)
    bal = {}
    for e in earned.values():
        bal[e["u"]] = bal.get(e["u"], 0) + e["p"]
    owned = {}
    for s in spent.values():
        s["item"] = ALIAS.get(s.get("item"), s.get("item"))
        if s.get("ok"):
            bal[s["u"]] = bal.get(s["u"], 0) - s["preis"]
            if s["item"] in ITEM:
                owned.setdefault(s["u"], set()).add(s["item"])
    buys = sorted((b for m in md for b in (m.get("buys") or []) if isinstance(b, dict)), key=lambda b: b.get("t", 0))
    for b in buys:
        bid, u, it = str(b.get("id", "")), str(b.get("u", "")), ITEM.get(ALIAS.get(b.get("item"), b.get("item")))
        if not bid or bid in spent or not it:
            continue
        sold = sum(it["id"] in o for o in owned.values())
        ok = it["id"] not in owned.get(u, set()) and bal.get(u, 0) >= it["preis"] and sold < MAX.get(it["id"], 10 ** 9)
        spent[bid] = {"u": u, "item": it["id"], "preis": it["preis"], "ok": ok, "t": now}
        if ok:
            bal[u] = bal.get(u, 0) - it["preis"]
            owned.setdefault(u, set()).add(it["id"])
    # Geschenke: /schenken Name Betrag
    gifts = sorted((g for m in md for g in (m.get("gifts") or []) if isinstance(g, dict)), key=lambda g: g.get("t", 0))
    for g in gifts:
        gid, u, to, amt = str(g.get("id", "")), str(g.get("u", "")), str(g.get("to", "")), int(g.get("amt", 0))
        if not gid or gid in spent:
            continue
        ok = 0 < amt <= GESCHENK_MAX and to != u and bal.get(u, 0) >= amt
        spent[gid] = {"u": u, "item": "geschenk", "preis": amt, "ok": ok, "t": now}
        if ok:
            bal[u] = bal.get(u, 0) - amt
            earned[f"gift:{gid}"] = {"u": to, "p": amt, "txt": "Geschenk von " + str(g.get("from", "jemandem")), "t": now}
            bal[to] = bal.get(to, 0) + amt
    # Wetten auf die Wochen-Challenge: /wette Name Betrag
    bets = sorted((b for m in md for b in (m.get("bets") or []) if isinstance(b, dict)), key=lambda b: b.get("t", 0))
    for b in bets:
        bid, u, amt = str(b.get("id", "")), str(b.get("u", "")), int(b.get("amt", 0))
        if not bid or bid in spent:
            continue
        dup = any(s.get("ok") and s.get("item") == "wette" and s["u"] == u and s.get("srv") == b.get("srv") and s.get("week") == b.get("week") for s in spent.values())
        ok = 0 < amt <= WETTE_MAX and not dup and bal.get(u, 0) >= amt
        spent[bid] = {"u": u, "item": "wette", "preis": amt, "ok": ok, "t": now, "srv": b.get("srv"), "week": b.get("week"), "on": b.get("on")}
        if ok:
            bal[u] = bal.get(u, 0) - amt
    hist = {sv["key"]: {h["week"]: h for h in _jl(D / "data" / sv["key"] / "challenge.json", {}).get("history") or []} for sv in servers}
    groups = {}
    for bid, s in spent.items():
        if s.get("item") == "wette" and s.get("ok") and f"betpay:{bid}" not in earned:
            h = hist.get(s.get("srv"), {}).get(s.get("week"))
            if h:
                groups.setdefault((s["srv"], s["week"]), []).append((bid, s, (h.get("ranking") or [[None]])[0][0]))
    for (srv, wk), GL in groups.items():
        right = [x for x in GL if x[1]["on"] == x[2]]
        lost = sum(x[1]["preis"] for x in GL if x[1]["on"] != x[2])
        tot = sum(x[1]["preis"] for x in right)
        for bid, s, win in GL:
            if not right:
                pay, txt = s["preis"], f"Wette {wk} erstattet (niemand lag richtig)"
            elif s["on"] == win:
                pay, txt = round(s["preis"] * WETTE_BONUS + lost * s["preis"] / tot), f"Wette {wk} gewonnen!"
            else:
                pay, txt = 0, f"Wette {wk} verloren"
            earned[f"betpay:{bid}"] = {"u": s["u"], "p": pay, "txt": txt, "t": now}
            bal[s["u"]] = bal.get(s["u"], 0) + pay
    equip = {}
    for m in md:
        for u, e in (m.get("equip") or {}).items():
            equip.setdefault(u, {}).update({k2: ALIAS.get(v2, v2) for k2, v2 in (e or {}).items()})
    lp.write_text(json.dumps(L, ensure_ascii=False, separators=(",", ":")))
    _pointlog(D, servers, md, earned, spent)

    log = {}
    for e in earned.values():
        log.setdefault(e["u"], []).append(e)
    shop = {}
    for u in set(bal) | set(owned):
        own = owned.get(u, set())
        e = equip.get(u, {})
        t = e.get("title") if e.get("title") in own and e["title"] in ITEM and ITEM[e["title"]]["art"] == "titel" else None
        c = e.get("color") if e.get("color") in own and e["color"] in ITEM and ITEM[e["color"]]["art"] == "farbe" else None
        fr = e.get("frame") if e.get("frame") in own and e["frame"] in ITEM and ITEM[e["frame"]]["art"] == "rahmen" else None
        fx = e.get("fx") if e.get("fx") in own and e["fx"] in ITEM and ITEM[e["fx"]]["art"] == "effekt" else None
        th = e.get("theme") if e.get("theme") in own and e["theme"] in ITEM and ITEM[e["theme"]]["art"] == "design" else None
        shop[u] = {"bal": bal.get(u, 0), "owned": sorted(i for i in own if i in ITEM), "title": ITEM[t]["name"] if t else None, "color": ITEM[c]["wert"] if c else None,
                   "frame": ITEM[fr]["wert"] if fr else None, "fx": ITEM[fx]["wert"] if fx else None, "theme": ITEM[th]["wert"] if th else None,
                   "log": [{"p": x["p"], "txt": x["txt"], "t": x["t"]} for x in sorted(log.get(u, []), key=lambda x: x["t"])[-8:]]}
    for sv in servers:
        sp = D / "data" / sv["key"] / "stats.json"
        st = _jl(sp, None)
        if st:
            for p in st.get("players", []):
                p["shop"] = shop.get(p["uuid"], {"bal": 0, "owned": []})
            # bis wann alles verbucht ist – die Mod zieht alles Neuere selbst vom Kontostand ab
            st["shopSeen"] = max([b.get("t", 0) for b in buys + gifts + bets] + [o.get("tb", 0) for m in md for o in m.get("market") or [] if o.get("st") == "sold"]
                                 + [o.get("t", 0) for m in md for o in m.get("requests") or []] + [0])
            sp.write_text(json.dumps(st, ensure_ascii=False, separators=(",", ":")))
    pot = {}
    for bid, s in spent.items():
        if s.get("item") == "wette" and s.get("ok") and f"betpay:{bid}" not in earned:
            g = pot.setdefault(f"{s['srv']}:{s['week']}", {})
            g[s["on"]] = g.get(s["on"], 0) + s["preis"]
    som_count = sum(1 for voter, t in (som_votes.get(month) or {}).items() if t != voter)  # nur die Anzahl – Ergebnis erst nach Monatsende
    items = []
    for x in ITEM.values():
        x = dict(x)
        if x["id"] in MAX:  # limitiert: Bestand und wer ihn hat
            own = [u for u, o in owned.items() if x["id"] in o]
            x.update(max=MAX[x["id"]], left=max(0, MAX[x["id"]] - len(own)), owners=own)
        items.append(x)
    (D / "data" / "shop.json").write_text(json.dumps({"items": items, "earn": V, "betMax": WETTE_MAX, "betBonus": WETTE_BONUS, "giftMax": GESCHENK_MAX,
                                                      "pot": pot, "som": {mo: w for mo, w in som_win.items() if mo < month}, "somCount": som_count, "month": month}, ensure_ascii=False, separators=(",", ":")))
