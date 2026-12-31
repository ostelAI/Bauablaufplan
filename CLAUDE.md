# Bauablaufplan

Mobile Web-App (vor allem iPhone) als Aufgabenliste für den Ausbau eines Hauses.
Aufgaben werden nach **Gewerken** sortiert, abgehakt, und der Fortschritt wird angezeigt.

## Aufbau

- Alles steckt in **einer Datei**: `index.html` (HTML, CSS und JS inline, kein Build). Einzige externe
  Abhängigkeit: `supabase-js` vom CDN. Dazu kommen `manifest.json` und `icons/` (App-Icon).
- Gehostet über **GitHub Pages** (Branch `main`, Ordner `/`).
- Daten liegen im `localStorage` des Geräts, unter dem Schlüssel `hausausbau-v1`.
  **Den Schlüssel nicht umbenennen**, sonst verschwinden die schon eingetragenen Daten.
  Wenn sich das Datenmodell ändert: `version` hochzählen und beim Laden migrieren.

## Abgleich (Supabase)

- **Dasselbe Supabase-Projekt wie Haushaltsbuch und Familienplaner** (gleicher Login, gleicher
  Haushalt über `household_members` / `is_member`). Kein Firebase.
- Eigene Tabellen `bau_gewerke`, `bau_aufgaben` und `bau_notizen` (siehe `schema.sql`), bewusst getrennt von
  `ausbau_gewerke` im Haushaltsbuch.
- Datenbankänderungen als Nachtrag ans Ende von `schema.sql` (idempotent) und Christian sagen,
  dass er sie im SQL Editor von Supabase ausführen muss.
- Gleiche Domain wie das Haushaltsbuch (`ostelai.github.io`): Die Supabase-Sitzung und
  `haushaltsbuch.household` werden geteilt. Wer dort angemeldet ist, ist es hier auch, und Abmelden
  wirkt in beiden Apps.
- Ablauf: Lokal liegt immer eine vollständige Kopie. Jede Änderung ruft `touchTask/dropTask/touchCat/dropCat/touchNote/dropNote`
  auf. Das legt einen Eintrag in `pending` an (`bauablaufplan.pending`), und `flush()` lädt ihn hoch.
  `pull()` holt den Cloud-Stand erst, wenn `pending` leer ist. Live-Updates kommen per Realtime,
  dazu wird beim Zurückkehren zur App und jede Minute nachgeladen.
- Erster Abgleich eines Geräts (`firstSync`): Ist die Cloud leer, werden die lokalen Daten
  hochgeladen. Hat nur die Cloud Daten (oder ist der lokale Stand unverändert), gilt die Cloud.
  Haben beide eigene Daten, wird gefragt. Der ersetzte lokale Stand bleibt unter `bauablaufplan.vor-sync`.
- Fehlt `bau_notizen` in Supabase noch, laufen Aufgaben normal weiter; Notizen bleiben dann lokal
  (`notesMissing`) und werden hochgeladen, sobald die Tabelle da ist. Notizen haben einen eigenen
  Realtime-Kanal, damit eine fehlende Tabelle den Aufgaben-Kanal nicht stört.
- IDs sind UUIDs (`uid()`); alte Kurz-IDs wandelt `fixIds()` beim Laden um.
- **Bei jeder neuen Änderung an Daten den passenden `touch…/drop…`-Aufruf nicht vergessen**, sonst
  bleibt sie nur lokal.

## Grundriss (Reiter 📐)

- Der Grundriss ist **keine eigene Funktion dieser App**, sondern der Grundrissplaner (Repo `ostelAI/Grundrissapp`,
  live unter `ostelai.github.io/Grundrissapp/`), eingebettet als iframe mit `?embed=bau`. Lokal testen: beide
  Preview-Server starten (`grundriss` Port 8765, `bauablaufplan` Port 8766); auf localhost zeigt `PLAN_URL` auf 8765.
- Verbindung nur per `postMessage` (Abschnitt „Grundriss“ im Skript, Gegenstück in der Grundrissapp
  „Einbettung im Bauablaufplan“): `bau-progress` (Aufgaben je Raum) hin, `grundriss-hello`, `grundriss-rooms`
  (Raumnamen, gemerkt unter `bauablaufplan.grundriss-raeume`) und `grundriss-room` (Raum angetippt) zurück.
  Änderungen am Nachrichtenformat immer in **beiden** Repos machen.
