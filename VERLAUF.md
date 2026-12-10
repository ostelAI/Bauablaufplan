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

## Offen / Ideen

- Gewerke evtl. später mit den Kosten im Haushaltsbuch (`ausbau_gewerke`) verknüpfen
- Fotos zu Aufgaben (z. B. Leitungen vor dem Verputzen)
- Kosten / Budget je Aufgabe und Gewerk
- Reihenfolge und Abhängigkeiten („erst Estrich, dann Parkett“), Termine
