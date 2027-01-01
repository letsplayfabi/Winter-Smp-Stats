"""🎨 Baut das Ressourcenpaket docs/pack/livestats-pack.zip: Boss-Medaillen (Gold/Silber/Bronze) und Teilnahme-Urkunden
sehen im Spiel aus wie der Boss auf der Website (Pixelbilder aus BOSSART in docs/index.html).

So funktioniert's: Die Mod gibt Medaillen wie bisher als Gold-/Eisen-/Kupfer-Nugget bzw. Papier, aber mit
custom_model_data "livestats:<boss>_<gold|silber|bronze|urkunde>". Das Paket ersetzt genau diese Items – alle anderen
Nuggets/Papier bleiben normal, und wer das Paket nicht lädt, sieht einfach weiter die normalen Items.

Neu bauen (z. B. nach einem neuen Boss in BOSSART):  python make_pack.py
Die Datei bleibt bei gleichem Inhalt Byte für Byte gleich (gleiche SHA-1 → Spieler laden sie nicht jedes Mal neu).
"""
import hashlib
import io
import json
import math
import re
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
OUT = ROOT / "docs" / "pack"
S = 64  # Texturgröße (64×64 – Boss-Pixel 3× vergrößert)
RANG = {  # Name → (Basis-Item, Rand hell, Rand mittel, Rand dunkel, Hintergrund innen)
    "gold": ("gold_nugget", (255, 240, 150), (245, 190, 40), (160, 105, 10), (96, 74, 34)),
    "silber": ("iron_nugget", (255, 255, 255), (200, 208, 218), (110, 120, 134), (64, 76, 96)),
    "bronze": ("copper_nugget", (250, 190, 140), (205, 120, 65), (120, 60, 28), (88, 54, 38)),
}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def boss_art():
    s = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    return json.loads(re.search(r"const BOSSART=(\{.*?\});\n", s).group(1))


def art(img, pal, rows, x0, y0, k, clip=None, halo=None):
    px = img.load()
    if halo:  # heller Schein um das Bild, damit dunkle Bosse (Spinne, Wither, Drache) gut sichtbar sind
        on = {(x0 + x * k + dx, y0 + y * k + dy) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "." for dy in range(k) for dx in range(k)}
        for (X, Y) in on:
            for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                q = (X + ox, Y + oy)
                if q not in on and 0 <= q[0] < img.width and 0 <= q[1] < img.height and (clip is None or clip(*q)):
                    r, g, b, a = px[q]
                    px[q] = (min(255, r + halo), min(255, g + halo), min(255, b + halo), a)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == ".":
                continue
            col = hexrgb(pal[c]) + (255,)
            for dy in range(k):
                for dx in range(k):
                    X, Y = x0 + x * k + dx, y0 + y * k + dy
                    if 0 <= X < img.width and 0 <= Y < img.height and (clip is None or clip(X, Y)):
                        px[X, Y] = col