- Einkauf (seit 1.0.49): Ist der Reiter offen, geht `bau-material { on: true }` an den Plan (iframe wird dafür im Hintergrund geladen), zurück kommt
  `grundriss-material` mit dem Material fürs ganze Haus nach Reitern, nach jeder Planänderung neu. Letzter Stand: `bauablaufplan.material`.
  Gekauftes ist ein Eintrag in `state.notes` (`liste: 'einkauf'`, `done`) mit der letzten Zeile `#mat|Projekt|Schlüssel|Menge|Reiter` und fester ID
  aus Projekt + Schlüssel (`matId`). `matRec(n)` erkennt diese Einträge, sie dürfen nicht als eigene Einträge erscheinen oder gelöscht werden.
- Preisvergleich (seit 1.0.50): je Händler ein Eintrag in `state.notes` (`liste: 'einkauf'`, nie `done`) mit der letzten Zeile `#hdl|{json}`, Aufbau im Skript unter
  „Einkauf: Preisvergleich“. `auxRec(n)` = Material- oder Händler-Eintrag, beide nie als eigene Einträge zeigen, zählen oder löschen. `hCost` = Kosten einer Position,
  `hTotal` = Ware + Lieferung, `pvPlan` = günstigste Aufteilung. Wohnort und Postleitzahl nicht in den Code schreiben, das Repo ist öffentlich (`bauablaufplan.lieferort` nur im Gerät).
- Marktpreise (seit 1.0.51): `MARKT` = `[Muster auf Schlüssel|Name, [Shop, Hornbach-Nummer oder Link, Name, Inhalt, Preis, [[ab, Preis]], Merker], …]`, Shops und Versand in `MSHOP`, Stand in `MSTAND`.
  Merker `'u'` = nur aus einer Suchübersicht, nicht auf der Artikelseite geprüft, zählt nicht als bester Preis. „Guter Preis“ = `GOOD` × günstigster Weg inklusive Versandanteil, ab `HIGH` teuer.
  Auffrischen (seit 1.0.52): `.github/workflows/preise.yml` startet Mo und Do `preise/aktualisieren.py`. Das Skript liest die Angebote aus `MARKT` und `FBH_SET`, ruft die Seiten ab und schreibt
  `preise.json` = `{ stand, p: { "<shop>|<Name>": { v, t, d, w? } }, lauf }`, in `lauf` steht je Shop, wie viele Preise der letzte Lauf gelesen hat; die App lädt sie über raw.githubusercontent.com, sonst neben sich (`preiseHolen`), und überschreibt damit `MARKT` (`preiseSetzen`).
  Deshalb: Angebote in `MARKT` als gültiges JSON schreiben, Namen je Shop eindeutig halten, neuer Shop = neuer Leser in `LESER`. Vor dem Pushen `git pull --rebase`, weil der Zeitplan selbst committet.
  Test ohne Netzlast: `python preise/aktualisieren.py --ordner <Zwischenspeicher>`. Hornbach und daemmung.shop (`fix`) nur von Hand: `MARKT` und `MSTAND` ändern, neue Version. Nie Preise schätzen.
  Shops, die automatische Abrufe ablehnen (Blitz, OBI, daemmung.shop, baustoffshop.de, Hornbach bei vielen Aufrufen), nicht umgehen.
  Der Vergleich zeigt nur Trockenbau, Fußboden und Fußbodenheizung (`pvIn`), der Rest kommt über den Knopf unten (`LS_PVALL`).
- Zuordnung Aufgabe ↔ Raum über den Namen (`room` der Aufgabe = Raumname im Plan, trim + klein).
- Checkliste „Was fehlt noch?“ gehört dem Grundriss (dort `chkItems`). Er meldet `grundriss-check { done, all, floors: [{ id, name, items: [{ k, t, ok, sub }] }] }` oder `{ none }`, die Karte `#planCheck` zeigt die offenen Punkte je Stockwerk (`pcRender`, letzter Stand `bauablaufplan.grundriss-check`). Antippen öffnet sie mit `bau-check { fid, k }` genau dort. Texte aus dem Plan immer durch `esc`.
  Die Karte steht seit 1.0.59 **ganz unten** in der Übersicht (Christians Wunsch: oben gehören die Aufgaben hin). Erledigtes erscheint nicht, ist alles eingetragen, verschwindet sie.
  Von Hand Ausgeblendetes (`pcHide`): eigener Eintrag in `state.notes` mit `#lvl|{ rooms: [], hide: ['*' | 'Stockwerk|*' | 'Stockwerk|Punkt'] }`, wird abgeglichen, `lvGet` überspringt ihn.
