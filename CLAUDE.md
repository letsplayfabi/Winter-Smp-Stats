# Projekt: Minecraft-Statistikseite (Winter SMP + Chill SMP)

Sprache: Antworte immer auf Deutsch. Der Besitzer ist kein Profi-Entwickler – erkläre Schritte kurz und verständlich.

## Überblick
- Zwei Minecraft-Server, beide auf exaroton gehostet, beide mit Fabric:
  - **Winter SMP** – Minecraft 26.3, Fabric Loader 0.19.5 (Key `winter`, Secret `EXAROTON_SERVER_ID`)
  - **Chill SMP** – Minecraft 1.21.10 (Key `chill`, Secret `EXAROTON_SERVER_ID_2`; Stats liegen in `chillsmp/stats`)
- Statische Website auf GitHub Pages in diesem Repo (`Winter-Smp-Stats`), Ordner `docs/`.
- Keine Datenbank, kein Server: alles läuft über GitHub Actions + JSON-Dateien.

## Dateien
- `fetch_stats.py` – holt Stats-Dateien über die exaroton-API, schreibt `docs/data/<server>/stats.json` + History.
- `notify.py` – Discord-Meldungen per Webhook (neue Events, Wochen-Top-3 montags, Meilensteine, Erfolge, Ziele). Muss robust sein: darf nie abstürzen, weil ein Event-Feld fehlt oder komisch formatiert ist.
- `challenges.py` – Liste aller Statistiken für die Wochen-Challenge (gemeinsam genutzt von fetch_stats.py und notify.py).
- `recap.py` – zeichnet den Wochenrückblick als PNG (Pillow) für Discord.
- `servers.json` – Serverliste, pro Server `extra`-Kategorien und `hide`.
- `docs/index.html` – die Seite (Server-Reiter oben, Bestenliste, Spielerprofile mit Skin/Kopf, Events-Tab, Platzänderungen ▲▼ zur Vorwoche, Besucher-Einstellungen wie „mich markieren“ und mehrere Statistiken pro Zeile).
- `docs/admin.html` – Admin-Panel (Reiter neben den Server-Reitern): Farben (auch pro Spieler), Kategorienamen, Kategorien pro Server per Haken, Spieler, Events anlegen/bearbeiten (Bild, Name, Beschreibung, Datum, Uhrzeit), eigene Statistiken wie „Bezahlt“, Server-Ziele, Erfolge, Discord-Einstellungen.
- `docs/overrides.json` – vom Admin bearbeitbare Inhalte (u. a. `challenge`, `showGallery`, `notify.recap`).
- `docs/gallery.json` + `docs/gallery/` – Galerie-Bilder (im Admin hochladbar, Reiter „Galerie“ auf der Seite).
- `docs/skins/<hash>.png` – Skins, holt `fetch_stats.py` direkt von Mojang; die Seite zeichnet Kopf und Körper selbst daraus. Alte Skins werden automatisch gelöscht.
- `docs/data/<server>/activity.json` – Spielzeit-Heatmap: `grid` = Spieler-Minuten, `cov` = beobachtete Minuten je Wochentag/Stunde (Wiener Zeit), `players` = dasselbe pro Spieler. Wird aus der Spielzeit-Differenz zwischen zwei Läufen berechnet; Lücken über 6 h werden ausgelassen.
- `overrides.json` → `people` (Steckbriefe, global pro UUID: name, role, fav, since, bday „MM-TT“, about) und `places` (Orte für die Karte: name, type, server, dim, x, y, z, owner, gallery = ID eines Bildes aus gallery.json, desc).
- `docs/data/<server>/challenge.json` – Stand der Wochen-Challenge (Startwerte ab Montag 0:00 Wiener Zeit, Verlauf der letzten 12 Wochen).
- `docs/manifest.webmanifest`, `docs/sw.js`, Icons – Seite als App auf dem Handy-Startbildschirm.
- `.github/workflows/update-stats.yml` – alle 30 Minuten + manuell; `notify.py` läuft mit `continue-on-error: true`, damit Discord-Fehler das Speichern nie blockieren.
- `.github/workflows/discord-test.yml` – Testnachricht an Discord.
- `mod/bundle.txt` + `.github/workflows/build-mod.yml` – LiveStats-Mod (siehe unten).

## LiveStats-Mod
- Alle Quelldateien stecken in `mod/bundle.txt` (Abschnitte `=== FILE: pfad ===`). Der Workflow „Mod bauen“ packt sie aus und baut zwei Varianten:
  - `yarn` → Minecraft 1.21.10, Java 21 → für **Chill SMP**
  - `mojang` → Minecraft 26.3, Java 25 → für **Winter SMP**
- Änderungen an der Mod immer in `mod/bundle.txt` machen, nicht in einem ausgepackten Ordner.
- Die Mod meldet Join/Leave/Tod/Erfolge/Diamanten/Start/Stop live an Discord und kann optional per GitHub-Token den Workflow `update-stats.yml` anstoßen.
- Konfiguration auf dem Server: `config/livestats.json` (serverName, discordWebhook, githubToken, githubRepo …).
- Braucht die Fabric API auf dem Server.

## Wichtige Regeln
- **Niemals** Tokens, Webhooks oder Passwörter ins Repo schreiben – das Repo ist öffentlich. Secrets gehören in GitHub Secrets (`EXAROTON_TOKEN`, `EXAROTON_SERVER_ID`, `EXAROTON_SERVER_ID_2`, `DISCORD_WEBHOOK`) bzw. in die Config auf exaroton.
- Vor dem Pushen: `git pull --rebase`, weil der Stats-Bot regelmäßig selbst committet.
- Neue Funktionen sollen im Admin-Panel bearbeitbar sein, nicht nur im Code.
- Workflows bei Bedarf mit `gh workflow run …` starten und mit `gh run watch` beobachten.

