"""Echte Weltkarte: liest Minecraft-Region-Dateien (.mca) und zeichnet pro Region eine 512×512-Kachel (1 Pixel = 1 Block).

Braucht nur Pillow. Ergebnis: docs/map/overworld/r.X.Z.png + docs/map/index.json
"""
import io, json, re, struct, zlib, gzip
from datetime import datetime, timezone

# ---------- Mini-NBT-Leser ----------
def _nbt(b, pos, t):
    if t == 1: return struct.unpack_from(">b", b, pos)[0], pos + 1
    if t == 2: return struct.unpack_from(">h", b, pos)[0], pos + 2
    if t == 3: return struct.unpack_from(">i", b, pos)[0], pos + 4
    if t == 4: return struct.unpack_from(">q", b, pos)[0], pos + 8
    if t == 5: return struct.unpack_from(">f", b, pos)[0], pos + 4
    if t == 6: return struct.unpack_from(">d", b, pos)[0], pos + 8
    if t == 7:
        n = struct.unpack_from(">i", b, pos)[0]; pos += 4
        return b[pos:pos + n], pos + n
    if t == 8:
        n = struct.unpack_from(">H", b, pos)[0]; pos += 2
        return b[pos:pos + n].decode("utf-8", "replace"), pos + n
    if t == 9:
        et, n = struct.unpack_from(">bi", b, pos); pos += 5
        out = []
        for _ in range(n):
            v, pos = _nbt(b, pos, et); out.append(v)
        return out, pos
    if t == 10:
        d = {}
        while True:
            tt = b[pos]; pos += 1
            if tt == 0: return d, pos
            n = struct.unpack_from(">H", b, pos)[0]; pos += 2
            name = b[pos:pos + n].decode("utf-8", "replace"); pos += n
            d[name], pos = _nbt(b, pos, tt)
    if t == 11:
        n = struct.unpack_from(">i", b, pos)[0]; pos += 4
        return list(struct.unpack_from(f">{n}i", b, pos)), pos + 4 * n
    if t == 12:
        n = struct.unpack_from(">i", b, pos)[0]; pos += 4
        return list(struct.unpack_from(f">{n}q", b, pos)), pos + 8 * n
    raise ValueError(f"NBT-Typ {t}")


def read_nbt(b):
    t = b[0]
    n = struct.unpack_from(">H", b, 1)[0]
    return _nbt(b, 3 + n, t)[0]


DIAG = {}
VERSION = 5  # erhöhen, wenn sich der Leser ändert → alle Regionen werden neu versucht


def chunks(region):
    """Liefert (lokales cx, cz, NBT) für jeden gespeicherten Chunk einer Region-Datei."""
    for i in range(1024):
        off = int.from_bytes(region[i * 4:i * 4 + 3], "big")
        if not off or off * 4096 + 5 > len(region):
            continue
        p = off * 4096
        ln, comp = struct.unpack_from(">ib", region, p)
        data = region[p + 5:p + 4 + ln]
        DIAG.setdefault("kompression", set()).add(comp)
        try:
            raw = zlib.decompress(data) if comp == 2 else gzip.decompress(data) if comp == 1 else data if comp == 3 else None
            if raw is None:
                DIAG["unbekannte_kompression"] = DIAG.get("unbekannte_kompression", 0) + 1
                continue
            yield i % 32, i // 32, read_nbt(raw)
        except Exception as e:
            DIAG["lesefehler"] = repr(e)[:120]
            continue


def _unpack(longs, bits, count):
    """Gepackte Werte (seit 1.16 ohne Überlappung) auslesen."""
    per, mask, out = 64 // bits, (1 << bits) - 1, []
    for L in longs:
        L &= 0xFFFFFFFFFFFFFFFF
        for k in range(per):
            out.append((L >> (k * bits)) & mask)
            if len(out) == count:
                return out
    return out + [0] * (count - len(out))


