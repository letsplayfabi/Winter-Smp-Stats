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
    "turnier_platz": [20, 10],  # … 2. und 3. Platz (gibt's für Wochen ab TOUR_PLATZ_AB)
    "spieler_des_monats": 50,
    "boss": 25,                 # Community-Boss besiegt: jeder, der Schaden gemacht hat
    "boss_top": [30, 20, 10],   # … plus extra für die meisten Schaden
    "boss_kill": 15,            # … plus extra für den letzten Treffer
    "quest": [1, 2, 3],         # tägliche Quest leicht / mittel / schwer
    "quest_alle": 2,            # alle 3 an einem Tag geschafft (dazu gibt's den Monats-Stempel im Spiel) → höchstens 8 Punkte pro Tag
    "heft_voll": 50,            # Sammelheft voll (alle Stempel eines Monats) – dazu goldenes Sammelheft + Sonderkarte
}
STEMPEL_MAX = 30  # höchstens so viele Monats-Stempel pro Monat (und ein Tag darf fehlen: Feber 27, April 29 …)


def heft_cap(mo):
    import calendar
    y, m = int(mo[:4]), int(mo[5:7])
    return min(STEMPEL_MAX, calendar.monthrange(y, m)[1] - 1)

# Monats-Stempel (Item im Spiel, alle stapelbar bis 64 → passen ins Sammelheft-Bündel): Monat → (Item, Symbol, Name, Farbe)
MONAT = {1: ("light_blue_dye", "❄", "Jänner", "§b"), 2: ("pink_dye", "❤", "Feber", "§d"), 3: ("lime_dye", "☘", "März", "§a"),
         4: ("yellow_dye", "✿", "April", "§e"), 5: ("magenta_dye", "❀", "Mai", "§d"), 6: ("green_dye", "☀", "Juni", "§2"),
         7: ("orange_dye", "♨", "Juli", "§6"), 8: ("cyan_dye", "≈", "August", "§3"), 9: ("brown_dye", "✦", "September", "§6"),
         10: ("gray_dye", "☠", "Oktober", "§7"), 11: ("purple_dye", "☁", "November", "§5"), 12: ("red_dye", "★", "Dezember", "§c")}

# 🎟️ Season-Pass: jeden Monat eine Season mit 30 Stufen (Start: Jänner 2027)
SEASON_START = date(2027, 1, 1)
SEASON_XP_STUFE = 150
SEASON_STUFEN = 30
# Monat → (Name, Emoji, Farbe, Titel ab Stufe 10, Champion-Titel ab Stufe 30)
SEASONS = {1: ("Frost-Season", "❄️", "#7dd3fc", "Frostbeißer", "Jänner-Champion"), 2: ("Herz-Season", "💘", "#f472b6", "Herzensbrecher", "Feber-Champion"),
           3: ("Kleeblatt-Season", "🍀", "#4ade80", "Glückspilz", "März-Champion"), 4: ("Oster-Season", "🐣", "#facc15", "Eiersucher", "April-Champion"),
           5: ("Blüten-Season", "🌸", "#f9a8d4", "Blütenzauber", "Mai-Champion"), 6: ("Sonnen-Season", "☀️", "#fbbf24", "Sonnenanbeter", "Juni-Champion"),
           7: ("Hitze-Season", "🔥", "#fb923c", "Hitzkopf", "Juli-Champion"), 8: ("Ozean-Season", "🌊", "#22d3ee", "Wellenreiter", "August-Champion"),
           9: ("Ernte-Season", "🍂", "#d97706", "Erntemeister", "September-Champion"), 10: ("Grusel-Season", "🎃", "#f97316", "Gruselgestalt", "Oktober-Champion"),
           11: ("Nebel-Season", "🌫️", "#a78bfa", "Nebelwanderer", "November-Champion"), 12: ("Weihnachts-Season", "🎄", "#ef4444", "Wichtelprofi", "Dezember-Champion")}
# XP: Schlüssel-Anfang im Punkte-Kassenbuch → XP (Spielzeit extra: SEASON_XP_STUNDE pro Stunde)
SEASON_XP = {"heftvoll:": 100, "day:": 15, "questall:": 40, "bingo:": 40, "serie:": 30, "tour:": 80, "tourplatz:": 40, "boss:": 50, "bosstop:": 40, "bosskill:": 30, "som:": 100}
SEASON_XP_QUEST = [30, 40, 60]   # XP für leicht / mittel / schwer
SEASON_XP_CHAL = {30: 80, 20: 50, 10: 30}
SEASON_XP_STUNDE = 20
SEASON_XP_BOSS_DABEI = 30


SEASON_VERSION = 3   # 2/3 (ab 1.1.2027 abends): weniger Punkte, Pack auf 2, Effekt auf 25, Champion-Karte auf 30 – schon zu viel Vergebenes wird einmal zurückgeholt


def season_reward(lvl):
    """Belohnung einer Stufe: (Art, Wert) – Art: punkte | pack | pack_gold | titel | rahmen | effekt | champion."""
    if lvl == 10:
        return ("titel", None)
    if lvl == 15:
        return ("rahmen", None)
    if lvl == 20:
        return ("pack_gold", None)
    if lvl == 25:
        return ("effekt", None)
    if lvl == 30:
        return ("champion", None)
    if lvl in (2, 5, 12, 17, 22, 27):
        return ("pack", None)
    return ("punkte", 10 if lvl < 10 else 15 if lvl < 20 else 20)


