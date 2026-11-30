---
name: town-story-video
description: "Erstellt eine neue Folge der Serie „Town“ für TikTok und YouTube Shorts. Das sind düstere Mystery-Kurzgeschichten (35–45 s, 9:16, 1080×1920, 30 fps) mit blockigen 3D-Figuren in einer verregneten Kleinstadt, einer englischen KI-Erzählstimme, fetten Wort-für-Wort-Untertiteln, selbst erzeugtem Regen-, Donner- und Glocken-Sound und einem Ein-Wort-CTA („Comment TOWN“). Rendert komplett lokal mit three.js, Playwright, Kokoro-TTS und ffmpeg. Nutzen bei: Town-Story, neue Town-Folge, Teil 2 von Town, Regenschirm-Geschichte, „In this town you never…“, blockige 3D-Story im Regen, oder wenn jemand ein virales 3D-Story-Short in diesem Stil nachbauen oder fortsetzen will, auch ohne dass „Town“ fällt."
---

# Town – Story-Video-Serie

Jede Folge ist eine kleine Gruselgeschichte aus einer Stadt mit einer unerklärten Regel. Das Format funktioniert, weil es eine Neugier-Lücke aufmacht („Nobody knows why“), sie mit einem unheimlichen Bild auflädt und genau vor der Auflösung abbricht. Der Abbruch treibt die Kommentare („Comment TOWN“) und damit die Reichweite.

In `scripts/` liegt die komplette Pipeline von **Folge 1 „Never share your umbrella“**. Kopiere sie für jede neue Folge und passe sie an. Neu schreiben musst du sie nicht.

| Datei | Aufgabe |
|---|---|
| `scene.html` | three.js-Welt: Straße, Häuser, Laternen, Uhrturm, Shader-Regen, Figuren-Baukasten (`makeChar`, `makeUmbrella`, `faceTex`) und eine `switch (si)`-Szenenliste, deterministisch über `renderAt(t)` |
| `render.js` | Headless Chromium: rendert Standbilder (`stills`) oder Video-Frames direkt in ffmpeg (`video`), Teilbereich über `F0`/`F1` |
| `tts.py` | Kokoro-Stimme pro Szene. Schreibt `voice.wav` und `timeline.json` (Szenendauern + geschätzte Wortzeiten) |
| `captions.py` | ASS-Untertitel: 1–3 Wörter, aktives Wort gelb, Hook-Text oben, großes leuchtendes CTA-Wort |
| `sfx.py` | Regen, Drone, Herzschlag, Donner, Glocke, Whoosh, Riser und Boom. Legt die Geräusche unter die Stimme und senkt sie dort ab. Schreibt `mix.wav` |

## Stil-Regeln (warum es funktioniert)

- **Look:** blockige Figuren (Würfelkopf mit gemaltem Gesicht), blaugrauer Nebel `#55697f`, nasse dunkle Straße, warme Laternen und Fenster, orange Herbstbäume, ein gelber Schirm als einziger knalliger Farbakzent. Halte es generisch und erfinde eigene Figuren, also keine Namen, Logos oder Charaktere aus echten Spielen.
- **Hook in Frame 1:** Starte mit dem dramatischsten Bild der Folge und dem Hook-Text oben („THIS TOWN HAS ONE RULE“ oder ähnlich). Kein langsamer Establishing-Shot zu Beginn, denn die ersten 1–2 s entscheiden, ob gewischt wird.
- **Schnitt:** eine Szene pro Sprechzeile, 2–4 s. Jede Szene braucht eine Bewegung: Push-in, Orbit, Kran oder Figuren-Aktion. Federnde Bewegungen laufen über `spring()`.
- **Bild folgt Wort:** Die großen Momente sitzen auf dem Schlüsselwort (die Uhr springt bei „thirteen“, Köpfe drehen sich bei „quiet“). Die Wortzeiten stehen in `timeline.json`.
- **Ton:** Regen läuft immer. Bei „Stille“-Momenten wird er leiser und ein Herzschlag kommt dazu. Donner oder Blitz gibt es beim Höhepunkt, Riser und Boom auf das CTA-Wort.
- **Untertitel:** Inter Display Black, weiß mit schwarzer Kontur, aktives Wort gelb, Schlüsselwort des Schreckens rot. Wörtliche Rede einer Figur kursiv in Hellblau.
- **Ende:** Breche vor der Auflösung ab, dann folgt „Want part two? Comment TOWN.“ Die letzte Einstellung entspricht der ersten, so entsteht eine nahtlose Schleife.