## Bingo, Serien, Bestiarium, Prognosen, Stats-Raten
- `docs/data/<server>/bingo.json` – Wochen-Bingo (5×5, Mitte frei, Aufgaben aus `challenges.BINGO`, Startwerte ab Montag, `winners` für Reihe/volle Karte).
- `docs/data/<server>/streaks.json` – Serien (Tage in Folge mit ≥ 5 min Spielzeit, Wiener Zeit). Erster Lauf rechnet aus `snapshots.json` nach. Vorgaben aus dem Admin: `overrides.streakSeed[server][uuid] = {cur, best, last, stamp}` – wird einmal pro `stamp` übernommen.
- `stats.json` enthält zusätzlich `bingo`, `streaks` und pro Spieler `mobs` (alle besiegten Mobs) fürs Bestiarium (Reiter `#bestiary`).
- Prognosen (Server-Ziele und Profil) rechnet die Seite aus `snapshots.json` (Tempo der letzten 7 Tage).
- Minispiel „Stats-Raten“: Funktion `gStatsGuess`, Spiel-Schlüssel `statsguess` (`guess`/`gGuess` gehört dem Schätzspiel!).
- Discord: Bingo-Gewinner und Serien-Meilensteine (7, 14, 21, 30, 50 … Tage).

## Adventskalender, Wichteln, Spielstil, Befehle im Spiel
- `advent.py` – Geschenke (FINAL = Türchen 24, NIKOLAUS = fest an Türchen 6, GUT + NORMAL = Rest) und TASKS (eine Aufgabe pro Türchen). Die Mod setzt beim ersten `/advent` pro Türchen einen Startwert aus den Live-Stats (world/stats bzw. world/players/stats) und gibt das Geschenk, sobald die Aufgabe geschafft ist. Nachgeholt: Ziel × 2^(Tage Verspätung), max. MAX_FAKTOR. Raketen bekommen eine Stern-Explosion. Jeder Spieler bekommt dieselben 24 Geschenke in anderer Reihenfolge (Zufall pro Jahr+UUID). `fetch_stats.py` schreibt `docs/data/advent.json`.
- Mod: Befehle `/bingo`, `/challenge`, `/serie`, `/advent`, `/seite`. Die Mod lädt alle 2 Minuten `stats.json` und `advent.json` von der Seite (`siteUrl`, `serverKey` in livestats.json, sonst automatisch). `/advent` gibt Items mit Namen und Beschreibung (Compat.give / Compat.item – neue Item-IDs dort ergänzen, in BEIDEN Compat-Varianten). Abgeholte Türchen: `config/livestats-advent.json`.
- Wichteln: geheim, bis der Admin mit dem Auflösungs-Schlüssel „Auflösen“ klickt (`revealed` in wichteln.json). Admin lost aus (nur Spieler ab X Stunden), speichert `docs/wichteln.json` verschlüsselt (SHA-256-Hash des Codes + AES-GCM mit PBKDF2-Schlüssel). Codes werden NICHT gespeichert.
- Spielstil + „Wer spielt wie du?“: nur im Browser (Profil), Werte pro Spielstunde, normiert auf den Server.
- Reiter „🎄 Advent“: `overrides.advent` = auto (Dezember) | always | off.

## Minispiele, globale Rekorde, Umfragen, Dashboard
- Neue Spiele: `redstone` (gRedstone), `snake` (gSnake), `craftle` (gCraftle, tägliches Rezept aus CR, Ergebnis in localStorage „craftle:Datum“), `whobuilt` (gWhoBuilt, nutzt Galerie-Feld „by“).
- Globale Rekorde: Spiel-Ende zeigt Code (recCode: 6 Bit Spiel-Index aus REC_GAMES, 12 Bit Tag seit 1.1.2026, 30 Bit Punkte, 12 Bit Prüfsumme, Base32). Spieler tippt `/rekord CODE`, die Mod prüft Prüfsumme + max. 2 Tage Alter und speichert in `config/livestats-moddata.json`. REC_GAMES-Reihenfolge NIE ändern (in index.html, fetch_stats.py und Mod REC_NAMES gleich).
- Umfragen: `overrides.polls` [{id,q,opts,end}], abgestimmt mit `/vote N` (neueste aktive Umfrage).
- Die Mod schickt Rekorde/Stimmen bei jedem Workflow-Start als Eingabe `moddata` mit → `fetch_stats.save_moddata` → `docs/data/<server>/moddata.json`. Beste Rekorde landen als `rec` in jedem Spieler (stats.json) → Erfolge mit Metrik `rec_<spiel>` (nur Spiele, bei denen mehr besser ist).
- „Mein Dashboard“ (dashBox) erscheint oben für den markierten Spieler (`PREF.me`).

## /ort, /seen, /banner, Turnier, Neuigkeiten
- `/ort Name` speichert Position + Dimension (aus dem Befehl) in moddata `places`; Seite mischt sie in die Karte (GPLACES), Admin kann einzelne über `overrides.placesHidden` ausblenden. `/ort löschen Name`, max. 15 pro Spieler.
- `/seen Name`: Mod merkt sich Join/Leave in moddata `seen` (wird NICHT an die Seite geschickt).
- `/banner name` (wald, ozean, nether, end, schnee, wueste, kirsch, hoehle, gold, nacht, standard) → moddata `banners`; Admin-Steckbrief hat zusätzlich `banner` (Vorlage oder `g:<Galerie-ID>`). Spieler-Wahl hat Vorrang.
- Turnier der Woche: Spiel aus TOUR_GAMES je Woche, gezählt werden /rekord-Einträge mit Tag in dieser Woche; Sieger der letzten 12 Wochen stehen im Profil.
- „Was ist neu?“: `overrides.news` [{id (Datum-…), title, items}], sonst NEWS_DEFAULT in index.html. Gesehen-Merker: localStorage `lbnews`.
- Galerie-Uploads speichern zusätzlich ein Vorschaubild (`thumb`, 480 px).

