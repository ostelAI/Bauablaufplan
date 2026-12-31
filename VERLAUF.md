# Verlauf

## Idee

Beim Ausbau des Hauses ist sehr viel zu tun. Statt einer Excel-Liste eine kleine App:
Aufgaben hinzufügen, abhaken, nach Gewerken sortieren, den Fortschritt sehen und nichts vergessen.

## Umgesetzt

- Aufgaben mit Gewerk, Raum, „Selbst/Handwerker“, „Wichtig“ und Notizen
- Abhaken mit einem Tipp, das Erledigt-Datum wird gespeichert
- Gesamtfortschritt in Prozent, dazu eine Kachel mit Balken für jedes Gewerk
- Gewerke als Leiste zum Wechseln, mit Anzahl der offenen Aufgaben
- Gewerke umbenennen, löschen, neu anlegen (Einstellungen)
- Suche, Filter offen / erledigt / alle
- Backup: als JSON speichern, laden, in die Zwischenablage kopieren
- 10 Gewerke und Start-Aufgaben aus dem aktuellen Stand vorbelegt (Schlacke raus,
  Dünnbett oder Rolljet, Styropor, Estrich, Feinzement durch den Fußbodenleger, Parkett im Wohnzimmer …)
- Umbenannt von „Hausausbau“ in **Bauablaufplan**, in der Oberfläche überall „Gewerke“ statt „Kategorien“
  (der `localStorage`-Schlüssel bleibt `hausausbau-v1`)
- 10.12.2026: Repo angelegt, App läuft über GitHub Pages
- 10.12.2026: **Abgleich zwischen Rechner und iPhone über Supabase.** Wunsch: nur für Rechner und
  iPhone, kein Firebase („haben wir sonst auch nicht“), als eigene App, nicht im Haushaltsbuch.
  Umsetzung: dasselbe Supabase-Projekt und derselbe Login wie Haushaltsbuch/Familienplaner,
  eigene Tabellen `bau_gewerke`/`bau_aufgaben` (`schema.sql`). Offline wird weitergearbeitet,
  und die Änderungen werden nachgeholt. Oben steht ein Status („Synchron“, „Offline“, „Nur lokal“), der Login
  liegt in den Einstellungen unter „Abgleich“. Ohne Anmeldung läuft die App weiter nur lokal.

- 10.12.2026: **Reihenfolge per Ziehen.** Wunsch: Die Aufgaben innerhalb eines Gewerks nach Priorität
  verschieben können, nicht nur „Wichtig“ setzen. Umsetzung: Griff ⋮⋮ rechts an jeder offenen Aufgabe,
  sichtbar in der Ansicht eines Gewerks (nicht in „Alle“, nicht bei Suche). Im Gewerk gilt nur die
  eigene Reihenfolge, „Wichtig“ bleibt als Markierung. In „Alle“ stehen wichtige Aufgaben zuerst,
  danach geht es nach Gewerk und Reihenfolge. Neue Aufgaben kommen ans Ende ihres Gewerks.
  Supabase: neue Spalte `bau_aufgaben.position` (Nachtrag in `schema.sql`).
- 10.12.2026: **App-Icon**: oranges Haus mit Haken und Fortschrittsbalken auf dunklem Grund
  (`icons/`, `manifest.json`), für den Home-Bildschirm und als Favicon.

- 10.12.2026: **Wichtiges fällt in der Hauptansicht auf.** Wunsch: Hat ein Gewerk eine wichtige offene
  Aufgabe, soll man das in der Übersicht sofort sehen, mit einem großen, schwebenden Ausrufezeichen.
  Umsetzung: Die Kachel bekommt einen orangen Rahmen, oben rechts ein pulsierendes „!“ und die Zeile
  „⚠ 1 wichtige Aufgabe offen“. In der Gewerk-Leiste oben steht ein kleines „!“. Ist die Aufgabe
  erledigt, verschwindet alles wieder.

- 10.12.2026: **Version 1.0.0 + Update-Prüfung.** Wunsch: Versionsnummer oben, um Handy und Laptop
  zu vergleichen (am Handy lief noch der alte Stand). Umsetzung: „Version x.y.z“ unter dem Titel.
  Die App fragt `version.json` ohne Cache ab, beim Start und bei jeder Rückkehr zur App. Ist sie neuer,
  lädt die App sich einmal selbst neu (`?v=…` umgeht den Cache), sonst steht oben „Update laden“.

- 10.12.2026: **1.0.1 – einfachere Navigation.** Wunsch: Tippen aufs Haus führt zurück zur Übersicht.
  Die Reiter-Leiste (Alle, Abriss …) und die komplette Liste unter den Kacheln braucht es nicht, die
  Kacheln reichen. Umsetzung: Übersicht = Gesamtfortschritt + Kacheln (Liste nur als Suchergebnis).
  Im Gewerk oben „‹ Übersicht“ + Name des Gewerks, der Fortschritt gilt dann für dieses Gewerk.
  Zurück geht über das Haus, den Knopf, die Zurück-Geste am iPhone oder die Zurück-Taste (Browser-Verlauf).