def medaille(pal, rows, rang):
    _it, hell, mittel, dunkel, bg = RANG[rang]
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = img.load()
    c = (S - 1) / 2
    R = S / 2 - 0.5
    for y in range(S):
        for x in range(S):
            d = math.hypot(x - c, y - c)
            if d > R:
                continue
            if d > R - 1.2:  # Außenkante
                px[x, y] = dunkel + (255,)
            elif d > R - 6:  # Metallrand: oben links hell, unten rechts dunkel, mit kleinen Kerben
                t = ((c - x) + (c - y)) / (2 * R)  # -1 … 1
                base = tuple(int(m + (h - m) * max(0, t) * 1.4 + (d2 - m) * max(0, -t) * 1.1) for m, h, d2 in zip(mittel, hell, dunkel))
                ang = math.degrees(math.atan2(y - c, x - c)) % 30
                if d > R - 4 and d < R - 2.5 and ang < 3:
                    base = tuple(max(0, v - 45) for v in base)
                px[x, y] = tuple(min(255, max(0, v)) for v in base) + (255,)
            elif d > R - 7.2:  # Innenkante
                px[x, y] = dunkel + (255,)
            else:  # Hintergrund mit leichtem Licht von oben
                f = 1 + 0.35 * (1 - y / S)
                px[x, y] = tuple(min(255, int(v * f)) for v in bg) + (255,)
    inner = R - 7.2
    art(img, pal, rows, (S - 36) // 2, (S - 36) // 2 + 1, 3, clip=lambda X, Y: math.hypot(X - c, Y - c) < inner, halo=38)
    # Glanzpunkt oben links auf dem Rand
    for (x, y) in ((16, 9), (17, 9), (15, 10), (14, 11), (13, 12)):
        px[x, y] = (255, 255, 255, 255)
    return img


def urkunde(pal, rows):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    papier, rand, rolle, tinte = (243, 230, 196), (176, 140, 90), (214, 190, 140), (120, 90, 55)
    d.rectangle([8, 7, 55, 56], fill=papier, outline=rand)
    for y0 in (3, 53):  # Rollen oben und unten
        d.rounded_rectangle([5, y0, 58, y0 + 7], radius=3, fill=rolle, outline=rand)
        d.line([8, y0 + 2, 55, y0 + 2], fill=(236, 218, 176))
    art(img, pal, rows, 20, 12, 2)  # Boss 24×24
    for i, y in enumerate((40, 44, 48)):  # Schrift
        d.line([14, y, 49 - (10 if i == 2 else 0), y], fill=tinte)
    d.ellipse([41, 43, 52, 54], fill=(185, 28, 28), outline=(120, 15, 15))  # Siegel
    d.point([(44, 45), (45, 45)], fill=(239, 90, 90))
    return img


def png(img):
    b = io.BytesIO()
    img.save(b, "PNG", optimize=True)
    return b.getvalue()


def build():
    A = boss_art()
    files = {}
    cases = {it: [] for it, *_ in RANG.values()}
    cases["paper"] = []
    for key, (pal, rows) in sorted(A.items()):
        for rang, (it, *_r) in RANG.items():
            n = f"{key}_{rang}"
            files[f"assets/livestats/textures/item/{n}.png"] = png(medaille(pal, rows, rang))
            files[f"assets/livestats/models/item/{n}.json"] = json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"livestats:item/{n}"}}, indent=1)
            cases[it].append({"when": f"livestats:{n}", "model": {"type": "minecraft:model", "model": f"livestats:item/{n}"}})
        n = f"{key}_urkunde"
        files[f"assets/livestats/textures/item/{n}.png"] = png(urkunde(pal, rows))
        files[f"assets/livestats/models/item/{n}.json"] = json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"livestats:item/{n}"}}, indent=1)
        cases["paper"].append({"when": f"livestats:{n}", "model": {"type": "minecraft:model", "model": f"livestats:item/{n}"}})
    for it, cs in cases.items():  # nur Items MIT unserer Kennung werden ersetzt – alles andere bleibt Vanilla
        files[f"assets/minecraft/items/{it}.json"] = json.dumps({"model": {"type": "minecraft:select", "property": "minecraft:custom_model_data", "index": 0,
                                                                       "cases": cs, "fallback": {"type": "minecraft:model", "model": f"minecraft:item/{it}"}}}, indent=1)
    # 69 = 1.21.9/1.21.10 (Chill), 26.3 (Winter) ≈ 97 – nach oben offen
    files["pack.mcmeta"] = json.dumps({"pack": {"description": "LiveStats: Boss-Medaillen im Look der Website", "min_format": 69, "max_format": 199}}, indent=1)
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.alpha_composite(medaille(*A.get("frost", next(iter(A.values()))), "gold"))
    files["pack.png"] = png(icon)
    OUT.mkdir(parents=True, exist_ok=True)
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            zi = zipfile.ZipInfo(name, date_time=(2027, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            data = files[name]
            z.writestr(zi, data if isinstance(data, bytes) else data.encode("utf-8"))
    data = b.getvalue()
    (OUT / "livestats-pack.zip").write_bytes(data)
    sha1 = hashlib.sha1(data).hexdigest()
    (OUT / "pack.json").write_text(json.dumps({"file": "pack/livestats-pack.zip", "sha1": sha1, "bytes": len(data), "bosses": sorted(A)}, indent=1))
    print(f"Ressourcenpaket: {len(files)} Dateien, {len(data) // 1024} KB, SHA-1 {sha1}")
    return files


if __name__ == "__main__":
    build()