## ⭐ Punkte und Shop
- `shop.py`: VERDIENEN (Punkte-Regeln) und ARTIKEL (Titel, Namensfarben, exklusive Banner). `apply()` läuft in fetch_stats und führt das Kassenbuch `docs/data/points.json` (jede Gutschrift/jeder Kauf mit eindeutigem Schlüssel, also nie doppelt). Schreibt `shop` (bal, owned, title, color, log) in jeden Spieler der stats.json und `docs/data/shop.json` (Katalog + Regeln) für Mod und Seite.
- Mod: `/punkte`, `/shop`, `/kaufen <id>`, `/titel <id|aus>`, `/farbe <id|aus>`; Käufe/Ausrüstung in moddata `buys`/`equip`. Die Seite (fetch) prüft den Kontostand nochmal – zu teure Käufe werden abgelehnt. Exklusive Banner (sonne, polar, lava, diamant, regenbogen) nur wenn gekauft; die 10 alten Banner bleiben gratis.

## Weltkarte, Wetten, Zeitung, Server-Start, Geschenke, Rahmen/Effekte, Likes, Spieler des Monats
- `worldmap.py`: eigener Workflow `.github/workflows/worldmap.yml` (jede Nacht + Admin-Knopf), NICHT mehr im Statistik-Lauf. Sucht Regionen in `<welt>/dimensions/minecraft/overworld/region` (26.x) oder `<welt>/region`, zeichnet nur neue/geänderte (Dateigröße in `index.json` → `state`), max. 150 pro Server und Lauf, nahe am Spawn zuerst, Kacheln 256×256 (1 px = 2 Blöcke) nach `docs/map/<server>/overworld/`.
- `start_server.py` + `.github/workflows/server-start.yml` (Eingabe `server` = Schlüssel): startet einen ausgeschalteten exaroton-Server. Admin-Knopf „▶️ … starten“.
- shop.py zusätzlich: Wetten (`bets`, max WETTE_MAX, Auszahlung Einsatz×WETTE_BONUS + Anteil der falschen Tipps, sonst Erstattung), Geschenke (`gifts`), Spieler des Monats (`som`, +50 ⭐ für abgeschlossene Monate), Artikel-Arten `rahmen` und `effekt` (equip `frame`/`fx`). ACHTUNG beim Ändern: in `apply()` keine Variablen L, V, earned, spent, bal neu belegen.
- Mod-Befehle: `/wette Name Punkte`, `/schenken Name Punkte`, `/sdm Name`, `/like Nr`, `/rahmen id`, `/effekt id`. Galerie-Nummer = Position nach `id` sortiert (Seite und Mod gleich).
- Reiter „📰 Zeitung“ (paperView): rein im Browser aus stats.json + snapshots (letzte 7 Tage).

## Nur im Browser (index.html)
- Spielerkarte: Knopf „📸 Als Bild teilen“ im Profil zeichnet ein 1080×1350-PNG per Canvas (Teilen über navigator.share oder Herunterladen).
- Saison-Deko: `overrides.deco` = auto | winter | halloween | newyear | off; Besucher können sie in den Einstellungen abschalten; bei „weniger Bewegung“ im System automatisch aus.

## Wochen-Challenge
- Jede Woche eine Statistik aus `challenges.py`; zufällig (keine Wiederholung der letzten 4 Wochen) oder im Admin fest gewählt.
- Montags meldet `notify.py` den Gewinner und schickt den Wochenrückblick als Bild. Vorschau: Workflow „Discord-Test“.

## Offene Ideen
- Mod bauen, auf beiden Servern installieren und konfigurieren.
- Eigene Domain für die Seite (optional).

## Galerie-Bilder über Discord
- `discord_gallery.py` (läuft in update-stats.yml, continue-on-error) holt Bilder aus einem Discord-Kanal über die Bot-API. Secrets: `DISCORD_BOT_TOKEN`, `DISCORD_GALLERY_CHANNEL`. Bot braucht „Message Content Intent“ und im Kanal die Rechte Kanal ansehen, Nachrichtenverlauf lesen, Reaktionen hinzufügen.
- Neue Bilder: `docs/gallery/d<attachment-id>.jpg` (+ `td…` Vorschau), Eintrag in `docs/gallery.json` mit `src:"discord"`, `pending:true` (außer `overrides.galleryAuto`). Stand: `docs/data/discord-gallery.json` (`last` = letzte Nachrichten-ID).
- Seite zeigt keine `pending`-Bilder (galLoad filtert). Admin-Galerie: „✅ Freigeben“ löscht `pending`.

## Kurios verglichen
- `CMP` in index.html: Liste [Wert holen, Mindestwert, "h"/"s" (hat/habt bzw. ist/seid), Text]. `cmpBox(data)` zeigt 3 zufällige Vergleiche für den Server (Box `#kv` unter „Wusstest du?“), `cmpOf(pb,p)` 4 im Profil. Ausschaltbar im Admin: `overrides.showCompare`. Hilfsfunktion heißt `cz` (`fz` ist schon vergeben).

## /ort-Orte im Admin bearbeiten/löschen
- `overrides.placesEdit[id]` = geänderte Felder (name, type, dim, x, y, z, gallery, desc) – Seite (GPLACES) und Admin mischen sie über die Mod-Daten. `overrides.placesDeleted` = gelöschte IDs: Seite und Admin blenden sie aus, `fetch_stats.save_moddata` lässt sie aus moddata.json weg. Im Admin heißt die Variable `GPE` (`PEDIT` gehört den Umfragen).