def season_items(upto):
    """Die exklusiven Season-Artikel (nicht kaufbar) von Jänner 2027 bis zum Monat `upto`."""
    out, y, m = [], 2027, 1
    while (y, m) <= (upto.year, upto.month):
        nm, em, col, t10, t30 = SEASONS[m]
        k = f"{y}{m:02d}"
        out += [(f"t_s{k}a", "titel", f"{t10} {y}", 0, None), (f"r_s{k}", "rahmen", f"{em} {nm.split('-')[0]}-Rahmen {y}", 0, f"s{m:02d}"),
                (f"e_s{k}", "effekt", f"{em} {nm.split('-')[0]}-Glanz {y}", 0, f"s{m:02d}"), (f"t_s{k}c", "titel", f"{t30} {y}", 0, None)]
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out
# 🃏 Sammelkarten
# Jeder Spieler hat 4 Karten-Versionen: b = Bronze, s = Silber, g = Gold, h = Holo (Kartenschlüssel "UUID|g", Glitzer: "UUID|g*")
KARTE_VERKAUF = {"b": 5, "s": 10, "g": 25, "h": 60, "x": 50}   # Doppelte verkaufen (Glitzer-Karten ×2), x = Sonderkarten (Boss / Sammelheft)
DUELL_MAX = 100   # höchster Einsatz bei Karten-Duellen (der Verlierer zahlt dem Gewinner – es entstehen keine neuen Punkte)
PACK_GEWICHT = {"b": 55, "s": 28, "g": 13, "h": 4}    # wie oft welche Version aus einem Pack kommt (Holo am seltensten)
KARTE_STUFE = {"b": (1.4, 70), "s": (1.3, 80), "g": (1.2, 85), "h": (1.1, 99)}   # Werte der Versionen: Grundwert ÷ Teiler, höchstens Max (Bronze schwächste, Holo stärkste)
GLITZER_CHANCE = 1 / 15                               # Chance, dass eine Karte eine ✨ Glitzer-Version ist
PACKS = {"pack": None, "pack_gold": ("g", "h")}       # Gold-Pack: die erste Karte ist mindestens Gold
MONATSKARTE_CHANCE = 0.08                             # Chance pro Pack-Karte auf eine Monatskarte (des laufenden Monats)
MONATSKARTE_MIN = 30                                  # so viele Minuten muss man im Vormonat gespielt haben
KARTEN_SERVER = "winter"                              # Karten + Monatskarten zählen nur die Stats von diesem Server ("" = alle Server zusammen)
KARTE_MIN, KARTE_MAX = 40, 99                         # Grundwerte (Bester in einer Kategorie = 99) – die Karten zeigen sie ÷ KARTE_STUFE
KARTE_KURVE = 0.6                                     # < 1 hebt schwächere Werte an, 1 = gerade Linie
MONATSKARTE_WERTE = (60, 95)                          # Monatskarten: Werte von 60 bis 95 (Bester des Monats = 95), werden nicht geteilt
MONATSKARTE_VERSION = 3                               # erhöhen = Monatskarten des laufenden Monats werden neu berechnet (Besitz bleibt)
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
    ("pack", "pack", "🃏 Kartenpack (3 Karten)", 40, None),
    ("pack_gold", "pack", "✨ Gold-Pack (3 Karten, 1× mind. Gold)", 120, None),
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
            rk = sorted(best, key=lambda u: (best[u] if game in REC_LOW else -best[u], u))
            out.append((mon.isoformat(), rk[:3], game))
    return out


TOUR_PLATZ_AB = date(2026, 12, 28)   # 2./3. Platz gibt es ab dieser Turnierwoche (nicht rückwirkend)


# ---------- 🃏 Sammelkarten ----------
CARD_POS = ["KRIEGER", "MINER", "ENTDECKER", "DAUERZOCKER", "SCHATZJÄGER", "UNSTERBLICH"]


def _karten_server(servers):
    return [sv for sv in servers if sv["key"] == KARTEN_SERVER] or list(servers) if KARTEN_SERVER else list(servers)


def _werte(r, mx, lo=KARTE_MIN, hi=KARTE_MAX):
    """6 Rohwerte → (Werte lo–hi, Gesamtwert, Spielstil). Bester in einer Kategorie = hi."""
    st = [max(lo, min(hi, round(lo + (hi - lo) * min(1, max(0, r[i]) / mx[i]) ** KARTE_KURVE))) for i in range(6)]
    top = sorted(st, reverse=True)
    return st, round(0.4 * top[0] + 0.3 * top[1] + 0.3 * sum(st) / 6), CARD_POS[st.index(top[0])]


def stufe_wert(v, t):
    """Wert einer Version: Grundwert ÷ Teiler, höchstens Max (wie auf der Seite und in der Mod)."""
    f, mx = KARTE_STUFE.get(t, (1, 99))
    return min(mx, round(v / f))


def _roh(p):
    x = p.get("x") or {}
    h = float(p.get("hours", 0))
    return [p.get("entities_killed", 0) + 10 * p.get("player_kills", 0), p.get("blocks_mined", 0), float(p.get("km_travelled", 0)), h,
            p.get("diamonds", 0) + 3 * x.get("debris", 0), h / (p.get("deaths", 0) + 1)]


def card_set(D, servers, keep=()):
    """Jeder sichtbare Spieler mit mindestens 1 Stunde Spielzeit auf KARTEN_SERVER (Winter) hat Karten. Grundwerte 40–99 aus den
    echten Winter-Stats (Bester in einer Kategorie = 99); die Versionen zeigen Grundwert ÷ KARTE_STUFE (rechnen Seite und Mod).
    `keep`: Spieler, die schon Karten haben, aber nicht (mehr) auf Winter spielen → bleiben als „alt“ (nur Sammlung, nicht mehr in Packs)."""
    allsv = list(servers)
    servers = _karten_server(servers)
    ov = _jl(D / "overrides.json", {})
    best = {}
    for sv in servers:
        hid = {u for u, o in ((ov.get("servers") or {}).get(sv["key"], {}).get("players") or {}).items() if (o or {}).get("hidden")}
        for p in (_jl(D / "data" / sv["key"] / "stats.json", {}) or {}).get("players", []):
            if p.get("uuid") in hid or float(p.get("hours", 0)) < 1:
                continue
            if p["uuid"] not in best or p.get("minutes", 0) > best[p["uuid"]][0].get("minutes", 0):
                nm = ((ov.get("servers") or {}).get(sv["key"], {}).get("players") or {}).get(p["uuid"], {}).get("display_name") or p.get("name", "?")
                best[p["uuid"]] = (p, sv["key"], nm)
    # alte Karten (z. B. nur auf Chill gespielt): Werte aus ihrem Server, gemessen an den Winter-Besten
    old = {}
    for sv in allsv:
        if sv in servers:
            continue
        hid = {u for u, o in ((ov.get("servers") or {}).get(sv["key"], {}).get("players") or {}).items() if (o or {}).get("hidden")}
        for p in (_jl(D / "data" / sv["key"] / "stats.json", {}) or {}).get("players", []):
            u = p.get("uuid")
            if u in keep and u not in best and u not in hid and (u not in old or p.get("minutes", 0) > old[u][0].get("minutes", 0)):
                nm = ((ov.get("servers") or {}).get(sv["key"], {}).get("players") or {}).get(u, {}).get("display_name") or p.get("name", "?")
                old[u] = (p, sv["key"], nm)
    if not best and not old:
        return []
    raw = {u: _roh(p) for u, (p, _k, _n) in best.items()}
    mx = [max([r[i] for r in raw.values()] or [0]) or 1 for i in range(6)]
    out = []
    for grp, alt in ((best, False), (old, True)):
        for u, (p, k, nm) in grp.items():
            st, ovr, pos = _werte(_roh(p), mx)
            c = {"u": u, "name": nm, "mc": p.get("name", ""), "srv": k, "st": st, "ovr": ovr, "pos": pos}
            if alt:
                c["alt"] = 1
            out.append(c)
    out.sort(key=lambda c: (bool(c.get("alt")), -c["ovr"], c["name"].lower()))
    return out