## Ablauf für eine neue Folge

1. **Geschichte (8–11 Zeilen, Englisch, ~90–110 Wörter):** Regel → „Nobody knows why“ → Figur bricht die Regel (oft unwissend) → Stadt reagiert (Stille, Blicke, Fenster) → übernatürliches Zeichen → Warnsatz einer Figur → Andeutung, was mit dem Letzten passiert ist → CTA. Für Teil 2 knüpfst du direkt an das Ende der vorigen Folge an und öffnest eine neue Lücke. Zeig dem Nutzer den Text kurz, bevor du renderst.
2. **Arbeitsordner anlegen** (im Scratchpad): kopiere `scripts/*` hinein und führe dort `npm init -y && npm i three@0.170.0` aus. Playwright ist vorinstalliert, starte Node mit `NODE_PATH=/opt/node-tools/node_modules`.
3. **Stimme:** Kokoro liegt in GitHub-Releases (Hugging Face ist oft gesperrt). Das sind etwa 330 MB, frag deshalb vorher nach Erlaubnis:
   `curl -L -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx` (und analog `voices-v1.0.bin`), danach `pip install kokoro-onnx soundfile`.
   Trag in `tts.py` die Zeilen in `SCENES` ein (eine Liste pro Szene, Erzähler `am_michael`, Figurenstimme z. B. `am_puck` mit Tempo 0.85). Setz `MIN` auf die Mindestdauer pro Szene und führe `KOKORO_DIR=./models python3 tts.py` aus.
   Hat der Nutzer vidIQ-Credits, geht auch `vidiq_voiceover_generate`. Dann musst du die Zeiten in `timeline.json` aber selbst bauen.
4. **Szenen bauen:** In `scene.html` passt du `DEFAULT_DUR` (Anzahl = Szenen) und die `switch (si)`-Fälle an. Neue Orte, Requisiten und Figuren baust du aus `box()`, `makeChar({...expr})` und `makeUmbrella()`. Alles hängt nur von `t` ab (kein Zustand), sonst stimmen Teil-Renders nicht mit dem Rest überein. Synchronisiere Schlüsselmomente auf die Wortzeiten aus Schritt 3.
5. **Standbilder prüfen, bevor du lange renderst:**
   `node render.js stills 540 960 stills <eine Zeit pro Szene>` und dann `hstack` zu einem Kontaktbogen zusammenfügen und ansehen. Typische Fehler sind Laternenmasten, Bäume oder Passanten zwischen Kamera und Motiv (Objekte pro Szene ausblenden oder die Kamera versetzen), Figuren außerhalb des schmalen 9:16-Bildes und ein falsch geneigter Schirm (`holdUmbrella(char, umb, armIndex, tiltX, tiltZ)`).
6. **Volles Rendern** (~0,9 s pro Frame bei 1080×1920, ~17 min für 38 s; läuft im Hintergrund):
   `node render.js video 1080 1920 video_raw.mp4 30 "$(python3 -c "import json;print(','.join(str(m['dur']) for m in json.load(open('timeline.json'))))")"`
   In der Wartezeit erledigst du Untertitel und Ton. Einzelne Szenen korrigierst du später mit `F0=<frame> F1=<frame> node render.js video ... patch.mp4 ...`. Spleiße den Patch dann per ffmpeg `trim`/`concat` ein, statt alles neu zu rendern.