## Profil-Designs, Börse, Jahresrückblick, Suche, Karten-Zeitreise
- Profil-Designs: Shop-Art `design` (d_nether, d_wasser, d_kirsch, d_eis, d_end, d_deepdark, d_gold), anlegen mit `/design <id>` → moddata `equip[uuid].theme` → `shop.theme` in stats.json → Profil-Dialog `#d` bekommt Klasse `th-<wert>` (CSS-Variablen + Partikel in `.ph::before`), Kopfbild aus `THEMES`.
- Server-Börse (Mod): `/verkaufen <Preis>` nimmt das Item aus der Hand (`Compat.takeHand`, als JSON über `ItemStack.CODEC`), speichert es in `config/livestats-market.json`. `/boerse` listet, `/boerse kaufen <Nr>` gibt das Item (`Compat.giveJson`), `/boerse zurück <Nr>`. Max. 10 Angebote pro Spieler, Preis 1–5000. Kurzfassung ohne Items geht als moddata `market` an die Seite. `shop.py` bucht `mk:<id>` (Käufer zahlt) und `mksell:<id>` (Verkäufer bekommt). `shopSeen` = neuester verbuchter Zeitpunkt aus Käufen, Geschenken, Wetten und Börse.
- Jahresrückblick: `wrapOn()` (31.12. bis Ende Jänner, `overrides.wrapped` auto|always|off), Story-Dialog `#wrd`, Banner `#wrap`, Hash `#wrapped`. Jahreswerte = jetzt − `docs/data/<server>/months.json["<Jahr>-01"]` (fetch_stats speichert beim ersten Lauf jedes Monats einen Stand), sonst seit Beginn. notify.py meldet am 31.12. ab 10 Uhr einmal.
- Suche: Feld `#srq` unter den Reitern, Index `srIndex()` (Spieler aller Server, CATS, Orte, Galerie, Seiten). Taste `/` fokussiert.
- Karten-Zeitreise: `worldmap.snapshot()` speichert pro Lauf `docs/map/<server>/history/<JJJJ-MM>.webp` (verkleinertes Gesamtbild, aktueller Monat wird überschrieben) und `history` in index.json. Seite: `mapTime()` mit Schieberegler.
- ACHTUNG Namen: die Box „Kurios verglichen“ heißt `#kv` (`#cmp` ist der Spielervergleich-Dialog).
- Karte: Besucher können Orte ausblenden (Knopf „Orte ausblenden“ + Chips pro Art), gespeichert in `PREF.mapHide` / `PREF.mapHideTypes`. Ein ausgewählter Ort (MAPF/Tabelle/Suche) bleibt immer sichtbar.

## Einmalige Artikel, Suchaufträge, Rennen, Tageszeit, Rekordtafel, Grundstücke, Admin-Übersicht
- `shop.MAX` = limitierte Artikel (z. B. `t_gaffelgamer: 1`). shop.json-Items bekommen `max`, `left`, `owners`; die Mod prüft `left` minus eigene noch nicht verbuchte Käufe.
- Suchaufträge (Mod): `/suche <Anzahl> <Preis>` mit Beispiel-Item in der Hand (`Compat.handTemplate`), `/liefern <Nr>` (`countLike`/`takeLike`), `/suche abholen` (`giveLike`), `/suche zurück <Nr>`. Gespeichert in `livestats-market.json` → moddata `requests`. shop.py: `rq:` (reserviert), `rqback:` (zurück), `rqsell:` (an Lieferanten).
- Rennen: `raceOpen()` aus snapshots.json. `fetch_stats.thin_snaps`: letzte 35 Tage täglich, davor 1 Stand pro Woche (max. 156 Wochen).
- Tageszeit-Typ: `dayType()` aus activity.json `players[uuid]` (7×24 Minuten). Im Profil (`timeOf`) und im Jahresrückblick.
- Rekordtafel: `fetch_stats.weekrecords` → `docs/data/<server>/weekrecords.json`, Box `#wrec`, Admin-Schalter `showRecordBoard`.
- Grundstücke: `overrides.plots` [{id,name,server,dim,x1,z1,x2,z2,owner,color,desc}], Admin-Felder `pl*`. Bau-Status `status` (geplant|bau|fertig) bei Orten, im Spiel `/ort status <…> <Name>`.
- Admin-Übersicht: Reiter `u` (`ovwLoad()`), Wichteln-Reiter heißt jetzt `wi` (vorher doppelt `x` mit Erfolge).
- „Diese Woche“ (weekView): seit Montag (Wiener Zeit), Basis = letzter Snapshot vor Montag. Spieler mit 0 Minuten in dieser Woche werden NICHT gewertet (sonst gewinnen sie z. B. „Tode“).
- Einklappen (Seite): `foldify()` + MutationObserver auf `#lb`; Boxen in `FOLDSEL`, erstes Kind = Kopfzeile; Zustand `PREF.fold`, Rekordtafel anfangs zu (`FOLD0`).
- Admin: Reiter in Gruppen (`.tg`), Karte „🧩 Funktionen“ (`#fgrp`) sammelt die Ein/Aus-Haken per JS (IDs bleiben gleich), Karten per Klick auf h2 einklappbar (`localStorage.admfold`), Einstellungs-Suche `#asq`.
- Namensfarbe (Shop): `p.ncol` färbt den Namen (Diagramme, nameEl, Profil) und hat Vorrang vor der Admin-Farbe (`color:sh.color||x.color`).
- Minispiel `pixel` (gPixel, „Pixel-Nachbau“): REC_GAMES-Index 19 – in index.html, fetch_stats.py, shop.py und Mod-REC_NAMES hinten angehängt. Nicht in TOUR_GAMES (das würde die laufende Turnier-Rotation verschieben).
- 15 neue Minispiele (REC_GAMES-Index 20–34, überall hinten angehängt): shield gShield, creeper gCreeper, crit gCrit, cooldown gCooldown, door gDoor, switch gSwitch, chest gChest, path gPath, recipe gRecipe, mobseq gMobSeq, diff gDiff, logic gLogic, tower gTower, where gWhere (Karte + Orte), trade gTrade. Hilfen: `hrt()` (Herzen), `kKey()` (Tasten mit Aufräumen). Jedes Spiel gibt SOFORT eine Stopp-Funktion zurück (async nur intern, siehe gWhere/gWhereA). Rekord-Code hat 6 Bit für das Spiel → max. 64 Spiele.
- Zeitung (paperView): Schlagzeile = Meldung mit der größten „Auffälligkeit“ (Erster ÷ Schnitt der anderen, log) × Zufall pro Woche (seed aus KW). Vorher war es immer die erste Liste („Tode“).
- Map-Arts: `worldmap.map_arts()` aus `overrides.worldmap.art` ({server: [[x,z]]}, Admin-Feld `wmart`, Standard winter -1000 2000), rastet aufs Kartenraster ein (128er, Versatz −64). `draw_arts()` rendert die betroffenen Regionen in voller Auflösung, schneidet 128×128 aus → `docs/map/<server>/detail/art.X.Z.png`, Liste `art` in index.json (mit `sig` = Regionsgrößen, nur bei Änderung neu). Seite legt sie in mapView über die Kacheln.
- Galerie: Filter nach Spieler (`GPL`), Namen aus dem Feld „by“ (`galBy()` trennt bei , & + / „und“), Knöpfe mit Anzahl, zusammen mit dem Server-Filter.