# ---------- Farben ----------
EXACT = {
    "grass_block": (110, 160, 70), "dirt": (134, 96, 67), "coarse_dirt": (119, 85, 59), "podzol": (91, 63, 24), "mycelium": (111, 99, 105),
    "sand": (219, 207, 163), "red_sand": (190, 102, 33), "gravel": (131, 127, 126), "clay": (160, 166, 179), "mud": (60, 57, 61),
    "stone": (125, 125, 125), "andesite": (136, 136, 137), "diorite": (188, 188, 188), "granite": (149, 103, 86), "deepslate": (80, 80, 82),
    "tuff": (108, 109, 102), "calcite": (223, 224, 220), "cobblestone": (122, 122, 122), "mossy_cobblestone": (110, 118, 94), "bedrock": (85, 85, 85),
    "water": (52, 92, 196), "lava": (207, 92, 20), "ice": (145, 183, 253), "packed_ice": (141, 180, 250), "blue_ice": (116, 167, 253),
    "snow": (249, 254, 254), "snow_block": (249, 254, 254), "powder_snow": (248, 253, 253),
    "netherrack": (97, 38, 38), "obsidian": (21, 18, 30), "glass": (190, 220, 230), "moss_block": (89, 109, 45), "moss_carpet": (89, 109, 45),
    "dirt_path": (148, 122, 65), "farmland": (102, 65, 36), "sugar_cane": (148, 192, 101), "lily_pad": (32, 128, 48), "kelp": (60, 110, 50),
    "seagrass": (40, 100, 60), "tall_seagrass": (40, 100, 60), "pumpkin": (198, 118, 24), "melon": (111, 145, 30), "cactus": (85, 127, 43),
    "hay_block": (166, 136, 38), "bookshelf": (117, 94, 59), "terracotta": (152, 94, 67), "bricks": (151, 98, 83), "torch": (255, 216, 100),
    "cherry_leaves": (229, 172, 194), "mangrove_roots": (74, 59, 38), "mud_bricks": (137, 103, 79), "end_stone": (219, 222, 158),
}
COLORS = {"white": (233, 236, 236), "orange": (240, 118, 19), "magenta": (189, 68, 179), "light_blue": (58, 175, 217), "yellow": (248, 197, 39),
          "lime": (112, 185, 25), "pink": (237, 141, 172), "gray": (62, 68, 71), "light_gray": (142, 142, 134), "cyan": (21, 137, 145),
          "purple": (121, 42, 172), "blue": (53, 57, 157), "brown": (114, 71, 40), "green": (84, 109, 27), "red": (161, 39, 34), "black": (20, 21, 25)}
WOODS = {"oak": (162, 130, 78), "spruce": (114, 84, 48), "birch": (192, 175, 121), "jungle": (160, 115, 80), "acacia": (168, 90, 50),
         "dark_oak": (66, 43, 20), "mangrove": (117, 54, 48), "cherry": (226, 178, 172), "bamboo": (193, 173, 80), "crimson": (101, 48, 70), "warped": (43, 104, 99)}
LEAVES = {"oak": (72, 128, 44), "spruce": (60, 96, 60), "birch": (106, 144, 64), "jungle": (60, 140, 30), "acacia": (90, 130, 40),
          "dark_oak": (50, 100, 30), "mangrove": (80, 120, 40), "azalea": (90, 120, 50), "flowering_azalea": (110, 120, 70)}


def color(name):
    n = name.split(":")[-1]
    if n in EXACT: return EXACT[n]
    for c, v in COLORS.items():
        if n.startswith(c + "_"): return v
    if n.endswith("_leaves"): return LEAVES.get(n[:-7], (70, 120, 40))
    for w, v in WOODS.items():
        if n.startswith(w + "_") or n.startswith("stripped_" + w): return v
    if "copper" in n: return (192, 107, 79)
    if "deepslate" in n: return (80, 80, 82)
    if "stone" in n or "ore" in n or "slab" in n or "wall" in n: return (125, 125, 125)
    if "sand" in n: return (219, 207, 163)
    if "flower" in n or n in ("poppy", "dandelion", "cornflower", "allium", "azure_bluet", "oxeye_daisy", "lily_of_the_valley"): return (100, 150, 60)
    if "grass" in n or "fern" in n or "bush" in n or "vine" in n: return (95, 145, 60)
    if "quartz" in n: return (236, 230, 223)
    if "prismarine" in n: return (99, 156, 151)
    if "nether" in n or "crimson" in n: return (100, 40, 40)
    return (140, 140, 140)


def _pname(p):
    """Blockname aus einem Paletten-Eintrag – alle bekannten Formate:
    1.21: {Name: …, Properties: …} · 26.x: "minecraft:stone" oder {id: …, properties: …}
    oder (gemischte Liste) {"": "minecraft:stone"}."""
    if isinstance(p, dict):
        v = p.get("Name") or p.get("name") or p.get("id") or p.get("")
        if isinstance(v, dict):
            return _pname(v)
        return str(v or "minecraft:air").split("[")[0]
    return str(p).split("[")[0]


