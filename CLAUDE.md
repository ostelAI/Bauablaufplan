# Bauablaufplan

Mobile Web-App (vor allem iPhone) als Aufgabenliste für den Ausbau eines Hauses.
Aufgaben werden nach **Gewerken** sortiert, abgehakt, und der Fortschritt wird angezeigt.

## Aufbau

- Alles steckt in **einer Datei**: `index.html` (HTML, CSS und JS inline, kein Build, keine Abhängigkeiten).
- Gehostet über **GitHub Pages** (Branch `main`, Ordner `/`).
- Daten liegen im `localStorage` des Geräts, unter dem Schlüssel `hausausbau-v1`.
  **Den Schlüssel nicht umbenennen**, sonst verschwinden die schon eingetragenen Daten.
  Wenn sich das Datenmodell ändert: `version` hochzählen und beim Laden migrieren.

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
    prio,       // 0 = normal, 1 = wichtig
    notes,      // freier Text
    done,       // bool
    createdAt,  // ms-Zeitstempel
    doneAt      // ms-Zeitstempel oder null
  } ]
}
```

Das Backup (JSON-Export/-Import) ist genau dieses Objekt. Ältere Backups müssen ladbar bleiben.

## Regeln

- Oberfläche komplett **auf Deutsch**. Fachbegriff „Gewerk“, nicht „Kategorie“.
- Mobile first: große Tippflächen, `env(safe-area-inset-*)` beachten, Hell- und Dunkelmodus.
- Kein `alert()`/`confirm()`: die eigene Funktion `ask()` verwenden.
- Benutzertext immer über `esc()` ins HTML.
- Single-File beibehalten, solange es irgend geht. Keine Frameworks, kein Build.
- Nach Änderungen in `VERLAUF.md` festhalten, was gemacht wurde und was offen ist.