## Aufteilung, Vollbild, Profil-Seite, Turnier 2027, Shop-Vorschau, Item-Bilder
- **docs/games.js**: alle Minispiele (GAMES, g*-Funktionen, gMenu, gPlay, HS, cv, loop, CR/CI, …). index.html lädt sie erst in `games()` über `gamesJS()` (Version `GVER` erhöhen, wenn games.js sich ändert – wegen Cache). Spielnamen für Profil/Turnier stehen in index.html in `GNAME` (bei neuen Spielen dort ergänzen!).
- Vollbild: `gFull()`/`gFullOff()` in games.js, CSS `#gm.gfs`; `show()` beendet es beim Seitenwechsel.
- Profil als Seite: `#spieler/<server>/<name>` → `profilePage()`, Container `#pp`; `profile(p,dlg)` mit `PROFT` (Ziel-Element). Besucher-Einstellung `PREF.profPage` (aus = Fenster). Design-CSS gilt für `:is(dialog#d,#pp)`.
- Turnier: `tourGame(mon,wi)` (index.html) und `tour_game()` (shop.py) – ab 4.1.2027 `TOUR_GAMES+TOUR_NEW` mit Faktor 11 (alle 28 der Reihe nach). Vorher wie bisher.
- Shop: `shopPreview(me,item)` zeigt den eigenen Profilkopf mit dem Artikel.
- Börse: `mkPic()` lädt `https://minecraft.wiki/images/Invicon_<Name>.png`, bei Fehler Emoji; Admin-Schalter `overrides.marketImages`.
- fetch_stats.py: alte `maybe_map()` entfernt (Karte macht nur noch worldmap.py).

## Punkte-Verlauf und Spiel der Woche wählen
- shop.py `_pointlog()` schreibt `docs/data/pointlog.json` = {uuid: [[Zeit, ±Punkte, Text], …]} (max. 300, aus points.json earned + ok spent). Die Seite lädt die Datei erst beim Klick auf „📈 Punkte-Verlauf“ (Profil-Punktebox und „Mein Konto“ im Shop): `ptHistBtn`/`ptHist`.
- Spiel der Woche: `overrides.tourPick = {"<Montag ISO>": "<Spiel-Key>"}`, Admin-Reiter „🏆 Turnier“ (`tpRender`, `TPICK`, 5 Wochen). Wird in `tourWeek()` (index.html) und `tour_game(mon, wi, pick)` (shop.py, Siegerwertung) zuerst geprüft; nur Keys aus REC_GAMES gelten.

## 🃏 Sammelkarten
- shop.py `card_set()`: nur `KARTEN_SERVER` (= "winter"): jeder sichtbare Spieler ≥ 1 h dort = Karte. Grundwerte 40–99 (KMP Kampf, ABB Abbau, ERK Erkunden, AUS Ausdauer, SCH Schätze, ÜBL Überleben; Bester = 99, Kurve 0,6; Gesamtwert 0,4·bester + 0,3·zweitbester + 0,3·Durchschnitt, `_werte`), Spielstil `pos`. Angezeigt wird je Version Grundwert ÷ Teiler, höchstens Max: `KARTE_STUFE` Bronze 1,4/70, Silber 1,3/80, Gold 1,2/85, Holo 1,1/99 (→ Bester: 70/76/83/90). Steht in cards.json → `stufe`; Seite `cval()`, Mod `tierValue()`, shop.py `stufe_wert()` rechnen gleich (früher additiver `bonus`). Glitzer in Duellen +1.
- Alte Karten (`alt: 1`): Spieler mit Karten (cardstart), die nicht (mehr) auf Winter sind. Jede alte Karte im Besitz wird automatisch getauscht: `cardgrant["swap:<u>:<key>:<n>"]` (item "tausch", `was` = alte Karte) = zufällige Karte derselben Seltenheit von einem Winter-Spieler (✨ bleibt; alte Monatskarte → Monatskarte desselben Monats) + `cardmoves` mit `swap` (alte Karte weg, nicht im Feed). Seite zeigt es als „🔄 Ersatz-Pack“. Kommt so ein Spieler auf Winter, bekommt er seine eigene Karte zurück (`cardback`). Alte Karten kommen nie in Packs (`cpack`) und zählen nicht zum Album.
- Packs = Shop-Artikel mit Art `pack` (`pack`, `pack_gold`), mehrfach kaufbar, landen nicht in `owned`; Ergebnis in `spent[bid]["cards"]` (deterministisch per `draw_pack(seed=bid)`). Kartenschlüssel = UUID, Glitzer = UUID + `*`.
- Jeder bekommt die eigene Karte geschenkt (`points.json` → `cardstart`). Tausch/Verkauf: Mod schreibt moddata `cards` [{id,u,t,act:"gib"|"verkauf",card,to}], shop.py prüft und bucht in `points.json` → `cardmoves`; Verkauf nur Doppelte (`KARTE_VERKAUF`, Glitzer ×2).
- Ausgabe `docs/data/cards.json` {set, own, packs (letzte 15 pro Spieler), feed, sell, seen}. Seite: Reiter `#karten` (`cardsView` nutzt den Container `#sh`), `cardEl`, `packOpen` (localStorage `cardsOpen`), `cardOf` im Profil. Schalter `overrides.showCards`.
- Mod: `/karte`, `/karte gib <Spieler> <Karte>`, `/karte verkaufen <Karte>` (Glitzer: Wort „glitzer“), lädt `data/cards.json`; `myCards()` zieht noch nicht verbuchte Aktionen (t > seen) ab.