def render(region_bytes, small=False):
    """Zeichnet eine Region als 512×512-Bild (oder None, wenn leer)."""
    from PIL import Image
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    px = img.load()
    hmap = [[None] * 512 for _ in range(512)]
    any_chunk = False
    for cx, cz, c in chunks(region_bytes):
        DIAG["chunks"] = DIAG.get("chunks", 0) + 1
        if len(DIAG.setdefault("schluessel", set())) < 40:
            DIAG["schluessel"].update(list(c)[:40])
        DIAG.setdefault("status", set()).add(str(c.get("Status")))
        hms = c.get("Heightmaps") or c.get("heightmaps") or {}
        hm = hms.get("WORLD_SURFACE") or hms.get("world_surface") or hms.get("MOTION_BLOCKING")
        secs = c.get("sections") or c.get("Sections") or []
        if not hm:
            DIAG["ohne_hoehenkarte"] = DIAG.get("ohne_hoehenkarte", 0) + 1
            DIAG.setdefault("hoehenkarten_namen", set()).update(list(hms)[:10])
            continue
        if not secs:
            DIAG["ohne_sections"] = DIAG.get("ohne_sections", 0) + 1
            continue
        secs = [x for x in secs if isinstance(x, dict)]
        if not secs:
            continue
        # Unterkante der Welt: yPos des Chunks (z. B. -4 → y = -64). NICHT aus den Abschnitten berechnen –
        # Minecraft speichert darunter noch einen leeren Licht-Abschnitt (Y = -5), das wäre 16 Blöcke zu tief.
        yp = c.get("yPos")
        miny = (yp if isinstance(yp, int) else min(x.get("Y", 0) for x in secs if x.get("block_states"))) * 16
        # Bits pro Höhenwert hängen von der Welthöhe ab: normal 384 Blöcke → 9 Bit,
        # Winter SMP hat 1024 Blöcke Höhe → 11 Bit. Aus den Abschnitten berechnen, sonst aus der Länge.
        top = max((x.get("Y", 0) for x in secs), default=0) + 1
        hb = max(1, top * 16 - miny).bit_length()
        if -(-256 // (64 // hb)) != len(hm):
            hb = next((b for b in range(9, 17) if -(-256 // (64 // b)) == len(hm)), 9)
        heights = _unpack(hm, hb, 256)
        by_y = {}
        for sec in secs:
            bs = sec.get("block_states") or sec.get("BlockStates") or {}
            if not isinstance(bs, dict):
                continue
            # 1.21: [{Name: "minecraft:stone", Properties: …}] – 26.x: evtl. direkt "minecraft:stone[...]"
            pal = [_pname(p) for p in bs.get("palette") or []]
            if pal:
                by_y[sec.get("Y", 0)] = (pal, bs.get("data"))
        cache = {}
        for i in range(256):
            x, z = i % 16, i // 16
            y = heights[i] + miny - 1
            name = "minecraft:air"
            for _ in range(6):  # Luft/Glas o. Ä. überspringen, falls Höhenkarte ungenau
                sy = y >> 4
                if sy not in by_y:
                    break
                pal, data = by_y[sy]
                if len(pal) == 1:
                    name = pal[0]
                else:
                    if sy not in cache:
                        bits = max(4, (len(pal) - 1).bit_length())
                        cache[sy] = _unpack(data or [], bits, 4096)
                    name = pal[cache[sy][((y & 15) << 8) | (z << 4) | x]]
                if not name.endswith(("air", "void_air", "cave_air")):
                    break
                y -= 1
            if name.endswith("air"):
                continue
            any_chunk = True
            X, Z = cx * 16 + x, cz * 16 + z
            hmap[Z][X] = y
            px[X, Z] = (*color(name), 255)
    if not any_chunk:
        return None
    # Höhen-Schattierung wie bei der Minecraft-Karte (heller, wenn höher als der Block im Norden)
    for Z in range(1, 512):
        row, prev = hmap[Z], hmap[Z - 1]
        for X in range(512):
            if row[X] is None or prev[X] is None:
                continue
            r, g, b, a = px[X, Z]
            f = 1.12 if row[X] > prev[X] else 0.86 if row[X] < prev[X] else 1.0
            px[X, Z] = (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)), a)
    if small:  # 1 Pixel = 2 Blöcke spart viel Platz
        img = img.resize((256, 256), Image.BOX)
    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()


# Map-Arts: einzelne Minecraft-Karten (128 × 128 Blöcke) in voller Auflösung als eigenes Bild über der Karte.
# Im Admin unter „Echte Weltkarte“ einstellbar (overrides.worldmap.art = {server: [[x, z], …]}) – irgendein Block der Karte reicht,
# die Position rastet aufs Minecraft-Kartenraster ein (wie eine Karte der Stufe 0 im Spiel).
ART_DEFAULT = {"winter": [[-1000, 2000]]}


def map_arts(ov, key):
    arts = (ov.get("worldmap") or {}).get("art")
    if not isinstance(arts, dict):
        arts = ART_DEFAULT
    out = []
    for a in arts.get(key) or []:
        try:
            x, z = int(a[0]), int(a[1])
        except (TypeError, ValueError, IndexError):
            continue
        p = ((x + 64) // 128 * 128 - 64, (z + 64) // 128 * 128 - 64)
        if p not in out:
            out.append(p)
    return out


def draw_arts(F, sid, rd, regions, arts, old, dd):
    """Zeichnet jede Map-Art (128 × 128 Blöcke) in voller Auflösung. Nur neu, wenn sich eine der Regionen darunter geändert hat."""
    from PIL import Image
    dd.mkdir(parents=True, exist_ok=True)
    out = []
    for x0, z0 in arts:
        regs = sorted({(rx, rz) for rx in (x0 // 512, (x0 + 127) // 512) for rz in (z0 // 512, (z0 + 127) // 512)})
        names = [f"r.{a}.{b}.mca" for a, b in regs if f"r.{a}.{b}.mca" in regions]
        sig = {n: regions[n][2] for n in names}
        fn = f"art.{x0}.{z0}.png"
        prev = next((d for d in old if d.get("x") == x0 and d.get("z") == z0), None)
        if prev and prev.get("sig") == sig and prev.get("v") == VERSION and (dd / fn).exists():
            out.append(prev)
            continue
        img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        try:
            for n in names:
                rx, rz, _ = regions[n]
                png = render(F.remote(sid, f"data/{rd}/{n}"), small=False)
                if png:
                    img.paste(Image.open(io.BytesIO(png)).convert("RGBA"), (rx * 512 - x0, rz * 512 - z0))
        except Exception as e:
            print(f"  Map-Art bei {x0} {z0} fehlgeschlagen: {e}")
            if prev:
                out.append(prev)
            continue
        img.save(dd / fn, "PNG")
        out.append({"x": x0, "z": z0, "file": fn, "sig": sig, "v": VERSION})
        print(f"  Map-Art gezeichnet: X {x0} bis {x0 + 127}, Z {z0} bis {z0 + 127} (1 Pixel = 1 Block)")
    for f in dd.glob("art.*.png"):
        if f.name not in {d["file"] for d in out}:
            f.unlink()
    return out


def snapshot(D, key, od, tiles, hist):
    """Karten-Zeitreise: ein verkleinertes Gesamtbild der Karte pro Monat (der aktuelle Monat wird bei jedem Lauf erneuert).
    Gibt die neue Liste der Monatsbilder zurück: [{m, x0, z0, nx, nz}]."""
    from PIL import Image
    if not tiles:
        return hist
    x0, x1 = min(t[0] for t in tiles), max(t[0] for t in tiles)
    z0, z1 = min(t[1] for t in tiles), max(t[1] for t in tiles)
    nx, nz = x1 - x0 + 1, z1 - z0 + 1
    s = max(16, min(64, 4096 // max(nx, nz)))  # Pixel pro Region – höchstens 4096 px breit
    img = Image.new("RGB", (nx * s, nz * s), (27, 36, 51))
    for rx, rz in tiles:
        try:
            with Image.open(od / f"r.{rx}.{rz}.png") as t:
                img.paste(t.convert("RGB").resize((s, s), Image.BOX), ((rx - x0) * s, (rz - z0) * s))
        except Exception:
            continue
    m = datetime.now(timezone.utc).strftime("%Y-%m")
    hd = od.parent / "history"
    hd.mkdir(exist_ok=True)
    img.save(hd / f"{m}.webp", "WEBP", quality=80, method=6)
    hist = [h for h in hist if h.get("m") != m and (hd / f"{h.get('m')}.webp").exists()]
    hist.append({"m": m, "x0": x0, "z0": z0, "nx": nx, "nz": nz})
    return sorted(hist, key=lambda h: h["m"])[-36:]


def job(max_per_server=1000, minutes=70):
    """Wird vom Workflow „Weltkarte zeichnen“ aufgerufen. Zeichnet neue/geänderte Regionen, die nahe am Spawn zuerst.
    Hört nach `minutes` Minuten auf und speichert – der Rest kommt beim nächsten Lauf (GitHub bricht nach 2 h ab)."""
    import os, sys, time
    t0 = time.time()
    from pathlib import Path
    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit("Pillow fehlt – der Workflow muss vorher 'pip install pillow' ausführen.")
    import fetch_stats as F
    D = Path("docs")
    ov = F.jl(D / "overrides.json", {})
    if (ov.get("worldmap") or {}).get("enabled") is False:
        print("Weltkarte ist im Admin ausgeschaltet.")
        return
    svs = F.jl(Path("servers.json"), [])
    for si, sv in enumerate(svs):
        sid = os.environ.get(sv["env"], "").strip()
        if not sid:
            continue
        world = sv.get("world") or F.level_name(sid)
        kids, rd = [], None
        for cand in (f"{world}/dimensions/minecraft/overworld/region", f"{world}/region"):
            try:
                k = (json.loads(F.remote(sid, f"info/{cand}")).get("data") or {}).get("children") or []
            except Exception:
                continue
            if any(c["name"].endswith(".mca") for c in k):
                kids, rd = k, cand
                break
        if not rd:
            print(f"{sv['name']}: keine Region-Dateien gefunden")
            continue
        od = D / "map" / sv["key"] / "overworld"
        od.mkdir(parents=True, exist_ok=True)
        ip = D / "map" / sv["key"] / "index.json"
        idx = F.jl(ip, {})
        state = idx.get("state") or {}
        regions = {}
        for c in kids:
            m = re.fullmatch(r"r\.(-?\d+)\.(-?\d+)\.mca", c["name"])
            if m and c.get("size", 1) > 0:
                regions[c["name"]] = (int(m[1]), int(m[2]), c.get("size"))
        todo = [n for n, (rx, rz, size) in regions.items()
                if n not in state or state[n].get("v") != VERSION or (size is not None and state[n].get("size") != size)]
        todo.sort(key=lambda n: regions[n][0] ** 2 + regions[n][1] ** 2)
        print(f"{sv['name']}: {len(regions)} Regionen, {len(todo)} neu oder geändert – zeichne bis zu {max_per_server} …")
        done, diag_done = 0, False
        # Restzeit gerecht auf die übrigen Server aufteilen
        left = minutes * 60 - (time.time() - t0)
        stop = time.time() + left / max(1, len(svs) - si)
        ts = time.time()
        for n in todo[:max_per_server]:
            if time.time() > stop:
                print(f"  Zeit für diesen Server vorbei – speichere und mache beim nächsten Lauf weiter.")
                break
            rx, rz, size = regions[n]
            try:
                DIAG.clear()
                png = render(F.remote(sid, f"data/{rd}/{n}"), small=True)
            except Exception as e:
                import traceback
                tb = traceback.extract_tb(e.__traceback__)[-1]
                print(f"  {n}: {e} (Zeile {tb.lineno}: {tb.line})")
                if not diag_done:
                    diag_done = True
                    print("  DIAGNOSE: " + "; ".join(f"{k}={sorted(map(str, v)) if isinstance(v, set) else v}" for k, v in DIAG.items()))
                continue  # nicht merken → wird beim nächsten Lauf wieder versucht
            if png:
                (od / f"r.{rx}.{rz}.png").write_bytes(png)
            elif not diag_done:
                diag_done = True
                print(f"  DIAGNOSE {n} ist leer: " + "; ".join(f"{k}={sorted(v) if isinstance(v, set) else v}" for k, v in DIAG.items()))
            state[n] = {"size": size, "empty": not png, "v": VERSION}
            done += 1
            if done % 25 == 0:
                print(f"  … {done} fertig ({(time.time() - ts) / done:.1f} s pro Region)", flush=True)
        for n in list(state):
            if n not in regions:
                del state[n]
        tiles = [[regions[n][0], regions[n][1]] for n, st in state.items() if not st.get("empty") and (od / f"r.{regions[n][0]}.{regions[n][1]}.png").exists()]
        for f in od.glob("r.*.png"):
            if [int(x) for x in f.stem.split(".")[1:3]] not in tiles:
                f.unlink()
        try:
            hist = snapshot(D, sv["key"], od, tiles, idx.get("history") or [])
        except Exception as e:
            print(f"  Monatsbild für die Zeitreise fehlgeschlagen: {e}")
            hist = idx.get("history") or []
        try:
            arts = draw_arts(F, sid, rd, regions, map_arts(ov, sv["key"]), idx.get("art") or [], od.parent / "detail")
        except Exception as e:
            print(f"  Map-Arts fehlgeschlagen: {e}")
            arts = idx.get("art") or []
        ip.write_text(json.dumps({"time": datetime.now(timezone.utc).isoformat(timespec="minutes"), "overworld": tiles, "state": state,
                                  "missing": max(0, len(todo) - done), "history": hist, "art": arts}, separators=(",", ":")))
        print(f"  {done} gezeichnet, {len(tiles)} Kacheln insgesamt" + (f", {len(todo) - done} kommen beim nächsten Lauf" if len(todo) > done else ""), flush=True)


if __name__ == "__main__":
    job()