- 10.12.2026: **1.0.2 – Als Nächstes, Wartet auf, Fristen.** Wunsch: in der Übersicht sehen, was als
  Nächstes dran ist, und diese Liste nach Priorität verschieben können. Dazu „wartet auf …“ und Fristen
  mit Rot bei Überfälligem. (Fotos und Kosten ausdrücklich nicht, Kosten macht Christian im Haushaltsbuch.)
  Umsetzung:
  - Karte „⭐ Als Nächstes“ oben in der Übersicht. Sie enthält alle offenen „Wichtig“-Aufgaben über alle Gewerke,
    mit eigener Reihenfolge per Ziehen (Feld `npos`, DB `next_pos`). Sie zeigt 5, „Alle N anzeigen“ klappt
    den Rest auf. Neu als wichtig markierte Aufgaben kommen ans Ende.
  - Formular: „Frist“ (Datum, DB `due`) und „Wartet auf“ (Text mit Vorschlägen, DB `waiting`).
  - Liste: „📅 Fr., 12.12.“, „📅 heute fällig“ (orange), „⏰ überfällig“ (rot, Karte mit rotem Rand), „⏳ wartet: …“ (blau).
  - Kachel: roter Rahmen + „⏰ N überfällig“, wenn im Gewerk etwas überfällig ist.

- 10.12.2026: **1.0.3 – Sortiermodus statt Ziehen, Stufe „Als Nächstes“.** Problem am Handy: Beim
  Scrollen mit dem Daumen rechts hat man aus Versehen Aufgaben gezogen. Außerdem lief „Als Nächstes“ voll,
  weil jede wichtige Aufgabe darin landete, auch solche, die erst später dran sind.
  Umsetzung:
  - Kein Ziehen mehr. Knopf „↕ Reihenfolge“ (an der Karte und im Gewerk) schaltet den Sortiermodus ein:
    große Pfeile ▲▼ rechts, kein Abhaken/Bearbeiten, kein „+“, keine Suche. „✓ Fertig“ beendet ihn,
    ebenso das Verlassen der Ansicht.
  - Drei Stufen: Normal · Wichtig · ⭐ Als Nächstes (`prio` 0/1/2). In der Karte stehen nur Aufgaben mit
    Stufe 2, ohne Begrenzung auf 5. Wichtig (1) und Als Nächstes (2) lösen beide das „!“ an der Kachel aus.
  - Beim Update bleiben die bisher wichtigen Aufgaben auf „Wichtig“. Die Karte füllt Christian selbst.

- 10.12.2026: **1.0.4 – Top 5 + Rangliste.** Wunsch: In der Übersicht sollen immer 5 Aufgaben sichtbar sein.
  Als Nächstes sollen sich aber beliebig viele markieren lassen (auch 50). Beim Sortieren sollen alle
  erscheinen, damit man auswählen kann, welche in die sichtbaren 5 kommen.
  Umsetzung: Die Karte zeigt Platz 1–5 der Rangliste, darunter steht „+ N weitere in der Rangliste“. Ist eine
  erledigt, rückt die nächste nach. Im Sortiermodus stehen alle mit Platznummer (1–5 orange) und einer
  Trennlinie nach Platz 5, dazu ein grüner Knopf „ganz nach oben“ neben ▲▼ (auch im Gewerk).
  Außerdem: **Favoritenstern ☆/★** rechts an jeder offenen Aufgabe (im Gewerk und in der Karte). Ein Tipp
  nimmt sie in „Als Nächstes“ auf (ans Ende der Rangliste), ein zweiter nimmt sie heraus (Stufe → „Wichtig“).
  So muss man nicht mehr extra das Formular öffnen.

- 16.12.2026: **1.0.5 – Reiter „Notizen“.** Wunsch: schnell aufschreiben können, was man sich gerade nicht
  merken kann (z. B. „noch Schrauben“, „Holzfaserplatten“), damit die App es hat.
  Umsetzung:
  - Unten eine Leiste mit zwei Reitern: ✅ Aufgaben und 📝 Notizen (Zahl = offene Notizen). Der zuletzt
    offene Reiter bleibt gemerkt (`bauablaufplan.tab`). Tipp aufs Haus im Titel führt zurück zu den Aufgaben.
  - Notizen: Eingabefeld + „Merken“ (oder Enter), neueste oben, Abhaken = erledigt/gekauft, „Erledigte löschen“,
    Suche. Antippen öffnet Bearbeiten mit Löschen und „→ Aufgabe“ (legt eine Aufgabe in „Einkauf & Material“
    an und hakt die Notiz ab).
  - Abgleich über neue Tabelle `bau_notizen` (Nachtrag 1.0.5 in `schema.sql`). **Muss Christian im SQL Editor
    ausführen.** Bis dahin bleiben Notizen nur auf dem Gerät, Aufgaben laufen normal weiter.
  - Backup enthält jetzt auch `notes`; „Alles löschen“ löscht auch die Notizen.