## 👹 Community-Boss
- fetch_stats.py `boss()` → `docs/data/<server>/boss.json` {week, key, name, emoji, hp, base (damage-Stand am Wochenstart), dmg, total, defeated, killer, names, history (12)}. Schaden = Stat `damage` (damage_dealt / 10). HP automatisch = Schnitt der letzten 4 Wochen × 1,15 (erste Woche: letzte 7 Tage × 1,1), mind. 1000. Admin: `overrides.boss.hp[week][server]`, `.pick[week][server]`, `showBoss`.
- shop.py: besiegt → `boss` für jeden mit Schaden, `boss_top` Top 3, `boss_kill` letzter Treffer (Schlüssel boss:/bosstop:/bosskill:).
- notify.py: „Neuer Boss“ und „besiegt“ (Schalter notify.boss). Seite: `bossBox` (Box `#boss`, Treffer-Animation über localStorage `boss:<srv>:<week>`).
- Mod: Bossleiste oben (Config `bossBar`, alle 5 s, live aus der Statistik der Online-Spieler: max(dmg, live − base)), Chat-Meldung beim Sieg, `/boss`. Jeder Spieler kann die Leiste für sich ausblenden: `/boss leiste aus` / `/boss leiste an` (auch `/boss aus|an`, `/boss leiste` = umschalten) → UUIDs in `config/livestats-bossbar.json`, gilt sofort und nach Neustart; Schaden zählt trotzdem. Compat: bossCreate/bossSync(…, hide)/bossPlayers(server, bar, hide)/bossHide/damageDealt/online/playerNameOf.


