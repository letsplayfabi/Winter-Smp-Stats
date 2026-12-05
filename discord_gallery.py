"""Holt neue Bilder aus einem Discord-Kanal (z. B. #galerie) in die Galerie der Seite.

Spieler posten ein Bild in den Kanal, der Text der Nachricht wird zum Titel.
Neue Bilder warten auf Freigabe im Admin (außer overrides.galleryAuto = true).
Braucht die GitHub-Secrets DISCORD_BOT_TOKEN und DISCORD_GALLERY_CHANNEL – fehlen sie, passiert nichts.
"""
import io, json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    WIEN = ZoneInfo("Europe/Vienna")
except Exception:
    WIEN = timezone.utc

D = Path("docs")
STATE = D / "data" / "discord-gallery.json"
GJ = D / "gallery.json"
API = "https://discord.com/api/v10"
MAX_MB = 20


def jl(p, d):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return d


def call(token, path, method="GET"):
    rq = urllib.request.Request(API + path, method=method, headers={
        "Authorization": "Bot " + token,
        "User-Agent": "DiscordBot (https://github.com, 1.0) WinterSmpStats",
    })
    with urllib.request.urlopen(rq, timeout=30) as r:
        body = r.read()
    return json.loads(body) if body else None


def download(url):
    rq = urllib.request.Request(url, headers={"User-Agent": "WinterSmpStats"})
    with urllib.request.urlopen(rq, timeout=60) as r:
        return r.read()


def shrink(raw, size):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
    im = im.convert("RGB")
    im.thumbnail((size, size))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=85, optimize=True)
    return out.getvalue()


def main():
    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    chan = os.environ.get("DISCORD_GALLERY_CHANNEL", "").strip()
    if not token or not chan:
        print("Discord-Galerie: keine Secrets gesetzt – übersprungen.")
        return
    ov = jl(D / "overrides.json", {})
    auto = ov.get("galleryAuto") is True
    st = jl(STATE, {})
    if st.get("channel") != chan:  # neuer Kanal → von vorne
        st = {"channel": chan}
    q = {"limit": 100}
    if st.get("last"):
        q["after"] = st["last"]
    else:
        q["limit"] = 25  # beim ersten Mal nur die letzten 25 Nachrichten
    try:
        msgs = call(token, f"/channels/{chan}/messages?" + urllib.parse.urlencode(q)) or []
    except urllib.error.HTTPError as e:
        hint = {401: "Bot-Token falsch", 403: "Bot darf den Kanal nicht lesen (Rechte prüfen)", 404: "Kanal-ID falsch"}.get(e.code, "")
        sys.exit(f"Discord-Galerie: HTTP {e.code} {hint}")
    msgs.sort(key=lambda m: int(m["id"]))
    gal = jl(GJ, {"items": []})
    items = gal.setdefault("items", [])
    have = {g.get("id") for g in items}
    (D / "gallery").mkdir(parents=True, exist_ok=True)
    added = 0
    for m in msgs:
        st["last"] = m["id"]
        if (m.get("author") or {}).get("bot"):
            continue
        imgs = [a for a in m.get("attachments") or []
                if (a.get("content_type") or "").startswith("image/") and a.get("size", 0) <= MAX_MB * 1024 * 1024]
        a_ = m.get("author") or {}
        who = a_.get("global_name") or a_.get("username") or ""
        text = " ".join((m.get("content") or "").split())[:120]
        try:
            day = datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00")).astimezone(WIEN).date().isoformat()
        except Exception:
            day = datetime.now(WIEN).date().isoformat()
        ok = 0
        for k, a in enumerate(imgs):
            gid = "d" + a["id"]
            if gid in have:
                continue
            try:
                raw = download(a["url"])
                big, small = shrink(raw, 1600), shrink(raw, 480)
            except Exception as e:
                print(f"  Bild {a.get('filename')} übersprungen: {e}")
                continue
            p, t = f"gallery/{gid}.jpg", f"gallery/t{gid}.jpg"
            (D / p).write_bytes(big)
            (D / t).write_bytes(small)
            title = text if len(imgs) == 1 or not text else f"{text} ({k + 1})"
            g = {"id": gid, "image": p, "thumb": t, "title": title, "by": who, "date": day, "server": "all", "desc": "",
                 "src": "discord", "discordUser": a_.get("id", "")}
            if not auto:
                g["pending"] = True
            items.append(g)
            have.add(gid)
            added += 1
            ok += 1
        if ok:  # kleines Zeichen im Kanal, dass das Bild angekommen ist
            emo = urllib.parse.quote("✅" if auto else "⏳")
            try:
                call(token, f"/channels/{chan}/messages/{m['id']}/reactions/{emo}/@me", "PUT")
                time.sleep(0.4)
            except Exception:
                pass
    GJ.write_text(json.dumps(gal, ensure_ascii=False, indent=2), encoding="utf-8")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st), encoding="utf-8")
    print(f"Discord-Galerie: {len(msgs)} neue Nachrichten, {added} Bilder übernommen" + ("" if auto or not added else " (warten auf Freigabe im Admin)"))


if __name__ == "__main__":
    main()