- 17.12.2026: **1.0.6 – Reiter „Einkauf“ und „Was ist neu“.** Wunsch: eigener Reiter Einkauf. Außerdem oben neben
  „Synchron“ ein „What's New“, das bei Aktualisierungen aufblinkt und beim Öffnen angezeigt wird, damit jeder,
  der die App hat, liest, was neu ist.
  Umsetzung:
  - Dritter Reiter 🛒 Einkauf (Zahl = offene Einträge). Gleiche Ansicht wie Notizen, eigene Texte („Dazu“,
    „Gekauft“, „Gekaufte löschen“). Beide Listen liegen in `state.notes` bzw. `bau_notizen`, unterschieden über
    `liste` ('notiz' | 'einkauf'). Eintrag antippen → „🛒 Zum Einkauf“ / „📝 Zu den Notizen“ verschiebt ihn.
  - Nachtrag 1.0.6 in `schema.sql` (Spalte `liste`). **Muss Christian im SQL Editor ausführen.** Bis dahin bleiben
    Notizen und Einkauf nur auf dem Gerät (die App merkt die fehlende Spalte und lädt dann nichts hoch).
  - „✨ Neu“ (Deutsch statt „What's New“) sitzt oben neben der Versionsnummer, weil neben „Synchron“ am iPhone der
    Titel abgeschnitten wurde. Blinkt, solange die neue Version nicht gelesen ist. Nach einem Update
    öffnet sich „Was ist neu?“ beim Start von selbst und geht nur mit „Gelesen ✓“ zu. Inhalt: Liste `NEWS` in
    index.html, gelesene Version unter `bauablaufplan.gelesen`.

- 18.12.2026: **1.0.7 – Reiter „Grundriss“ (Schritt 1 von 3).** Wunsch: Grundriss wie eine richtige Bauzeichnung
  (Außenwände, verbundene Räume, Maße, Symbole, später 3D). Entscheidung: nicht neu bauen, sondern den vorhandenen
  **Grundrissplaner** (Repo ostelAI/Grundrissapp, hat schon Wände, Räume, Türen/Fenster, Maße, Etagen, 3D) im
  Bauablaufplan **einbetten**.
  Umsetzung:
  - Vierter Reiter 📐 Grundriss: Grundrissplaner im iframe (`../Grundrissapp/?embed=bau`, lokal Port 8765),
    füllt den Platz zwischen Kopf und Reiterleiste. Öffnet direkt das zuletzt benutzte Projekt.
  - Räume werden nach dem Fortschritt ihrer Aufgaben eingefärbt (rot/gelb/grün) und zeigen „N offen“ bzw.
    „✓ fertig“. Zuordnung über den Raumnamen (Feld „Raum“ der Aufgabe, Groß-/Kleinschreibung egal).
  - Raum antippen → in der Seitenleiste „Aufgaben in diesem Raum“ → „Aufgaben ansehen“ öffnet im Bauablaufplan
    ein Blatt mit allen Aufgaben des Raums (abhaken, bearbeiten, „+ Aufgabe“ mit vorbelegtem Raum).
  - Das Feld „Raum“ im Aufgabenformular schlägt auch die Räume aus dem Grundriss vor.
  - Grundrissplaner dazu auf 1.2.2. Die Zeichnung liegt weiterhin nur auf dem Gerät (IndexedDB).
  - Nächste Schritte: (2) Bauzeichnungs-Symbole (Ofen, Schornstein/Esse, Glas, Türaufschlag, Maßketten …),
    (3) Abgleich der Zeichnung über Supabase.

- 18.12.2026: **1.0.8 – Planvorlage im Grundriss.** Wunsch: Im Grundriss sind nur Beispielpläne, das echte Haus soll
  rein. Umsetzung im Grundrissplaner (1.2.3): pro Stockwerk eine Planvorlage (Foto oder PDF, PDF über pdf.js vom CDN,
  bei mehreren Seiten wird gefragt). Sie liegt halb durchsichtig unter dem Raster. „📏 Maßstab setzen“: zwei Punkte
  einer bekannten Strecke + echte Länge → Vorlage wird skaliert. „✋ Verschieben“, „↻ 90° drehen“, Deckkraft,
  Breite, Ersetzen, Entfernen. Gespeichert auf dem Gerät wie Fotos. Im Bauablaufplan nur „Was ist neu“ ergänzt.

- 18.12.2026: **1.0.9 – Grundriss-Abgleich (Schritt 3).** Wunsch: Was im Reiter Grundriss gezeichnet wird, soll auf
  Handy und Rechner gleich sein. Umsetzung im Grundrissplaner 1.2.4: eigener Abgleich über Supabase (gleiche Sitzung,
  gleicher Haushalt). Je Projekt eine Zeile in `bau_grundriss`, Bilder einmalig in `bau_grundriss_bilder`.
  Hochladen nach jedem Speichern, Laden beim Start, bei Rückkehr zur App, live per Realtime und jede Minute.
  Geändert = Inhalt weicht vom zuletzt abgeglichenen ab (Hash); bei Änderungen auf beiden Seiten gewinnt die jüngere.
  Löschen wirkt auf allen Geräten. Vorhandene Zeichnungen werden beim ersten Abgleich hochgeladen.
  Nachtrag 1.0.9 in `schema.sql`. **Muss in Supabase ausgeführt werden**, bis dahin bleibt der Grundriss lokal.

- 18.12.2026: **1.0.10 – Wandfotos in 3D (Grundrissplaner 1.2.5).** Idee von Christian: ein Foto an einer Wand soll in der
  3D-Ansicht auf der Wand liegen, als Raumansicht „wie es jetzt aussieht“. Schritt 1 umgesetzt: Foto antippen →
  Wandseite wählen (Raumname je Seite), Foto über die ganze Wand gespannt, Türen/Fenster ausgespart, gleicht mit ab.
  Schritt 2 (später): Foto gerade ziehen über die 4 Wandecken im Foto.

- 18.12.2026: **1.0.11 – Wandfotos gerade ziehen (Grundrissplaner 1.2.6).** Schritt 2 der Wandfoto-Idee: nach dem
  Auflegen öffnet sich ein Editor, in dem die 4 Wandecken im Foto gesetzt werden (relatives Ziehen + Lupe, damit der
  Finger nichts verdeckt). Das Foto wird per Perspektiv-Entzerrung zu einem Rechteck und liegt unverzerrt auf der Wand.
  Original bleibt erhalten, Ecken jederzeit änderbar.

- 18.12.2026: **1.0.12 – Bemaßung (Grundrissplaner 1.2.7).** Christian fand die Wandmaße nicht schlüssig: Sie gingen von
  Knoten zu Knoten in der Wandmitte (Achsmaß) und waren an Knoten zerstückelt. Gewünscht „wie in SolidWorks / einer
  richtigen Zeichnung“: lichte Maße, Außenmaße, Wandstärken. Umgesetzt: lichte Raummaße innen an den Raumkanten,
  Maßketten außen (Öffnungen + Gesamtmaß, alle vier Seiten), Wandstärke in cm in der Wand; Messen fängt an
  Wandoberflächen. Die alten Achsmaße sind standardmäßig aus (Schalter „Wandlängen (Wandmitte)“).
  Noch offen aus dem Bauzeichnungs-Wunsch: Symbole (Ofen, Schornstein/Esse, Glas …).

- 18.12.2026: **1.0.13 – Maße ändern + eigene Maße wie SolidWorks (Grundrissplaner 1.2.8).** Maßzahl antippen
  (lichtes Maß, Gesamtmaß außen, Wandstärke) → Wert eingeben, wählen welche Wand rückt; die ganze gerade Wandflucht
  wird verschoben. Christians Rückmeldung zu eigenen Maßen: Punkte waren nur geschätzt (kein Eckenfang) und beim
  Verschieben wanderte das ganze Maß weg. Jetzt: Fang an Raumecken/Wandoberflächen, Maßlinie parallel wegziehen mit
  Hilfslinien zu den Messpunkten, Art waagrecht/senkrecht/ausgerichtet.

- 18.12.2026: **1.0.14 – Maßstil (Grundrissplaner 1.2.9).** Christian schickte eine SolidWorks-Zeichnung
  (Sideboardgestell) als Vorbild: dünne graue Linien, kleine offene Kreise an Messpunkten und Maßlinienenden,
  Zahl frei über der Linie, keine Pfeile/Kästchen. Alle Maße (automatische und eigene) darauf umgestellt.

- 18.12.2026: **1.0.15 – Nullpunkt + Maße direkt ändern (Grundrissplaner 1.2.10).** Christian: „36,5“ überall ist
  überladen; Maß antippen und Wert ändern statt Wand ziehen; fester Nullpunkt, von dem aus gemessen wird; beim Ändern
  (z. B. 6,46 → 10 m) muss alles parallel rücken, nie nur eine Ecke. Umgesetzt: Wandstärken nur an ausgewählter Wand,
  Nullpunkt im Messen-Werkzeug (fängt an äußeren Hausecken), Maß doppelt antippen → Wand(flucht) oder ganzes Haus
  (alle Stockwerke) rückt parallel, Nullpunkt bleibt. Fang ohne Wandmitte-Knoten (nur Ecken/Oberflächen).

- 18.12.2026: **1.0.16 – 3D-Vollbild (Grundrissplaner 1.2.11).** Wunsch: 3D-Fenster zu klein. Knopf ⛶ in der 3D-Leiste
  legt die 3D-Fläche über das ganze Fenster; eingebettet schickt der Grundriss `grundriss-fullscreen {on}`, der
  Bauablaufplan macht den Rahmen dann bildschirmfüllend (`body.planfull`). Wo verfügbar zusätzlich echtes Browser-
  Vollbild (iframe mit allow="fullscreen"); am iPhone reicht die CSS-Variante.

- 18.12.2026: **1.0.17 – Grundrissplaner 1.2.12.** Christian: Wohnzimmer (frei gezeichneter Raum) zog beim Ändern der
  Hausmaße nicht mit, Raumecken ließen sich nicht fangen, Außenmaß 10,46 stand doppelt, Wände sollen schraffiert wie in
  der Bauzeichnung sein. Umgesetzt: Raumecken hängen an Wandflächen und wandern mit; Fang an Wandecken, Innenecken an
  T-Stößen und Flächen; Maßkette nur bei echter Unterteilung; Wände hell mit kräftiger Kontur und 45°-Schraffur.

- 18.12.2026: **1.0.18 – Raumformen (Grundrissplaner 1.2.13).** Wunsch: beim Raum Formen wählen (Rechteck, Quadrat,
  Dreieck, Kreis) mit Maßen (Schenkel A/B, Durchmesser). Umgesetzt als Formauswahl in der Werkzeugleiste, Platzierung
  per Tipp (linke obere Ecke, fängt an Wandecken), Maße danach in den Raumdetails änderbar; Kreis zeigt nur Ø.

- 18.12.2026: **1.0.19 – Raumformen wie SolidWorks + Fang (Grundrissplaner 1.2.14).** Christian: erst Form wählen,
  dann aufziehen, dann die zwei Maße antippen und angleichen; außerdem Fang einstellbar (Ortho, Raster). Umgesetzt:
  zwei Punkte setzen (Ecke–Ecke bzw. Mitte–Rand) mit Live-Maßen, danach Maße antippbar (erster Punkt bleibt fest);
  Fang-Menü 🧲 mit Ecken & Wände, Raster (+ Weite), Ortho 90°.

- 18.12.2026: **1.0.20 – Grundriss-Ablauf wie SolidWorks (Grundrissplaner 1.2.15).** Christian: erst Außengrundriss,
  dann Innenwände, daraus sollen sich die Räume ergeben; Ecke ziehen machte alles schräg („Katastrophe“). Umgesetzt:
  Außenwände als Rechteck aufziehen (Außenecken), Außenmaß antippen; Räume automatisch aus allen umschlossenen Flächen
  (geteilte Räume behalten Namen); Wand ziehen = parallel, Ecke ziehen = beide Wandfluchten parallel; freie Raumecken
  bleiben rechtwinklig.

- 18.12.2026: **1.0.21 – Formen beim Wand-Werkzeug (Grundrissplaner 1.2.16).** Christian: Formen gehören nicht zum
  Raum. Umgebaut: Wand → Rechteck / Quadrat / L-Form (dritter Klick = Innenecke) als Außenwände; Raum-Werkzeug ohne
  Formen. Hinweis an Christian: alte Version im Cache → Strg+F5 bzw. App neu öffnen (Version unten auf der Startseite).

- 18.12.2026: **1.0.22 – Grundriss immer aktuell (Grundrissplaner 1.2.17).** Christian sah bei „Wand“ keine Form.
  Live war 1.2.16 korrekt; Ursachen: Auswahlfeld ohne Beschriftung („Einzelne Wände“ wirkte nicht wie eine Auswahl)
  und möglicher HTTP-Cache (GitHub Pages max-age 600) im iframe. Jetzt Beschriftung „Form“ und iframe-URL mit `&t=`.

- 19.12.2026: **1.0.23 – Treppen, feste Wände (Grundrissplaner 1.2.18 + 1.2.19).** Werkzeug „Treppe“ mit drei Formen.
  Christian: Wände sollen fest sein und nur über Maße änderbar; gezogene Wand lag quer über anderen, eigene Maße blieben
  stehen. Jetzt Standard „Wände fest“ (Schalter unter 🧲), Maße hängen an den Wänden, Durchschieben wird abgelehnt.
  Wandfoto fragt direkt nach der 3D-Seite. Offen: Treppenloch in der Decke darüber.

- 19.12.2026: **1.0.24 – Treppenloch (Grundrissplaner 1.2.20).** Boden oben und Zimmerdecke unten haben über der Treppe ein
  Loch, wenn die Treppe auf Höhe des oberen Stockwerks endet; pro Treppe abschaltbar. Raumfläche (m²) bleibt unverändert.

- 19.12.2026: **1.0.25 – Update-Fenster kurz, Maße verschiebbar (Grundrissplaner 1.2.21).** Christian musste bis ganz
  unten scrollen, um zu bestätigen. Jetzt nur der neueste Eintrag, ältere auf Knopfdruck, „Gelesen“ steht fest unten.
  Automatische Raum- und Außenmaße lassen sich an der Zahl oder Linie ziehen.

- 19.12.2026: **1.0.26 – Maße löschen (Grundrissplaner 1.2.22).** Automatische Maße einzeln löschbar (Zahl antippen),
  Maßketten auch als Ganzes; zurückholen unter „Bemaßung“.
- 19.12.2026: **1.0.27 – Feste Maße wie in SolidWorks (Grundrissplaner 1.2.23).** Eingegebene Maße sind fest, bis sie gelöst
  werden; Außenmaß bleibt bei Innenänderungen stehen; Farben blau/schwarz/grau; Wandstärke mit Auswahl und eigenem Maß.
- 19.12.2026: **1.0.28 – Schornstein, Wand als ein Stück (Grundrissplaner 1.2.24).** Schornstein über alle Stockwerke; Wände
  werden als Ganzes ausgewählt und gelöscht; Räume verschmelzen; Achspunkte und Achsmaße entfernt.
- 19.12.2026: **1.0.29 – Platzwahl und Treppenarten (Grundrissplaner 1.2.25).** Alle Objekte: Ecke, Wand oder frei; fest mit der
  Wand verbunden. Sechs Bauarten, Podest- und Spindeltreppen, Geländer.
- 19.12.2026: **1.0.30 – Trennen, Wandansicht, 3D-Steuerung, Objekte (Grundrissplaner 1.2.26 und 1.2.27).** Stück aus einer Wand
  schneiden; Wand von vorne mit Dosen, Schaltern, Türen und Maßen; WASD in 3D; 74 Objekte mit eigenen 3D-Formen.
- 19.12.2026: **1.0.31 – Bezug für Fenster und Türen (Grundrissplaner 1.2.28).** Frei wählbar, von wo und bis wohin gemessen wird;
  Abstand als festes Maß; Maße am Fenster, in der Maßkette und in der Wandansicht antippbar; Messen rastet an Fensterkanten ein.
- 19.12.2026: **1.0.32 – Ausbau, Leitungen, Material (Grundrissplaner 1.2.29 und 1.2.30).** Fußbodenaufbau mit Heizkreisen,
  abgehängte Decke mit Profil- und Plattenplan, Meterriss, Leitungen aller Medien, Versorgungsschacht, Materialliste mit Paketgrößen.
- 20.12.2026: **1.0.33 – Mehr Platz im Grundriss (Grundrissplaner 1.2.31).** Reiterleiste unten ausgeblendet, solange ein Projekt
  offen ist (Nachricht `grundriss-nav`), Reiter „Grundriss“ öffnet wieder das letzte Projekt (`bau-open`). Im Plan: Filter,
  zuklappbare Abschnitte, am Handy nur ansehen.
- 20.12.2026: **1.0.34 – Maße am Handy ändern (Grundrissplaner 1.2.32).** In 3D Fenster, Tür oder Dose antippen, Maß antippen,
  neuen Wert eingeben. Als Wand zählt am Handy nur der angetippte Abschnitt. Am Bauablaufplan selbst ist nichts geändert.
- 20.12.2026: **1.0.35 – Vollbild am iPhone (Grundrissplaner 1.2.33).** Wandansicht im Vollbild lag unter der Uhr, ✕ war nicht
  antippbar. `#viewPlan` hält jetzt die Ränder fürs iPhone selbst frei (`--sat/--sar/--sab/--sal`) und lädt den Grundriss mit `&safe=1`,
  damit der sie nicht doppelt abzieht. `planfull` liegt unter den Blättern (z-index 6), sonst ginge ein Raum-Blatt unsichtbar auf.
- 20.12.2026: **1.0.36 – Geschosse verwalten (Grundrissplaner 1.2.34).** Menü ▾ am gewählten Geschoss: umbenennen, duplizieren
  (direkt darüber oder ganz oben), Höhen, löschen. Am Bauablaufplan selbst ist nichts geändert.
- 20.12.2026: **1.0.37 – Treppenloch und Treppenhaus (Grundrissplaner 1.2.35).** Loch rechteckig, Kanten ziehbar, Treppenauge
  einstellbar, Treppen übereinander sind begehbar. Am Bauablaufplan selbst ist nichts geändert.
- 20.12.2026: **1.0.38 – Dach, Balkenlage und Keller (Grundrissplaner 1.2.36).** Sieben Dachformen mit Holzliste, Keller-Dialog
  mit Wänden und Treppe. Am Bauablaufplan selbst ist nichts geändert.
- 20.12.2026: **1.0.39 – Dachfenster und Gauben (Grundrissplaner 1.2.37).** Sechs Gaubenformen, Dachfenster und Lichtkuppeln mit festen
  Maßen, Schnittzeichnung und Holzliste. Am Bauablaufplan selbst ist nichts geändert.
- 27.12.2026: **1.0.40 – Wandstärken gleichen sich an (Grundrissplaner 1.2.38).** Außenmaß und gemessenes lichtes Maß sind beide fest,
  die Wandstärke ergibt sich daraus. Am Bauablaufplan selbst ist nichts geändert.
- 27.12.2026: **1.0.41 – Raummaße am Handy eintragen (Grundrissplaner 1.2.39).** Lichte Maße sind im Betrachter antippbar
  (Plan, Karte, Wandansicht). Am Bauablaufplan selbst ist nichts geändert.
- 27.12.2026: **1.0.42 – Zwischenebene, Zählerschrank, Leitungsbögen (Grundrissplaner 1.2.40).** Räume mit eigener Bodenhöhe samt Stufen
  und passender Kellertreppe. Am Bauablaufplan selbst ist nichts geändert.
- 27.12.2026: **1.0.43 – Aufziehen und Zwischenpodest (Grundrissplaner 1.2.41).** Treppen, Objekte und Wände mit Griffen aufziehen,
  Podeste mit angedockten Treppen. Am Bauablaufplan selbst ist nichts geändert.
- 27.12.2026: **1.0.44 – Treppe nach unten, Zwischengeschoss als Reiter, Dosen in der Laibung (Grundrissplaner 1.2.42).** Treppen im Treppenhaus
  sind unten offen, „Abbrechen“ in Dialogen behoben. Am Bauablaufplan selbst ist nichts geändert.
- 28.12.2026: **1.0.45 – Höhen und Schalterprogramm (Grundrissplaner 1.2.43).** Rohbauhöhe, Fußbodenaufbau und abgehängte Decke je Stockwerk oder Raum,
  Schalter + Steckdose im gemeinsamen Rahmen (Gira E2 anthrazit) mit Bestellliste. Am Bauablaufplan selbst ist nichts geändert.
- 28.12.2026: **1.0.46 – Objekte, Verankern, Wandanschluss (Grundrissplaner 1.2.44).** 60 neue Objekte mit Suche, Leiste immer nur mit einem offenen Abschnitt,
  Objekte an Linien verankern, lose Wandenden schließen an und bilden eigene Räume. Am Bauablaufplan selbst ist nichts geändert.
- 28.12.2026: **1.0.47 – Senkrechte Rohre (Grundrissplaner 1.2.45).** Fallrohre und Steigleitungen durch alle Stockwerke, Versatz, Entlüftung über Dach,
  sichtbares Gefälle beim Abwasser, Materialliste ergänzt. Am Bauablaufplan selbst ist nichts geändert.
- 28.12.2026: **1.0.48 – Vorsatzwand (Grundrissplaner 1.2.46).** Wand vor eine Mauer setzen (Trockenbau, wedi, OSB) mit Schnittbild, 3D-Schnitt und Material,
  Leitungen im Fußboden liegen in 3D im Boden. Am Bauablaufplan selbst ist nichts geändert.
- 29.12.2026: **1.0.49 – Material im Einkauf (Grundrissplaner 1.2.47).** Der Reiter „Einkauf“ zeigt das Material vom ganzen Haus aus dem Grundriss, komplett oder
  nach Gewerk, mit Haken, Teilmengen, Teilen, Drucken und Excel. Gekauftes liegt als Eintrag in `bau_notizen`, kein neuer Nachtrag in Supabase nötig.
- 29.12.2026: **1.0.50 – Preisvergleich im Einkauf (Grundrissplaner 1.2.48).** Preise je Händler eintragen, die App rechnet Mengenrabatt, Lieferung und Fahrt mit ein und
  schlägt vor, wo was gekauft wird. Preise kommen vom Nutzer: Löffler und RHG veröffentlichen keine, der Blitz-Shop lässt sich nicht automatisch lesen. Kein Nachtrag in Supabase nötig.
- 29.12.2026: **1.0.51 – Preisvergleich mit recherchierten Preisen.** Der Nutzer wollte Preise nicht selbst eintragen, sondern wissen, was ein guter Preis ist und wo es am günstigsten ist
  (wie idealo). Preise aus Online-Shops stehen jetzt fest in der App (`MARKT`, Stand `MSTAND`), eigene Angebote von Händlern vor Ort zählen weiter mit. Kein Nachtrag in Supabase nötig.
- 29.12.2026: **1.0.52 – Preise frischen sich selbst auf.** Wunsch des Nutzers: nur Trockenbau, Fußboden und Fußbodenheizung vergleichen, und die Preise sollen sich von selbst aktualisieren.
  GitHub Actions ruft montags und donnerstags die Artikelseiten ab (`preise/aktualisieren.py`) und schreibt `preise.json`, die App lädt die Datei. Hornbach bleibt von Hand gepflegt.
  Neu als Shop: heim-baustoffe.de. Kein Nachtrag in Supabase nötig.
- 29.12.2026: **1.0.53 – Zweiter Weg für die Preise.** Antwortet raw.githubusercontent.com nicht, lädt die App `preise.json` neben sich. Kein Nachtrag in Supabase nötig.
- 30.12.2026: **1.0.54 – Reiter „Boden“.** Höhen ab Meterriss je Raum (tiefste und höchste Stelle, bis zu 8 Punkte), gemeinsamer Fixpunkt, daraus Dicke von Styropor und
  Ausgleichsschüttung, Liter und Säcke. Die Maße für fünf Räume sind vorbelegt; angenommen ist, dass bis zur Rohdecke (Betonbohlen) gemessen wurde. Offen: Raumflächen und die höchste Stelle im
  Wohnzimmer trägt der Nutzer ein. Kein Nachtrag in Supabase nötig.
- 30.12.2026: **1.0.55 – Preise für den Bodenausgleich.** Der Grundriss ab 1.2.49 rechnet Leichtausgleichmörtel (`leicht`), gebundene Schüttung (`gsch`) und Abdeckplatten (`abpl8`) aus Messpunkten ab
  Meterriss. Der Reiter „Boden“ hier und die Messpunkte im Grundriss sind getrennt, noch nicht verbunden. daemmung.shop lehnt GitHub ab (403) und wird nicht mehr abgefragt. Kein Nachtrag in Supabase nötig.
- 30.12.2026: **1.0.56 – „Boden“ und Grundriss verbunden (Grundrissplaner 1.2.51).** Wunsch: alles nur einmal eintragen. Messpunkte, Fixpunkt und Aufbau stehen jetzt im Grundriss, der Reiter „Boden“ zeigt
  und ändert dieselben Werte. Bisherige Werte werden mit einem Tipp in die passenden Räume übernommen und bleiben im alten Eintrag gespeichert. Ausgleich mit EPS-Granulat als Fertigmischung oder zum
  Selbstmischen, Richtpreise dazu (nicht nachgeprüft). Kein Nachtrag in Supabase nötig.
- 30.12.2026: **1.0.57 – Karte „Was fehlt noch im Grundriss?“ (Grundrissplaner 1.2.52).** Wunsch: ein einfacher Überblick, wo noch Rohbauhöhen, Deckenstärken, Aufbauhöhen, abgehängte Decken usw. fehlen,
  der sich selbst abhakt. Die Checkliste steht im Grundriss, die Karte auf der Startseite zeigt den letzten Stand und öffnet sie. Kein Nachtrag in Supabase nötig.
- 31.12.2026: **1.0.58 – „Boden“ im Grundriss, Checkliste auf der Startseite (Grundrissplaner 1.2.53).** Der Nutzer wollte „Boden“ nicht unten in der Reiterleiste, sondern im Grundriss links in der Leiste, das
  Laden dauerte zu lange, und die Karte „Was fehlt noch im Grundriss?“ war leicht zu übersehen und führte nur zum Plan. Jetzt stehen die offenen Punkte direkt auf der Karte, Antippen springt zur Stelle.
  Fehler dahinter: Der Sprung ging verloren, wenn der Plan noch nicht geladen war. Kein Nachtrag in Supabase nötig.
- 31.12.2026: **1.0.59 – Checkliste nach unten, Erledigtes weg.** Wunsch: Es bleibt ein Bauablaufplan, deshalb steht „Was fehlt noch im Grundriss?“ jetzt ganz unten in der Übersicht. Eingetragene Punkte und
  fertige Stockwerke verschwinden von selbst, mit ✕ lässt sich Offenes von Hand ausblenden und wieder zurückholen (gilt auf allen Geräten). Kein Nachtrag in Supabase nötig.
- 31.12.2026: **1.0.60 – Außenmaße in „Haus nach Maß“ (Grundrissplaner 1.2.54).** Fehler: Die Vorlage legte die Außenmaße auf die Wandmitte, das Haus wurde um eine Wandstärke zu groß. Jetzt gehen die Wände
  nach innen. Am Bauablaufplan selbst ist nichts geändert.
- 31.12.2026: **1.0.61 – Maßzahlen nach DIN (Grundrissplaner 1.2.55).** Wunsch: Maßketten immer von einer Seite lesen. Zahlen stehen über der Maßlinie, waagerecht von unten, senkrecht immer von rechts
  lesbar (bis 15° neben der Senkrechten). Am Bauablaufplan selbst ist nichts geändert.
- 31.12.2026: **1.0.62 – Geschosshöhen und kürzere Leiste (Grundrissplaner 1.2.56).** Wunsch: Tür, Fenster, Durchgang als ein Knopf mit Abfrage; Geschosshöhen waren im Block „Höhen“ versteckt und nur je Stockwerk da.
  Jetzt Seite „Höhen“ links in der Leiste mit Schnitt durch das ganze Haus. Am Bauablaufplan selbst ist nichts geändert.

## Offen / Ideen

- Abhängigkeiten („erst Estrich, dann Parkett“)
- Nicht gewünscht (10.12.2026): Fotos zu Aufgaben, Kosten im Bauablaufplan (läuft im Haushaltsbuch)
