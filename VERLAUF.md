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

## Offen / Ideen

- Gewerke evtl. später mit den Kosten im Haushaltsbuch (`ausbau_gewerke`) verknüpfen
- Fotos zu Aufgaben (z. B. Leitungen vor dem Verputzen)
- Kosten / Budget je Aufgabe und Gewerk
- Reihenfolge und Abhängigkeiten („erst Estrich, dann Parkett“), Termine
- App-Icon und Manifest für „Zum Home-Bildschirm“
