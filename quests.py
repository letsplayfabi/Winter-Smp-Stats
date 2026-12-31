"""📜 Tägliche Quests: jeden Tag 3 Aufgaben (leicht, mittel, schwer), gezählt aus den echten Minecraft-Statistiken.

Jede Quest: (ID, Text mit {n}, Statistik-Quelle, Teiler, [leicht, mittel, schwer]); 0 = gibt es in dieser Stufe nicht.
Quelle = Liste von (Kategorie, [Schlüssel …]) – die Werte werden zusammengezählt. Gleiche Regeln nutzt die Mod für /quests (live).
Neue Quests einfach unten anhängen.
"""
import random

LOGS = ["oak_log", "spruce_log", "birch_log", "jungle_log", "acacia_log", "dark_oak_log", "mangrove_log", "cherry_log", "pale_oak_log", "crimson_stem", "warped_stem"]
STONE = ["stone", "deepslate", "andesite", "diorite", "granite", "tuff", "cobblestone", "cobbled_deepslate", "calcite"]
CROPS = ["wheat", "carrots", "potatoes", "beetroots"]
FOODS = ["apple", "golden_apple", "bread", "carrot", "golden_carrot", "baked_potato", "beetroot", "cooked_beef", "cooked_porkchop", "cooked_chicken",
         "cooked_mutton", "cooked_rabbit", "cooked_cod", "cooked_salmon", "melon_slice", "sweet_berries", "glow_berries", "cookie", "pumpkin_pie",
         "mushroom_stew", "rabbit_stew", "beetroot_soup", "suspicious_stew", "dried_kelp", "honey_bottle", "chorus_fruit", "cake"]


def _m(cat, keys):
    return [("minecraft:" + cat, ["minecraft:" + k for k in keys])]


POOL = [
    ("holz", "Baue {n} Holzstämme ab", _m("mined", LOGS), 1, [32, 96, 256]),
    ("stein", "Baue {n} Stein ab (Tiefenschiefer, Granit … zählen auch)", _m("mined", STONE), 1, [128, 512, 1500]),
    ("kohle", "Baue {n} Kohleerz ab", _m("mined", ["coal_ore", "deepslate_coal_ore"]), 1, [16, 48, 120]),
    ("eisen", "Baue {n} Eisenerz ab", _m("mined", ["iron_ore", "deepslate_iron_ore"]), 1, [8, 24, 64]),
    ("diamant", "Finde {n} Diamanterz", _m("mined", ["diamond_ore", "deepslate_diamond_ore"]), 1, [0, 3, 10]),
    ("zombie", "Besiege {n} Zombies", _m("killed", ["zombie", "zombie_villager", "husk", "drowned"]), 1, [5, 15, 40]),
    ("skelett", "Besiege {n} Skelette", _m("killed", ["skeleton", "stray", "bogged"]), 1, [5, 15, 40]),
    ("creeper", "Besiege {n} Creeper", _m("killed", ["creeper"]), 1, [3, 10, 25]),
    ("spinne", "Besiege {n} Spinnen", _m("killed", ["spider", "cave_spider"]), 1, [5, 15, 40]),
    ("monster", "Besiege {n} Monster", _m("custom", ["mob_kills"]), 1, [10, 40, 100]),
    ("angeln", "Fang {n} Fische (Angel)", _m("custom", ["fish_caught"]), 1, [3, 10, 25]),
    ("zucht", "Züchte {n} Tiere", _m("custom", ["animals_bred"]), 1, [4, 12, 30]),
    ("handel", "Handle {n}× mit Dorfbewohnern", _m("custom", ["traded_with_villager"]), 1, [3, 10, 25]),
    ("laufen", "Lauf {n} km (gehen oder sprinten)", _m("custom", ["walk_one_cm", "sprint_one_cm"]), 100000, [1, 3, 8]),
    ("springen", "Spring {n}×", _m("custom", ["jump"]), 1, [100, 300, 800]),
    ("schlafen", "Schlaf {n}× in einem Bett", _m("custom", ["sleep_in_bed"]), 1, [1, 0, 0]),
    ("verzaubern", "Verzaubere {n} Gegenstände", _m("custom", ["enchant_item"]), 1, [1, 3, 8]),
    ("ernte", "Ernte {n} Feldfrüchte (Weizen, Karotten, Kartoffeln, Rote Bete)", _m("mined", CROPS), 1, [32, 96, 250]),
    ("sand", "Baue {n} Sand ab", _m("mined", ["sand", "red_sand"]), 1, [32, 128, 320]),
    ("nether", "Baue {n} Netherrack ab", _m("mined", ["netherrack"]), 1, [64, 256, 640]),
    ("schaden", "Teile {n} Schaden aus", _m("custom", ["damage_dealt"]), 10, [100, 400, 1200]),
    ("essen", "Iss {n}× etwas", _m("used", FOODS), 1, [10, 30, 60]),
    ("fackeln", "Stelle {n} Fackeln her", _m("crafted", ["torch"]), 1, [32, 128, 320]),
    ("brot", "Backe {n} Brote", _m("crafted", ["bread"]), 1, [5, 16, 40]),
]
BY_ID = {q[0]: q for q in POOL}
TIERS = ["leicht", "mittel", "schwer"]


def for_day(day):
    """Die 3 Quests eines Tages (für alle Server gleich): [{id, label, n, tier, src, div}]."""
    rng = random.Random("quests:" + day)
    order = POOL[:]
    rng.shuffle(order)
    out, used = [], set()
    for t in range(3):
        q = next(q for q in order if q[0] not in used and q[4][t] > 0)
        used.add(q[0])
        out.append({"id": q[0], "label": q[1].format(n=q[4][t]), "n": q[4][t], "tier": t, "src": [[c, k] for c, k in q[2]], "div": q[3]})
    return out


def value(raw, q):
    s = raw.get("stats", {})
    return sum(s.get(c, {}).get(k, 0) for c, keys in q["src"] for k in keys) / q["div"]