7. **Untertitel und Ton:** führe `python3 captions.py` und `python3 sfx.py` aus. Die Untertitel prüfst du per ffmpeg `subtitles=` auf ein Standbild zu ein paar Zeitpunkten. In ASS steht `\N` außerhalb der `{}`, und Inline-`\fscx` bricht die Pop-Animation, also bei Wort-Hervorhebung nur die Farbe ändern. Die Geräusche sollen etwa 8 dB unter der Stimme liegen.
8. **Finale Datei:**
   `ffmpeg -i video_raw.mp4 -i mix.wav -vf subtitles=captions.ass -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -shortest -movflags +faststart town-epN-<slug>.mp4`
   Zieh danach einen Kontaktbogen aus dem fertigen Video und sieh ihn an. Sag dem Nutzer ehrlich, dass du den Ton nicht anhören konntest.
9. **Post-Texte mitliefern** (zum Kopieren, Englisch):
   - TikTok: Hook-Satz + „Part N+1? Comment TOWN 👇“ + `#story #storytime #animation #creepy #mystery #fyp`
   - YouTube Shorts: Titel `<Hook> ☔️ #shorts` (≤100 Zeichen), Beschreibung mit 2–3 Sätzen Story, CTA, Abo-Satz und Hashtags, dazu eine Tag-Liste und den Hinweis „nicht für Kinder“ sowie „synthetische Inhalte: ja“ (KI-Stimme)
   - eine Frage als ersten Kommentar zum Anpinnen
   Poste oder plane nur, wenn der Nutzer es ausdrücklich will, und frag dann nach Konto, Zeitpunkt und Sichtbarkeit.

## Folgen bisher

- **Folge 1 „Never share your umbrella“** (38 s): Mia teilt ihren gelben Schirm mit dem durchnässten Leo → die Straße verstummt → Gesichter in allen Fenstern → die Turmuhr schlägt XIII → Leo: „You shouldn't have done that.“ → Das letzte Mädchen, das geteilt hat, steht noch jede Nacht im Regen (geschlossener gelber Schirm neben ihr, sie dreht den Kopf). Offene Fragen für Teil 2: Wer ist das Mädchen? Was passiert um 13 Uhr? Was weiß Leo?
- **Folge 2 „Never say it three times“** (48 s, `videos/town-ep2-src/`): Spiegel-Legende mit dem Slang-Wort „huzz“. Jayden (Leos Cousin, rote Jacke, Kappe) sagt es im Schulklo dreimal, mit rotem Zähler 1/3 → 3/3 → Licht flackert → Regen bleibt in der Luft stehen → Leo stürmt rein („Don't!“) → Schwarzbild + Glocke → das Spiegelbild bewegt sich nicht mehr mit, grinst und sagt „Bruzz.“ → leeres Klo, aber Jayden steht noch im Spiegel → Flüstern „huzz… huzz… huzz…“ → „Comment HUZZ“. Technik: der Spiegel ist ein gespiegelter Zwillingsraum hinter einer Wandöffnung (`buildRoom(±1)`, `mirrorOf()`), so kann sich das Spiegelbild unabhängig bewegen. Offene Fragen: Wo ist Jayden? Was weiß Leo über den Spiegel?
- **Folge 3 „Nobody husses louder than Grandma“** (40 s, `videos/town-ep3-src/`): nach dem viralen „In This Town / huss huss huss“-Trend (Vorbild: 5,4 Mio. Views). Jede Nacht um 3 Uhr hört die Straße „HUSS! HUSS!“ aus der Garage → Mia und Leo schleichen hin → das Tor geht hoch: Oma Rose (83, Brille, Stirnband) boxt am Sandsack → „You two. Gloves on.“ → Trainings-Montage auf einen selbst gebauten Phonk-Beat (130 BPM), die ganze Stadt boxt im Takt, alle werden breiter → „Comment HUSS“. Technik: Huss-Chor aus 8 Kokoro-Stimmen (`huss_*.wav`), Schläge und „HUSS!“-Einblendungen hängen an denselben Zeitformeln in `scene.html`, `sfx.py` und `captions.py`. Lehre: Die Zweideutigkeit („was machen die da?“) treibt die Kommentare, aber die Auflösung bleibt harmlos. Keine Marken-Hashtags wie #roblox, denn das Video ist kein Roblox.