- Der Plan lädt 1,2 s nach dem Start im Hintergrund (`planLoad`), immer mit derselben Adresse, sonst legt der Service Worker jedes Mal eine neue Kopie ab.
- Die Zeichnung speichert der Grundrissplaner selbst (IndexedDB) und gleicht sie seit 1.0.9 / Grundrissplaner 1.2.4
  selbst über Supabase ab: Tabellen `bau_grundriss` (eine Zeile je Projekt, JSON) und `bau_grundriss_bilder`
  (Planvorlagen/Fotos als data:-URL), Nachtrag 1.0.9 in `schema.sql`. Gleiche Sitzung und gleicher Haushalt wie hier.
  Code dort im Abschnitt „Abgleich über Supabase“ (`Sync`).

## Boden (seit 1.0.58 im Grundriss)

- Den Reiter „Boden“ gibt es hier nicht mehr, er ist die Seite „Boden“ im Grundriss (dort `renderLevel`). Christian will ihn nicht unten in der Reiterleiste.
- Der alte eigene Eintrag in `state.notes` (`liste: 'einkauf'`, nie `done`, letzte Zeile `#lvl|{json}`) bleibt: `lvRec(n)` erkennt ihn, `auxRec` schließt ihn überall aus, ohne Eintrag gilt `LV0`.
  `lvSend` schickt die Werte als `bau-altwerte`, der Grundriss bietet sie an und meldet `grundriss-altwerte { map }`, `lvTaken` merkt es in `rooms[].plan` (Raum im Plan oder `'weg'`).

## Datenmodell

```js
{
  version: 1,
  cats:  [ { id, name } ],                 // Gewerke, Reihenfolge = Anzeige
  tasks: [ {
    id, title,
    cat,        // id eines Gewerks
    room,       // freier Text, optional ("" = kein Raum)
    who,        // 'selbst' | 'firma' (Handwerker)
    prio,       // 0 = Normal, 1 = Wichtig, 2 = Als Nächstes (Karte oben); im Gewerk zählt pos
    pos,        // Reihenfolge im Gewerk (Sortiermodus ▲▼), DB-Spalte position
    npos,       // Reihenfolge in „Als Nächstes“ (prio 2, alle Gewerke), DB next_pos
    due,        // Frist 'YYYY-MM-DD' oder '' (DB date/null)
    waiting,    // „Wartet auf …“, freier Text oder ''
    notes,      // freier Text
    done,       // bool
    createdAt,  // ms-Zeitstempel
    doneAt      // ms-Zeitstempel oder null
  } ],
  notes: [ { id, text, liste, done, createdAt, doneAt } ]  // Reiter „Notizen“ (seit 1.0.5) und „Einkauf“ (seit 1.0.6),
                                                          // liste = 'notiz' | 'einkauf', DB bau_notizen
}
```

Das Backup (JSON-Export/-Import) ist genau dieses Objekt. Ältere Backups müssen ladbar bleiben
(Backups ohne `notes` laden mit leerer Notizliste).

## Regeln

- **Bei jeder Änderung die Version hochzählen**: `APP_VERSION` in `index.html` **und** `version.json`
  auf denselben Wert. **Christians Vorgabe: immer nur die letzte Zahl hochzählen** (1.0.2 → 1.0.3 →
  1.0.4 …), auch bei neuen Funktionen. Die App holt
  `version.json` frisch und lädt sich neu, wenn sie veraltet ist. Ohne das Hochzählen bleibt das
  Handy auf dem alten Stand. Die Version steht oben unter dem Titel.

- Oberfläche komplett **auf Deutsch**. Fachbegriff „Gewerk“, nicht „Kategorie“.
- Mobile first: große Tippflächen, `env(safe-area-inset-*)` beachten, Hell- und Dunkelmodus.
- Kein `alert()`/`confirm()`: die eigene Funktion `ask()` verwenden.
- Benutzertext immer über `esc()` ins HTML.
- Single-File beibehalten, solange es irgend geht. Keine Frameworks, kein Build.
- **„Was ist neu“**: Bei jeder Version oben in `NEWS` (index.html) einen kurzen Eintrag in Alltagssprache
  ergänzen. Das Fenster erscheint nach dem Update beim Öffnen von selbst und muss mit „Gelesen“ bestätigt werden.
- Nach Änderungen in `VERLAUF.md` festhalten, was gemacht wurde und was offen ist.
- Nachricht `grundriss-fullscreen {on}` (Grundriss → Bauablaufplan): Rahmen bildschirmfüllend (`body.planfull`).