## 🔗 Seite verbinden (Jänner-Update 2027)
- Ablauf: Seite zeigt Code → im Spiel `/verbinden CODE` → Mod erzeugt Sitzung (sid + Schlüssel, 3 h, `config/livestats-sessions.json`) und schickt sie an ntfy-Kanal `<topic>-l-<CODE>` → Seite speichert sie (localStorage `lslink`).
- Befehle von der Seite: POST an `<topic>-c` {sid,n,t,cmd,arg,mac}; mac = HMAC-SHA256(Schlüssel, "sid|n|t|cmd|arg") (WebCrypto ↔ javax.crypto). Mod empfängt über EINE offene Leitung (`linkLoop`, eigener Faden „livestats-link-in“, ntfy `/json`-Stream, nur solange Sitzungen da sind; Wachhund: 2 min ohne Zeile → neu verbinden; 429 → mind. 60 s warten). KEINE Abfrage im Sekundentakt mehr (die alte 10-s-Abfrage konnte das ntfy.sh-Limit der Server-Adresse leeren → Käufe kamen nie an). Prüft Nonce, Alter (ntfy-Zeit > 45 s → NICHT ausführen, sonst Doppelkäufe nach „Keine Antwort“), Sitzung, Signatur, Ablauf, Uhrzeit (±5 min), Whitelist `WEB_CMDS`; führt `command()` im Server-Thread aus und antwortet IMMER an `<topic>-r-<sid>` {n, lines, bal} (eigener Faden `LX`, 1 neuer Versuch). Fehler-Antworten mit `err`: session/sig/expired (Seite trennt + öffnet Verbinden), time (Geräte-Uhr falsch), cmd. Log-Zeilen „Seiten-Verbindung …“, „Seite: /kaufen pack von Name“. Im Spiel: `/verbinden status`.
- Seite: `webCmd` wartet mit `ntfyWait` (SSE + ab 5 s Abfrage alle 5 s, since=2m), nach 35 s ohne Antwort prüft `ntfyHas`, ob der Befehl bei ntfy.sh angekommen ist, und sagt das in der Fehlermeldung. „🔧 Verbindung testen“ im Verbinden-Fenster (`linkTest`) zeigt jeden Schritt.
- Kanalnamen in `docs/data/link.json` (fetch_stats.py erzeugt sie einmal zufällig), Dienst-Adresse `overrides.linkServer` (Standard https://ntfy.sh), Mod-Config `linkServer`, `webLink`. Seite: `linkOpen`, `webCmd`, `webDo`, `toast`, Knopf `#lnk` unten rechts.

## 🃏 Karten-Versionen
- Schlüssel jetzt `UUID|b|s|g|h` (+ `*` = Glitzer); alte Schlüssel ohne `|` = Bronze (`card_key`, JS `ckey`, Java `normKey`). Werte-Bonus `KARTE_BONUS`, Ziehchancen `PACK_GEWICHT`, Verkauf `KARTE_VERKAUF` (alles in cards.json mitgeschickt). Karten-Objekt hat `mc` = Minecraft-Name.

## 👹 Eigene Bosse, Regeneration, Medaillen
- `BOSSE` in fetch_stats.py: (key, Name, Emoji, Regeneration nach h, % pro h); die ersten `BOSS_ROT` rotieren. Pixelbilder in index.html `BOSSART` (12×12). boss.json: `raw` (echter Schaden), `heal`, `total` = raw − heal, `healing`, `last_hit`, `regen`.
- shop.py `_boss_loot`: Medaillen (Top 3, gold/iron/copper_nugget mit Glanz) + Teilnahme-Urkunde (paper) → `rewards`; dauerhaft in points.json `medals` → `docs/data/medals.json` (Vitrine im Profil `medalsOf`).
- 🎨 Ressourcenpaket `docs/pack/livestats-pack.zip` (gebaut von `make_pack.py` aus BOSSART in index.html – alle 8 Bosse haben Pixelbilder): 64×64-Texturen `livestats:<boss>_<gold|silber|bronze|urkunde>`. Überschreibt die Item-Definitionen von gold/iron/copper_nugget + paper mit `select` auf `custom_model_data` (strings[0]) – Fallback = Vanilla, also ohne Paket ganz normale Items. shop.py `_boss_loot` setzt `model` in rewards.json (nur Bosse aus `docs/pack/pack.json → bosses`), die Mod (`Compat.giveItem(..., model)`) baut das Item per `ItemStack.CODEC` mit `minecraft:custom_model_data`. pack.mcmeta min_format 69 (1.21.10) – max 199 (26.3 ≈ 97). Einrichten: server.properties `resource-pack=…/pack/livestats-pack.zip`, `resource-pack-sha1`, `require-resource-pack=false` – fertige Zeilen im Admin (Tab „🏆 Turnier & Boss“). Neuer Boss → `python make_pack.py` + neue sha1 eintragen. Zip ist deterministisch (gleicher Inhalt = gleiche sha1).
- 🔁 Neu verteilen (Admin, Boss-Kasten je Server, für den besiegten Boss dieser Woche bzw. die letzte Boss-Woche): `overrides.boss.reissue["<srv>:<woche>"] = Runde` → shop.py hängt `:r<Runde>` an die IDs von medaille/urkunde → neue IDs, die Mod gibt sie jedem (nochmal). Alte Items entfernt der Admin selbst (/clear). Punkte/Karten/XP werden NICHT doppelt vergeben.
- Belohnungen SOFORT nach dem Sieg (seit 1.1.2027, vorher erst montags): `_boss_weeks()` = history + laufende Woche, sobald `boss.json → defeated` gesetzt ist. Punkte (boss/bosstop/bosskill), Medaillen/Urkunden, Boss-Karten und Season-XP kommen damit beim nächsten Lauf; die Schlüssel sind dieselben wie beim Wochenwechsel → nichts doppelt. fetch_stats `boss()` friert nach dem Sieg den Schaden ein (Rangliste fix). `medals[...].day` = Tag des Siegs (für Items, Karten-Datum, Season-Monat). Entkommt der Boss, gibt's Medaillen/Urkunden wie bisher am Montag.

## 🎁 Item-Belohnungen
- `docs/data/rewards.json` {items:[{id,u,srv,item,name,lore,glint,day}]} (45 Tage). Mod `rewardTick` (30 s) gibt sie Online-Spielern auf dem passenden Server (`srv`), merkt sich `config/livestats-rewards.json`. Neue Item-IDs müssen in beiden `Compat.item()` stehen.

## 📜 Tägliche Quests
- quests.py `POOL` (Statistik-Quelle, Teiler, Mengen leicht/mittel/schwer), `for_day(Tag)` wählt 3. fetch_stats.py `quests()` → `data/<server>/quests.json` {day,q,base,done,prog,hist(40 Tage)}.
- shop.py `_quest_rewards`: Punkte pro Quest, Bonus für alle 3 + Monats-Stempel (`MONAT`-Item, max. 30) + Sammelheft (bundle) als Item-Belohnung.
- Mod: `/quests` und `questTick` (2 min) lesen live `<welt>/stats/<uuid>.json` nach `Compat.saveAll`.

## 🎟️ Season-Pass
- shop.py `_season`: Monat = Season (ab 2027-01), XP aus points.json-Schlüsseln (`SEASON_XP`…) + Spielzeit (months.json) + Boss-Teilnahme; 30 Stufen à 150 XP; `season_reward()`; Season-Artikel (`season_items`, `buy: false`, Rahmen-Wert `s01`–`s12` = FRAMES in index.html). → `docs/data/season.json`. Seite `#season` (`seasonView`), Profil-Chip `seasonOf`. Mod `/season`.

## 📬 Wochenbericht / 📊 Statistik
- weekly_dm.py (montags ab 9 Uhr, Bot-Token `DISCORD_BOT_TOKEN`, IDs aus moddata `discord` via `/discord <ID>`), Bild mit Pillow (nutzt recap.py). Test: Workflow „Discord-Test“.
- Mod `/statistik [Name]` aus stats.json, cards.json, season.json, medals.json.

## Abstimmen/Rekorde auf der Seite, Boss-/Sammler-Karten, Tausch, Duelle
- `WEB_CMDS` (Mod) zusätzlich: rekord, vote, sdm, wette, like. Seite: `recBox(res,k,score,nb)` trägt neue Bestwerte automatisch ein (overrides.autoRec=false schaltet ab), Knöpfe in pollBox/somBox/Wetten/Galerie, wenn verbunden.
- Sonderkarten (`special_cards()` in shop.py → cards.json `special`): `boss-<key>|x` (für jeden, der beim besiegten Boss Schaden gemacht hat, Platz 1 = Glitzer; aus points.json `medals`) und `heft-JJJJMM|x` (volles Sammelheft). Vergabe über points.json `cardgrant`; erscheinen auf der Seite wie ein Pack zum Aufdecken (item boss/heft).
- Volles Sammelheft: `heft_cap(Monat)` = min(30, Tage − 1). Voll → `heftvoll:` Punkte, goldenes Sammelheft (yellow_bundle) als Item, Sammler-Karte.
- Tausch: moddata `trades` [{id,n,u,name,to,toName,give,want,t,st open|done|ab|zurück}] – annehmen erzeugt zwei `cards`-Aktionen (gib). Nur auf dem Server, auf dem das Angebot liegt.
- Duelle: moddata `duels` [{…,card,stake,st,card2,stat,va,vb,win,td}]. Mod würfelt den Wert (Hash aus id+Annehmer), Glitzer +1. shop.py bucht nur Verlierer → Gewinner (`duel:` spent, `duelwin:` earned), ungültig, wenn der Verlierer zu wenig hat. Offene Herausforderungen sind in `balance()` reserviert. `DUELL_MAX` = 100.
- `myCards()` zählt jetzt auch noch nicht verbuchte eingehende Karten.

## 🧍 3D-Skin, ❓ Befehls-Hilfe, Season-Looks
- 3D-Skin: `skin3d(pb,p,auto)` in index.html, Bibliothek skinview3d 3.4.2 von jsDelivr (`SV3D_URL`), lädt erst im Profil (Profil-Seite automatisch, Fenster/„Daten sparen“ per Knopf; Besucher-Einstellung `PREF.skin3d`, Admin `overrides.skin3d`). Skin aus `skins/<hash>.png` (gleiche Herkunft, nötig für WebGL), sonst mc-heads. `sv3Stop()` räumt beim Seitenwechsel auf, IntersectionObserver pausiert außerhalb des Bildschirms.
- Befehls-Hilfe: Seite `#befehle` (`helpView`, Daten in `HCATS`/`HCMD`) – bei neuen Mod-Befehlen dort UND in `/hilfe` (Mod, command()) eintragen!
- Season-Look: `season()` wählt nach Datum (Ostern berechnet `easter()`), `deco()` zeichnet: winter, xmas, newyear (Feuerwerk + Countdown-Pille `.nyb`, um Mitternacht viel mehr Raketen), valentin, ostern, fruehling, sommer, herbst, halloween. Admin-Auswahl `overrides.deco`.

## 📅 Monatskarten und Monatswertung
- shop.py `month_cards()`: am ersten Lauf eines Monats (ab 2027-01) für jeden, der im Vormonat ≥ `MONATSKARTE_MIN` Minuten gespielt hat (seit 1.1.2027 nur Winter – früher alle Server zusammen), eine Karte `m<JJJJMM>-<uuid>|x` (kind „monat“, pid, mname, basis, color, emoji). Werte aus `_month_stats()` = snapshots.json (Stand vor dem Vormonat → Stand vor dem Monatsersten); fehlt der Anfangsstand: letzte Woche. Eingefroren in points.json `monthcards`; jeder bekommt seine eigene über `cardgrant` (item „monat“ → Aufdecken auf der Seite). In Packs des laufenden Monats: `MONATSKARTE_CHANCE` (8 %).
- Mod: Monatskarten mit „monat“ oder Monatsnamen ansprechen (`monthWord`, `findMonthCard`), z. B. /karte gib Trosser fabi monat.
- Monatskarten nur aus Winter-Snapshots, Werte `MONATSKARTE_WERTE` = 60–95 (Bester = 95, nicht geteilt). `MONATSKARTE_VERSION` (jetzt 3): ist der gespeicherte Monat älter (`points.json → monthcards_v`), wird der laufende Monat neu berechnet; alte Liste in `monthcards_old`. Wer schon eine Karte hatte und jetzt nicht mehr dabei wäre → `alt` → wird gegen ein Ersatz-Pack getauscht.
- Rangliste: Zeitraum-Knöpfe „Dieser Monat“ / „Letzter Monat“ (`monthView`, aus snapshots.json).
- ntfy-Limit: ntfy.sh erlaubt pro Gerät 60 Anfragen, dann 1 alle 5 s. Die Seite wartet deshalb über EINE offene Verbindung (`ntfyWait`, EventSource `/<topics>/sse?since=`), mehrere Kanäle komma-getrennt; Senden über `ntfyPost` mit einem automatischen zweiten Versuch und verständlichen Fehlermeldungen (429 = zu viele Anfragen). Nie wieder in kurzen Abständen abfragen!
- `ntfyPost` sendet in drei Stufen: normales POST → POST mit `mode:"no-cors"` (Antwort wird nicht gelesen) → GET `/<topic>/publish?message=…`. Grund: bei manchen Browsern/Netzen kam „Failed to fetch“ beim POST, obwohl Lesen (SSE) ging. Doppelt ankommende Befehle ignoriert die Mod (Nonce). Scheitert alles, nennt die Meldung den passenden Befehl fürs Spiel.

## 🎟️ Season-Pass-Belohnungen (Version 3, ab 1.1.2027 abends)
- `season_reward()`: Punkte 1–9 = 10 ⭐, 11–19 = 15 ⭐, 21–29 = 20 ⭐; Packs auf 2/5/12/17/22/27; 10 Titel, 15 Rahmen, 20 Gold-Pack, 25 Season-Glanz (Effekt `e_sJJJJMM`, CSS `.fx-sMM`), 30 Champion = Titel + Gold-Pack + Champion-Karte (`champ-JJJJMM|x`, kind "champ", cardgrant `champ:<mo>:<u>`).
- Hatte eine Stufe früher etwas anderes (z. B. Pack auf 25), gibt's die neue Belohnung unter `season:<mo>:<u>:<stufe>:neu`; früherer Pack auf einer jetzigen Punkte-Stufe → keine Punkte extra.
- `_season_fix()` (einmal pro Monat, `points.json → seasonfix[mo].v` < `SEASON_VERSION`): senkt alte Punkte-Einträge auf den neuen Wert (Kontostand darf unter 0 gehen) und löscht Season-Packs auf Stufen, die jetzt keine Packs sind – nur wenn mit keiner Karte daraus schon etwas passiert ist (cardmoves). Protokoll in `seasonfix`.
- 🏆 Turnier der Woche: `_tour_winners()` liefert die Top 3 je Woche; Sieg `tour:<montag>` (40 ⭐, 80 XP), Platz 2/3 `tourplatz:<montag>:<platz>` (`turnier_platz` 20/10 ⭐, 40 XP) – erst ab `TOUR_PLATZ_AB` (Woche ab 28.12.2026), nicht rückwirkend.