def special_cards(today):
    """Sonderkarten: eine pro Boss (nur durch Besiegen) und eine pro Monat fürs volle Sammelheft. Werte fest (aus dem Namen erzeugt)."""
    import random
    try:
        from fetch_stats import BOSSE
    except Exception:
        BOSSE = []
    out = []
    for b in BOSSE:
        r = random.Random("boss:" + b[0])
        st = [r.randint(80, 97) for _ in range(6)]
        out.append({"u": f"boss-{b[0]}", "name": b[1].split(",")[0], "full": b[1], "kind": "boss", "bkey": b[0], "emoji": b[2], "st": st,
                    "ovr": min(99, round(sum(st) / 6) + 3), "pos": "BOSS"})
    y, m = 2027, 1
    while (y, m) <= (max(today, SEASON_START).year, max(today, SEASON_START).month):
        r = random.Random(f"heft:{y}{m:02d}")
        st = [r.randint(78, 95) for _ in range(6)]
        out.append({"u": f"heft-{y}{m:02d}", "name": f"{MONAT[m][2]}-Meister {y}", "kind": "heft", "emoji": MONAT[m][1], "month": f"{y}-{m:02d}", "st": st,
                    "ovr": min(99, round(sum(st) / 6) + 3), "pos": "SAMMLER"})
        r = random.Random(f"champ:{y}{m:02d}")  # 👑 nur für Season-Pass Stufe 30
        st = [r.randint(88, 98) for _ in range(6)]
        out.append({"u": f"champ-{y}{m:02d}", "name": f"{MONATSNAME[m]} {y}", "full": f"{SEASONS[m][4]} {y}", "kind": "champ", "emoji": "👑", "month": f"{y}-{m:02d}",
                    "color": SEASONS[m][2], "st": st, "ovr": min(99, round(sum(st) / 6) + 3), "pos": "SEASON-PASS"})
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


MONATSNAME = {1: "Jänner", 2: "Feber", 3: "März", 4: "April", 5: "Mai", 6: "Juni", 7: "Juli", 8: "August", 9: "September", 10: "Oktober", 11: "November", 12: "Dezember"}


def _month_stats(D, servers, first):
    """Werte im Monat vor `first` (Datum: Monatserster) über alle Server zusammengezählt, aus snapshots.json.
    Fehlt der Stand vom Anfang des Vormonats, zählt notfalls die letzte Woche. → ({uuid: Werte}, Basis-Text, {uuid: (Name, Server)})"""
    pm_first = (first - timedelta(days=1)).replace(day=1)
    tot, basis, who = {}, "monat", {}
    for sv in servers:
        snaps = _jl(D / "data" / sv["key"] / "snapshots.json", {})
        days = sorted(snaps)
        if not days:
            continue
        ends = [d for d in days if d < first.isoformat()] or days[:1]
        end = ends[-1]
        starts = [d for d in days if d < pm_first.isoformat()]
        if starts:
            start = starts[-1]
        else:  # Notlösung: letzte Woche
            basis = "woche"
            wk = [d for d in days if d <= (date.fromisoformat(end) - timedelta(days=7)).isoformat()]
            start = wk[-1] if wk else days[0]
        a, b = snaps[start], snaps[end]
        st = _jl(D / "data" / sv["key"] / "stats.json", {}) or {}
        names = {p["uuid"]: p.get("name", "?") for p in st.get("players", [])}
        for u, v in b.items():
            o = a.get(u) or {}
            dv = {k: max(0, (v.get(k) or 0) - (o.get(k) or 0)) for k in ("minutes", "player_kills", "deaths", "km_travelled", "blocks_mined", "entities_killed", "diamonds")}
            dv["debris"] = max(0, ((v.get("x") or {}).get("debris") or 0) - ((o.get("x") or {}).get("debris") or 0))
            t = tot.setdefault(u, {k: 0 for k in dv})
            for k, x in dv.items():
                t[k] += x
            if dv["minutes"] > 0 and (u not in who or dv["minutes"] > who[u][2]):
                who[u] = (names.get(u, "?"), sv["key"], dv["minutes"])
    return tot, basis, who


def month_cards(D, L, servers, today):
    """📅 Monatskarten: ab Jänner 2027 bekommt jeder, der im Vormonat gespielt hat, seine eigene Karte mit den Werten aus dem Vormonat
    (nur KARTEN_SERVER = Winter; Werte MONATSKARTE_WERTE = 60–95, Bester des Monats in einer Kategorie = 95). Wird am Monatsersten einmal berechnet und in points.json → monthcards
    eingefroren. MONATSKARTE_VERSION erhöhen = laufenden Monat neu rechnen; wer seine Karte schon hat, behält sie (dann „alt“: nicht mehr in Packs)."""
    MC = L.setdefault("monthcards", {})
    MV = L.setdefault("monthcards_v", {})
    if today < SEASON_START:
        return []
    mo = today.strftime("%Y-%m")
    if mo in MC and MV.get(mo, 1) < MONATSKARTE_VERSION:  # neue Formel → diesen Monat neu rechnen (wer schon eine hat, behält sie)
        print(f"  📅 Monatskarten {mo}: werden neu berechnet (Version {MONATSKARTE_VERSION})")
        L.setdefault("monthcards_old", {})[mo] = MC.pop(mo)
    if mo not in MC:
        first = today.replace(day=1)
        allsv = list(servers)
        tot, basis, who = _month_stats(D, _karten_server(servers), first)
        ov = _jl(D / "overrides.json", {})
        hid = {u for sv in allsv for u, o in (((ov.get("servers") or {}).get(sv["key"]) or {}).get("players") or {}).items() if (o or {}).get("hidden")}
        el = {u: v for u, v in tot.items() if v["minutes"] >= MONATSKARTE_MIN and u not in hid and u in who}
        raw = {u: _roh_monat(v) for u, v in el.items()}
        cards = []
        mx = [max([r[i] for r in raw.values()] or [0]) or 1 for i in range(6)]
        if raw:
            nm, em, col, _t10, _t30 = SEASONS[first.month]
            prev = MONATSNAME[(first - timedelta(days=1)).month]
            for u, r in raw.items():
                st, ovr, pos = _werte(r, mx, *MONATSKARTE_WERTE)
                dn = ((((ov.get("servers") or {}).get(who[u][1]) or {}).get("players") or {}).get(u) or {}).get("display_name") or who[u][0]
                cards.append({"u": f"m{first.strftime('%Y%m')}-{u}", "pid": u, "name": dn, "mc": who[u][0], "srv": who[u][1], "kind": "monat", "month": mo,
                              "mname": f"{MONATSNAME[first.month]} {first.year}", "basis": f"ganzer {prev}" if basis == "monat" else f"letzte {prev}-Woche",
                              "emoji": em, "color": col, "st": st, "ovr": ovr, "pos": pos})
            cards.sort(key=lambda c: -c["ovr"])
        # schon verteilte Karten von Spielern, die jetzt nicht mehr dabei wären (z. B. nur Chill): bleiben, Werte neu (an den Winter-Besten gemessen), nicht mehr in Packs
        have = {c["u"] for c in cards}
        gone = [c for c in (L.get("monthcards_old") or {}).get(mo, []) if c["u"] not in have]
        if gone:
            tall = _month_stats(D, allsv, first)[0]
            for c in gone:
                st, ovr, pos = _werte(_roh_monat(tall[c["pid"]]) if c.get("pid") in tall else [0] * 6, mx, *MONATSKARTE_WERTE)
                cards.append({**c, "st": st, "ovr": ovr, "pos": pos, "alt": 1})
        MC[mo] = cards
        MV[mo] = MONATSKARTE_VERSION
        print(f"  📅 Monatskarten {mo}: {len(cards)} Spieler (Basis: {basis})")
    grants = L.setdefault("cardgrant", {})
    for c in MC[mo]:
        grants.setdefault(f"monthcard:{mo}:{c['pid']}", {"u": c["pid"], "card": c["u"] + "|x", "t": today.isoformat(), "item": "monat"})
    return [c for m in sorted(MC) for c in MC[m]]


def _roh_monat(v):
    return [v["entities_killed"] + 10 * v["player_kills"], v["blocks_mined"], v["km_travelled"], v["minutes"] / 60,
            v["diamonds"] + 3 * v["debris"], (v["minutes"] / 60) / (v["deaths"] + 1)]


def card_key(k):
    """Alte Schlüssel (nur UUID) → Bronze-Version."""
    shiny = k.endswith("*")
    k = k.rstrip("*")
    if "|" not in k:
        k += "|b"
    return k + ("*" if shiny else "")


def draw_pack(cset, seed, first=None, monthly=()):
    import random
    rng = random.Random("pack2:" + seed)
    us = sorted(c["u"] for c in cset)
    res = []
    for i in range(3):
        if monthly and (i or not first) and rng.random() < MONATSKARTE_CHANCE:
            res.append(rng.choice(sorted(monthly)) + "|x")
            continue
        tiers = [t for t in PACK_GEWICHT if i or not first or t in first]
        t = rng.choices(tiers, weights=[PACK_GEWICHT[x] for x in tiers])[0]
        res.append(rng.choice(us) + "|" + t + ("*" if rng.random() < GLITZER_CHANCE else ""))
    return res


def cards(D, L, md, cset, earned, spent, bal, now, special=()):
    """Sammlung aller Spieler: eigene Bronze-Karte geschenkt + Packs + Tausch/Verkauf (/karte oder auf der Seite). Schreibt docs/data/cards.json."""
    known = {c["u"] for c in cset} | {c["u"] for c in special}
    start, moves = L.setdefault("cardstart", {}), L.setdefault("cardmoves", {})
    for c in cset:
        if not c.get("alt"):
            start.setdefault(c["u"], now)
    own = {}

    def add(u, k, n):
        k = card_key(k)
        own.setdefault(u, {})[k] = own.setdefault(u, {}).get(k, 0) + n

    packs = {}
    for u in start:
        add(u, u + "|b", 1)
    back = L.setdefault("cardback", {})  # eigene Karte wurde als „alt“ getauscht, Spieler ist jetzt auf Winter → eigene Karte zurück
    for c in cset:
        u = c["u"]
        if not c.get("alt") and u in start and u not in back and f"swap:{u}:{u}|b:0" in L.get("cardgrant", {}):
            back[u] = now
    for u in back:
        add(u, u + "|b", 1)
    for bid, s in sorted(spent.items(), key=lambda x: x[1].get("t", "")):
        if s.get("ok") and s.get("cards"):
            for k in s["cards"]:
                add(s["u"], k, 1)
            packs.setdefault(s["u"], []).append({"id": bid, "t": s["t"], "item": s["item"], "cards": [card_key(k) for k in s["cards"]]})
    for gk, g in sorted(L.get("cardgrant", {}).items(), key=lambda x: x[1].get("t", "")):  # Boss- und Sammelheft-Karten
        add(g["u"], g["card"], 1)
        packs.setdefault(g["u"], []).append({"id": gk, "t": g["t"], "item": g["item"], "cards": [g["card"]], **({"was": g["was"]} if g.get("was") else {})})
    for u in packs:
        packs[u].sort(key=lambda p: p.get("t", ""))
    for mv in sorted(moves.values(), key=lambda x: x.get("t", "")):
        if mv.get("ok"):
            add(mv["u"], mv["card"], -1)
            if mv.get("to"):
                add(mv["to"], mv["card"], 1)
    acts = sorted((a for m in md for a in (m.get("cards") or []) if isinstance(a, dict)), key=lambda a: a.get("t", 0))
    for a in acts:
        aid, u, k = str(a.get("id", "")), str(a.get("u", "")), card_key(str(a.get("card", "")))
        if not aid or aid in moves:
            continue
        have = own.get(u, {}).get(k, 0)
        tier = k.rstrip("*").split("|")[1] if "|" in k else "b"
        if a.get("act") == "verkauf":
            ok = have >= 2 and k.split("|")[0] in known and tier in KARTE_VERKAUF  # nur Doppelte, eine bleibt im Album
            mv = {"u": u, "card": k, "ok": ok, "t": now, "ms": a.get("t", 0)}
            if ok:
                add(u, k, -1)
                pts = KARTE_VERKAUF[tier] * (2 if k.endswith("*") else 1)
                earned[f"cardsell:{aid}"] = {"u": u, "p": pts, "txt": "Karte verkauft", "t": now}
                bal[u] = bal.get(u, 0) + pts
        else:
            to = str(a.get("to", ""))
            ok = have >= 1 and to and to != u
            mv = {"u": u, "to": to, "card": k, "ok": bool(ok), "t": now, "ms": a.get("t", 0)}
            if ok:
                add(u, k, -1)
                add(to, k, 1)
        moves[aid] = mv
    # 🔄 Alte Karten (Spieler nicht auf Winter, z. B. nur Chill): jede Karte wird gegen ein Ersatz-Pack getauscht – darin eine zufällige
    # Karte derselben Seltenheit von einem Winter-Spieler (✨ bleibt ✨; alte Monatskarte → zufällige Monatskarte desselben Monats).
    # Gebucht als cardgrant (neue Karte, item "tausch") + cardmoves mit "swap" (alte Karte weg) – also dauerhaft und nur einmal pro Karte.
    import random
    altn = {c["u"] for c in cset if c.get("alt")}
    altm = {c["u"]: c.get("month") for c in special if c.get("alt")}
    curn = sorted(c["u"] for c in cset if not c.get("alt"))
    curm = {}
    for c in special:
        if c.get("kind") == "monat" and not c.get("alt"):
            curm.setdefault(c["month"], []).append(c["u"])
    grants = L.setdefault("cardgrant", {})
    for u in sorted(own):
        for k, n in sorted(own[u].items()):
            cid, tier = (k.rstrip("*").split("|") + ["b"])[:2]
            sh = "*" if k.endswith("*") else ""
            if cid in altn and curn and tier in KARTE_STUFE:
                pool, suf = curn, "|" + tier + sh
            elif cid in altm and curm.get(altm[cid]):
                pool, suf = sorted(curm[altm[cid]]), "|x" + sh
            else:
                continue
            done = sum(1 for g in grants if g.startswith(f"swap:{u}:{k}:"))
            for j in range(done, done + max(0, n)):
                sid = f"swap:{u}:{k}:{j}"
                nk = random.Random(sid).choice(pool) + suf
                grants[sid] = {"u": u, "card": nk, "t": now, "item": "tausch", "was": k}
                moves[sid] = {"u": u, "card": k, "ok": True, "t": now, "swap": 1}
                add(u, k, -1)
                add(u, nk, 1)
                packs.setdefault(u, []).append({"id": sid, "t": now, "item": "tausch", "cards": [nk], "was": k})
                print(f"  🔄 Alte Karte {k} von {u[:8]} → Ersatz-Pack mit {nk}")
    own = {u: {k: n for k, n in d.items() if n > 0} for u, d in own.items()}
    seen = max([a.get("t", 0) for a in acts] + [0])
    feed = sorted((m for m in moves.values() if m.get("ok") and not m.get("swap")), key=lambda m: m.get("t", ""))[-30:]
    for m in feed:
        m["card"] = card_key(m["card"])
    (D / "data" / "cards.json").write_text(json.dumps({"set": cset, "special": list(special), "own": own, "packs": {u: p[-40:] for u, p in packs.items()}, "feed": feed,
                                                       "sell": KARTE_VERKAUF, "stufe": {t: list(v) for t, v in KARTE_STUFE.items()}, "weights": PACK_GEWICHT, "seen": seen, "duelMax": DUELL_MAX},
                                                      ensure_ascii=False, separators=(",", ":")))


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
        elif it == "duell":
            txt = "Karten-Duell verloren gegen " + s.get("gegen", "?")
        elif it == "suchauftrag":
            txt = "Suchauftrag: " + lab.get(k[3:], "Item")
        else:
            txt = "Ausgegeben"
        log.setdefault(s["u"], []).append([s.get("t", ""), -s["preis"], txt])
    out = {u: sorted(v, key=lambda x: x[0])[-300:] for u, v in log.items()}
    (D / "data" / "pointlog.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


def _monday(week):
    y, w = week.split("-W")
    return date.fromisocalendar(int(y), int(w), 1)


def _quest_rewards(D, servers, gut, rewards, today, L=None):
    """Punkte für jede geschaffte Quest, Bonus + Monats-Stempel (Item) für alle 3 an einem Tag, Sammelheft mit dem ersten Stempel."""
    import quests as QU
    V = VERDIENEN
    days = {}  # Tag → Spieler → {Server: [geschafft …]}
    for sv in servers:
        q = _jl(D / "data" / sv["key"] / "quests.json", {})
        for d, done in list((q.get("hist") or {}).items()) + ([(q["day"], q.get("done") or {})] if q.get("day") else []):
            for u, flags in done.items():
                days.setdefault(d, {}).setdefault(u, {})[sv["key"]] = flags
    stamps = {}
    for d in sorted(days):
        qs = QU.for_day(d)
        for u, per in days[d].items():
            union = [any(f[i] for f in per.values() if i < len(f)) for i in range(len(qs))]
            for i, ok in enumerate(union):
                if ok:
                    gut(f"quest:{d}:{u}:{i}", u, V["quest"][qs[i]["tier"]], f"Quest: {qs[i]['label']}")
            if all(union) and union:
                gut(f"questall:{d}:{u}", u, V["quest_alle"], "Alle 3 Tages-Quests geschafft")
                srv = next((k for k, f in per.items() if all(f)), max(per, key=lambda k: sum(per[k])))
                stamps.setdefault((u, d[:7]), []).append((d, srv))
    grants = L.setdefault("cardgrant", {}) if L is not None else {}
    for (u, mo), SL in stamps.items():
        item, sym, mname, col = MONAT[int(mo[5:])]
        y, cap = mo[:4], heft_cap(mo)
        SL = sorted(SL)[:cap]
        if len(SL) >= cap:  # 🏆 Sammelheft voll
            d, srv = SL[-1]
            gut(f"heftvoll:{mo}:{u}", u, V["heft_voll"], f"Sammelheft {mname} {y} voll!")
            grants.setdefault(f"heftcard:{mo}:{u}", {"u": u, "card": f"heft-{y}{mo[5:]}|x", "t": d, "item": "heft"})
            rewards.append({"id": f"heftgold:{mo}:{u}", "u": u, "srv": srv, "day": d, "item": "minecraft:yellow_bundle", "glint": True,
                            "name": f"§6§l★ Goldenes Sammelheft {mname} {y}", "lore": [f"§eAlle {cap} {mname}-Stempel gesammelt!", "§7Ein echtes Sammlerstück."]})
        for nr, (d, srv) in enumerate(SL, 1):
            if nr == 1:
                rewards.append({"id": f"heft:{mo}:{u}", "u": u, "srv": srv, "day": d, "item": "minecraft:bundle", "glint": False,
                                "name": f"{col}{sym} Sammelheft {mname} {y}", "lore": [f"§7Hier passen alle {mname}-Stempel hinein.", f"§7Sammle alle {cap} – dann wird es golden!"]})
            rewards.append({"id": f"stempel:{mo}:{u}:{nr}", "u": u, "srv": srv, "day": d, "item": "minecraft:" + item, "glint": True,
                            "name": f"{col}{sym} {mname}-Stempel Nr. {nr}", "lore": [f"§7Alle Tages-Quests geschafft am {d[8:]}.{d[5:7]}.{y}", f"§8{nr} von {cap}"]})


MEDAILLE = {1: ("minecraft:gold_nugget", "§6§l✪ Gold-Medaille", "§6"), 2: ("minecraft:iron_nugget", "§f§l✪ Silber-Medaille", "§f"),
            3: ("minecraft:copper_nugget", "§c§l✪ Bronze-Medaille", "§c")}


def _boss_weeks(D, k):
    """Alle Boss-Wochen, die man auswerten kann: abgeschlossene Wochen (history) + die laufende Woche, sobald der Boss besiegt ist
    (dann gibt's die Belohnungen sofort statt erst am Montag)."""
    b = _jl(D / "data" / k / "boss.json", {})
    hs = list(b.get("history") or [])
    if b.get("defeated") and b.get("week") and not any(h.get("week") == b["week"] for h in hs):
        hs.append({x: b.get(x) for x in ("week", "start", "key", "name", "emoji", "hp", "total", "dmg", "defeated", "killer", "names")})
    return hs


def _boss_loot(D, L, servers, rewards, today=None):
    """Nach jeder Boss-Woche: Medaillen für die Top 3 (Gold/Silber/Bronze) und eine Teilnahme-Urkunde für alle anderen, die Schaden gemacht haben.
    Merkt sich alles dauerhaft in points.json → medals (für die Vitrine im Profil) und schreibt docs/data/medals.json."""
    med = L.setdefault("medals", {})
    pack = set((_jl(D / "pack" / "pack.json", {}) or {}).get("bosses") or [])  # Bosse mit eigenem Medaillen-Bild im Ressourcenpaket
    again = ((_jl(D / "overrides.json", {}).get("boss") or {}).get("reissue") or {})  # Admin: „neu verteilen“ → neue IDs → die Mod gibt sie nochmal
    for sv in servers:
        k, nm = sv["key"], sv["name"]
        for h in _boss_weeks(D, k):
            key = f"{k}:{h['week']}"
            rk = sorted((h.get("dmg") or {}).items(), key=lambda x: -x[1])
            if key not in med and rk:
                med[key] = {"srv": k, "week": h["week"], "boss": h.get("name", "Boss"), "emoji": h.get("emoji", "👹"), "bkey": h.get("key", ""),
                            "won": bool(h.get("defeated")), "rk": rk, "day": (today.isoformat() if today and h.get("defeated") else None)}  # Tag, an dem es die Belohnung gab
            m = med.get(key)
            if not m:
                continue
            day = (m.get("day") or _monday(m["week"]).isoformat())
            kw = f"KW {int(m['week'][-2:])} · {m['week'][:4]} · {nm}"
            res = "§a✔ Boss besiegt" if m["won"] else "§c✘ Boss ist entkommen"
            look = (lambda t: {"model": f"livestats:{m['bkey']}_{t}"}) if m.get("bkey") in pack else (lambda t: {})
            rn = f":r{int(again[key])}" if str(again.get(key, "")).isdigit() and int(again[key]) > 0 else ""
            for i, (u, v) in enumerate(m["rk"]):
                if i < 3:
                    it, name, col = MEDAILLE[i + 1]
                    rewards.append({"id": f"medaille:{key}:{u}{rn}", "u": u, "srv": k, "day": day, "item": it, "glint": True, "name": f"{name}: {m['boss']}",
                                    "lore": [f"{col}Platz {i + 1} gegen {m['boss']}", f"§7{kw}", f"§7Schaden: {v:,}".replace(",", "."), res],
                                    **look(("gold", "silber", "bronze")[i])})
                else:
                    rewards.append({"id": f"urkunde:{key}:{u}{rn}", "u": u, "srv": k, "day": day, "item": "minecraft:paper", "glint": False,
                                    "name": f"§e✎ Teilnahme-Urkunde: {m['boss']}",
                                    "lore": [f"§7Hat tapfer gegen {m['boss']} gekämpft", f"§7{kw}", f"§7Schaden: {v:,}".replace(",", "."), res],
                                    **look("urkunde")})
    by = {}
    for m in med.values():
        for i, (u, v) in enumerate(m["rk"]):
            by.setdefault(u, []).append({"srv": m["srv"], "week": m["week"], "boss": m["boss"], "emoji": m["emoji"], "bkey": m.get("bkey", ""),
                                         "place": i + 1 if i < 3 else 0, "dmg": v, "won": m["won"]})
    (D / "data" / "medals.json").write_text(json.dumps(by, ensure_ascii=False, separators=(",", ":")))


def _season_fix(L, mo, earned, spent, bal):
    """Einmal pro Monat nach einer Änderung der Season-Belohnungen (SEASON_VERSION): zu viel Vergebenes zurückholen, soweit es geht.
    Punkte: auf den neuen Wert der Stufe senken (Kontostand darf dabei unter 0 gehen). Packs auf Stufen, die jetzt keine Packs mehr sind:
    wegnehmen, wenn mit den Karten daraus noch nichts passiert ist (nicht verschenkt/verkauft/getauscht); sonst bleiben sie."""
    fix = L.setdefault("seasonfix", {})
    if fix.get(mo, {}).get("v", 1) >= SEASON_VERSION:
        return
    log = {"v": SEASON_VERSION, "punkte": {}, "packs": [], "packs_bleiben": []}
    pre = f"season:{mo}:"
    red = {}
    for k, e in earned.items():  # Punkte-Stufen auf den neuen Wert
        if not k.startswith(pre) or k.count(":") != 3:
            continue
        art, val = season_reward(int(k.split(":")[-1]))
        val = val if art == "punkte" else 0  # (z. B. Stufe 2: in Version 2 kurz 10 ⭐, jetzt wieder ein Pack)
        if e["p"] > val:
            red.setdefault(e["u"], []).append((k, e["p"] - val))
    for u, lst in red.items():  # ganz zurückholen – der Kontostand darf dabei auch unter 0 gehen
        taken = 0
        for k, d in sorted(lst):
            earned[k]["p"] -= d
            earned[k]["txt"] += " (angepasst)"
            taken += d
        if taken:
            bal[u] = bal.get(u, 0) - taken
            log["punkte"][u] = taken
    moves = L.get("cardmoves", {})
    for k in [k for k in spent if k.startswith(pre) and k.count(":") == 3]:
        s = spent[k]
        art, _v = season_reward(int(k.split(":")[-1]))
        if s.get("grant") != "season" or s.get("item") != "pack" or art == "pack":
            continue
        mine = {c.rstrip("*") for c in s.get("cards") or []}
        used = any(m.get("u") == s["u"] and str(m.get("card", "")).rstrip("*") in mine for m in moves.values())  # Karte daraus schon weitergegeben → Pack bleibt
        if used:
            log["packs_bleiben"].append(k)
            continue
        del spent[k]
        log["packs"].append(k)
    fix[mo] = log
    print(f"  🎟️ Season {mo} angepasst: {sum(log['punkte'].values())} Punkte zurückgeholt, {len(log['packs'])} Packs weggenommen, {len(log['packs_bleiben'])} Packs bleiben (schon benutzt)")


def _season(D, L, servers, today, earned, spent, bal, owned, cset, now):
    """🎟️ Season-Pass des aktuellen Monats: XP aus dem Punkte-Kassenbuch + Spielzeit, 30 Stufen, Belohnungen werden automatisch gutgeschrieben."""
    start = max(today, SEASON_START).replace(day=1)
    mo = start.strftime("%Y-%m")
    nm, em, col, t10, t30 = SEASONS[start.month]
    upcoming = today < SEASON_START
    end = (start.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    xp = {}
    if not upcoming:
        for k, e in earned.items():
            if not str(e.get("t", "")).startswith(mo):
                continue
            pre = k.split(":")[0] + ":"
            x = SEASON_XP.get(pre, 0)
            if pre == "quest:":
                try:
                    x = SEASON_XP_QUEST[int(k.split(":")[-1])]
                except (ValueError, IndexError):
                    x = 30
            elif pre == "chal:":
                x = SEASON_XP_CHAL.get(e["p"], 20)
            if x:
                xp[e["u"]] = xp.get(e["u"], 0) + x
        for sv in servers:  # Spielzeit seit Monatsanfang
            mon = _jl(D / "data" / sv["key"] / "months.json", {}).get(mo) or {}
            for p in (_jl(D / "data" / sv["key"] / "stats.json", {}) or {}).get("players", []):
                if p["uuid"] in mon:
                    h = max(0, p.get("minutes", 0) - mon[p["uuid"]].get("minutes", 0)) / 60
                    xp[p["uuid"]] = xp.get(p["uuid"], 0) + int(h * SEASON_XP_STUNDE)
        for m in L.get("medals", {}).values():  # beim Boss mitgemacht (auch wenn er entkommen ist)
            if (m.get("day") or _monday(m["week"]).isoformat())[:7] == mo:  # zählt im Monat, in dem es die Belohnung gab
                for u, _v in m["rk"]:
                    xp[u] = xp.get(u, 0) + SEASON_XP_BOSS_DABEI
    lvl = {u: min(SEASON_STUFEN, x // SEASON_XP_STUFE) for u, x in xp.items()}
    if not upcoming:
        _season_fix(L, mo, earned, spent, bal)
    ym = mo.replace("-", "")
    rew = []
    for i in range(1, SEASON_STUFEN + 1):
        art, val = season_reward(i)
        label = {"punkte": f"⭐ {val} Punkte", "pack": "🃏 Kartenpack", "pack_gold": "✨ Gold-Pack", "titel": f"🏷️ Titel „{t10} {start.year}“",
                 "rahmen": f"🖼️ {em} Season-Rahmen", "effekt": f"✨ {em} Season-Glanz für deinen Namen",
                 "champion": f"👑 Titel „{t30} {start.year}“ + Gold-Pack + Champion-Karte"}[art]
        rew.append({"lvl": i, "art": art, "label": label})
        for u, lv in lvl.items():
            if lv < i:
                continue
            key = f"season:{mo}:{u}:{i}"
            if art == "champion":  # 👑 Champion-Karte (Sonderkarte, nur für Stufe 30)
                L.setdefault("cardgrant", {}).setdefault(f"champ:{mo}:{u}", {"u": u, "card": f"champ-{ym}|x", "t": now, "item": "champ"})
            if art == "punkte":
                if key not in earned and key not in spent:  # (früher war hier evtl. ein Pack – dann keine Punkte extra)
                    earned[key] = {"u": u, "p": val, "txt": f"{nm} Stufe {i}", "t": now}
                    bal[u] = bal.get(u, 0) + val
                continue
            grants = {"pack": [("pack", True)], "pack_gold": [("pack_gold", True)], "titel": [(f"t_s{ym}a", False)], "rahmen": [(f"r_s{ym}", False)],
                      "effekt": [(f"e_s{ym}", False)], "champion": [(f"t_s{ym}c", False), ("pack_gold", True)]}[art]
            if key in spent and spent[key].get("item") != grants[0][0]:  # Stufe hatte früher eine andere Belohnung (z. B. Pack auf 25) → neue zusätzlich
                key = f"{key}:neu"
            if key in spent:
                continue
            for j, (item, is_pack) in enumerate(grants):
                kk = key if j == 0 else f"{key}:{j}"
                spent[kk] = {"u": u, "item": item, "preis": 0, "ok": True, "t": now, "grant": "season"}
                if is_pack and cset:
                    spent[kk]["cards"] = draw_pack(cset, kk, PACKS.get(item))
                elif not is_pack:
                    owned.setdefault(u, set()).add(item)
    past = L.setdefault("seasons", {})
    if xp and not upcoming:
        past[mo] = sorted(xp, key=lambda u: -xp[u])[:3]
    (D / "data" / "season.json").write_text(json.dumps({"month": mo, "name": nm, "emoji": em, "color": col, "start": start.isoformat(), "end": end.isoformat(),
                                                        "upcoming": upcoming, "per": SEASON_XP_STUFE, "max": SEASON_STUFEN, "rewards": rew, "xp": xp,
                                                        "rules": [["⏱️ Spielzeit", f"{SEASON_XP_STUNDE} XP pro Stunde"], ["📅 Jeden Tag online", "15 XP"],
                                                                  ["📜 Tages-Quest", "30 / 40 / 60 XP (leicht / mittel / schwer)"], ["✅ Alle 3 Quests", "+40 XP"],
                                                                  ["👹 Beim Boss mitgemacht", f"{SEASON_XP_BOSS_DABEI} XP · besiegt +50 · Top 3 +40"],
                                                                  ["🎯 Wochen-Challenge", "Platz 1: 80 · 2: 50 · 3: 30 · dabei: 20 XP"],
                                                                  ["🏆 Turnier gewonnen", "80 XP"], ["🎱 Bingo", "40 XP"], ["🔥 Serien", "30 XP"]],
                                                        "past": past}, ensure_ascii=False, separators=(",", ":")))


def apply(D, servers, today):
    """Bucht neue Punkte und Käufe und schreibt Kontostand + Ausrüstung in jede stats.json."""
    lp = D / "data" / "points.json"
    L = _jl(lp, {"earned": {}, "spent": {}})
    earned, spent = L.setdefault("earned", {}), L.setdefault("spent", {})
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    V = VERDIENEN
    for a in season_items(max(today, SEASON_START)):  # exklusive Season-Artikel (nicht kaufbar)
        ITEM[a[0]] = {"id": a[0], "art": a[1], "name": a[2], "preis": 0, "wert": a[4], "buy": False}
    rewards = []  # Items, die die Mod im Spiel verteilt (Stempel, Sammelheft, Medaillen, Urkunden)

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
    for sv in servers:  # 👹 Community-Boss besiegt – sofort, nicht erst am Montag
        k, nm = sv["key"], sv["name"]
        for h in _boss_weeks(D, k):
            if not h.get("defeated"):
                continue
            rk = sorted((h.get("dmg") or {}).items(), key=lambda x: -x[1])
            for i, (u, v) in enumerate(rk):
                gut(f"boss:{k}:{h['week']}:{u}", u, V["boss"], f"{h.get('name', 'Boss')} besiegt ({nm})")
                if i < len(V["boss_top"]):
                    gut(f"bosstop:{k}:{h['week']}:{u}", u, V["boss_top"][i], f"Platz {i + 1} beim Schaden gegen {h.get('name', 'den Boss')}")
            if h.get("killer"):
                gut(f"bosskill:{k}:{h['week']}", h["killer"], V["boss_kill"], f"Letzter Treffer gegen {h.get('name', 'den Boss')}")
    _quest_rewards(D, servers, gut, rewards, today, L)
    _boss_loot(D, L, servers, rewards, today)
    for m in L.get("medals", {}).values():  # 👹 Boss-Karten: jeder, der beim besiegten Boss mitgemacht hat; der Beste bekommt die Glitzer-Version
        if m.get("won") and m.get("bkey"):
            for i, (u, _v) in enumerate(m["rk"]):
                L.setdefault("cardgrant", {}).setdefault(f"bosscard:{m['srv']}:{m['week']}:{u}", {"u": u, "card": f"boss-{m['bkey']}|x" + ("*" if i == 0 else ""),
                                                                                                    "t": m.get("day") or _monday(m["week"]).isoformat(), "item": "boss"})
    for mon, rk, game in _tour_winners(D, servers, today):
        gut(f"tour:{mon}", rk[0], V["turnier"], f"Turnier der Woche gewonnen ({game})")
        if mon >= TOUR_PLATZ_AB.isoformat():
            for i, u in enumerate(rk[1:3]):
                gut(f"tourplatz:{mon}:{i + 2}", u, V["turnier_platz"][i], f"Turnier der Woche: Platz {i + 2} ({game})")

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
    cset = card_set(D, servers, set(L.get("cardstart", {})))
    cpack = [c for c in cset if not c.get("alt")]  # nur aktuelle Winter-Spieler kommen in Packs
    try:
        mcards = month_cards(D, L, servers, today)
    except Exception as e:
        print("Monatskarten nicht berechnet:", e)
        mcards = []
    cur_month = [c["u"] for c in mcards if c["month"] == today.strftime("%Y-%m") and not c.get("alt")]
    buys = sorted((b for m in md for b in (m.get("buys") or []) if isinstance(b, dict)), key=lambda b: b.get("t", 0))
    for b in buys:
        bid, u, it = str(b.get("id", "")), str(b.get("u", "")), ITEM.get(ALIAS.get(b.get("item"), b.get("item")))
        if not bid or bid in spent or not it:
            continue
        sold = sum(it["id"] in o for o in owned.values())
        pack = it["art"] == "pack"
        ok = it.get("buy", True) and (pack or it["id"] not in owned.get(u, set())) and bal.get(u, 0) >= it["preis"] and sold < MAX.get(it["id"], 10 ** 9) and (not pack or bool(cpack))
        spent[bid] = {"u": u, "item": it["id"], "preis": it["preis"], "ok": ok, "t": now}
        if ok:
            bal[u] = bal.get(u, 0) - it["preis"]
            if pack:
                spent[bid]["cards"] = draw_pack(cpack, bid, PACKS.get(it["id"]), cur_month)
            else:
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
    # ⚔️ Karten-Duelle: der Verlierer zahlt dem Gewinner den Einsatz (keine neuen Punkte). Hat er nicht genug, gilt das Duell nicht.
    duels = sorted((d for m in md for d in (m.get("duels") or []) if isinstance(d, dict) and d.get("st") == "done"), key=lambda d: d.get("td", 0))
    for d in duels:
        did = str(d.get("id", ""))
        if not did or f"duel:{did}" in spent:
            continue
        win, lose = d["win"], (d["to"] if d["win"] == d["u"] else d["u"])
        stake = int(d.get("stake", 0))
        ok = 0 < stake <= DUELL_MAX and bal.get(lose, 0) >= stake
        names = {d["u"]: d.get("name", "?"), d["to"]: d.get("toName", "?")}
        spent[f"duel:{did}"] = {"u": lose, "item": "duell", "preis": stake, "ok": ok, "t": now, "gegen": names.get(win, "?")}
        if ok:
            bal[lose] = bal.get(lose, 0) - stake
            earned[f"duelwin:{did}"] = {"u": win, "p": stake, "txt": f"Karten-Duell gegen {names.get(lose, '?')} gewonnen", "t": now}
            bal[win] = bal.get(win, 0) + stake
    try:
        _season(D, L, servers, today, earned, spent, bal, owned, cpack, now)
    except Exception as e:
        print("Season nicht berechnet:", e)
    rewards = [r for r in rewards if r.get("day", "9999") >= (today - timedelta(days=45)).isoformat()]
    (D / "data" / "rewards.json").write_text(json.dumps({"items": rewards}, ensure_ascii=False, separators=(",", ":")))
    try:
        cards(D, L, md, cset, earned, spent, bal, now, special_cards(today) + mcards)
    except Exception as e:
        print("Sammelkarten nicht berechnet:", e)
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
            st["shopSeen"] = max([b.get("t", 0) for b in buys + gifts + bets] + [d.get("td", 0) for d in duels] + [o.get("tb", 0) for m in md for o in m.get("market") or [] if o.get("st") == "sold"]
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
