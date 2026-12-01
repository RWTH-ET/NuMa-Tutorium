# NuMa-Tutorium

Lösungen zum Tutorium Numerische Mathematik. Jede Aufgabe liegt in `Tutorial N/Task X/` als `main.py` plus `concept.md`.

Die Stilregeln stehen in `style.md` und gelten für jede neue oder geänderte Lösung:

@style.md

## Ablauf für eine neue Aufgabe

1. Aufgabenblatt und vorgegebene Daten im Task-Ordner lesen. Externe Dateien sofort in `Tutorial N/.gitignore` eintragen (Abschnitt „Externe Inhalte“).
2. `Tutorial N/graphguide.md` lesen. Fehlt sie, zuerst aus der Vorlage in `style.md` (Abschnitt 5) anlegen, bevor Plot-Code entsteht.
3. `main.py` schreiben: schlicht und lesbar, Farben aus der graphguide.
4. Ausführen (PowerShell, im Repo-Root). Die `.venv` enthält numpy und matplotlib.
   `.venv\Scripts\python.exe "Tutorial N\Task X\main.py"`
5. Die erzeugten Diagramme ansehen: Farben wie in der graphguide? Titel, Achsen und Legende vollständig?
6. `concept.md` schreiben (`style.md`, Abschnitt 6):
   - Sie erklärt die Wissenschaft hinter der Aufgabe, nicht den Code.
   - Sie ist sehr einfach formuliert.
   - Sie bettet Bilder ein, schreibt Formeln in LaTeX und enthält mindestens ein „Einfach erklärt“.
   - Sie nennt nur Werte aus genau diesem Lauf.
7. Neue Größen und Farben in die graphguide eintragen, „Verwendet in“ ergänzen.
8. Die Checkliste in `style.md` (Abschnitt 7) durchgehen.
9. Committen und pushen (Abschnitt „Git“).

## Harte Regeln

- Pro Task nur `main.py` als Code. Keine `requirements.txt`, Hilfsmodule oder Zweitskripte, außer die Aufgabe verlangt sie.
- Einfach vor clever: keine Klassen, keine Type Hints, eine Zeile macht einen Schritt.
- Farben, Marker und Linienstile nur aus `Tutorial N/graphguide.md`. Eine Farbe hat im ganzen Tutorial genau eine Bedeutung.
- Jeder Task hat eine `concept.md`, die das Thema für Einsteiger erklärt: einfache Sprache, Bilder, LaTeX-Formeln und mindestens ein Alltagsvergleich oder eine Mini-Rechnung.
- Code-Namen, Kommentare, Diagramme und `concept.md` auf Deutsch.
- Zahlen in `concept.md` nur aus dem echten Programmlauf.
- Externe Aufgabendaten (Excel-Tabellen, Statistiken, Datensätze) nie committen, sondern per `.gitignore` ausschließen.
- **Commits und Pushes nur unter dem Git-Konto des angemeldeten Nutzers, nie unter Claude.**
- Bestehende Lösungen nur ändern, wenn der Auftrag es verlangt. Bekannte Abweichungen stehen in `style.md` (Abschnitt 8).

## Externe Inhalte

Externe Inhalte zu einer Aufgabe kommen nicht ins Repo. Dazu gehören:
- Excel-Tabellen (`.xlsx`, `.xls`),
- Statistiken und Datensätze (`.csv`, `.txt`, `.json`),
- Aufgabenblätter (`.pdf`),
- alles andere, was heruntergeladen oder mitgeliefert wurde.

- Sobald so eine Datei in einem Task-Ordner liegt, kommt ihr Pfad in `Tutorial N/.gitignore`, relativ zum Tutorial-Ordner, z. B. `Task 1/pruefraster.csv`. Fehlt die Datei, wird sie auf Tutorial-Ebene angelegt, nie im Task-Ordner.
- Für mehrere Dateien eines Typs reicht ein Muster: `Task 2/*.xlsx`.
- Nicht ausgeschlossen wird, was wir selbst schreiben oder was `main.py` erzeugt: `main.py`, `concept.md`, `graphguide.md`, Diagramme, `ergebnisse_*.csv`.
- Danach prüfen: `git status` zeigt die externen Dateien nicht mehr als neu an.
- `.gitignore` wirkt nur auf Dateien, die noch nicht im Repo sind. Externe Dateien, die schon committet sind (z. B. die CSVs in Tutorial 1 und 2), bleiben, bis der Nutzer ihr Entfernen ausdrücklich verlangt.

## Git: automatisch committen und pushen

Ist ein Auftrag fertig, committet und pusht Claude ohne Rückfrage. Fertig heißt: eine Aufgabe ist gelöst, eine Regel ergänzt oder ein Fehler behoben. Nicht committet werden halbfertige Arbeit, Arbeit im Planmodus und Code, der nicht fehlerfrei läuft. Das steht dann im Bericht.

### Nur unter dem Konto des Nutzers

- Commits laufen ausschließlich unter der Git-Identität aus `git config user.name` und `git config user.email`.
- Gepusht wird nur mit `git push` über den Git Credential Manager, also mit dem dort angemeldeten GitHub-Konto des Nutzers. Nie über `gh` oder die GitHub-API committen oder pushen.
- Verboten: `--author`, `git -c user.*`, `GIT_AUTHOR_*` und `GIT_COMMITTER_*`, Änderungen an `user.name` und `user.email`.
- Keine Zeile `Co-Authored-By: Claude …`, kein „Generated with Claude Code“, kein `Claude-Session`-Trailer. Claude taucht in keinem Commit als Autor, Mitautor oder Committer auf.
- Hooks nie umgehen (`--no-verify`, `core.hooksPath` ändern). Blockiert ein Hook, wird die Ursache behoben.

**Abgesichert in drei Stufen:**
1. `.claude/settings.json` schaltet die Claude-Attribution ab und startet `.claude/hooks/git_schutz.py`. Der Hook blockiert fremde Identitäten, Claude-Trailer, Hook-Umgehung und Force-Push.
2. `.githooks/commit-msg` prüft Format und Trailer jeder Nachricht.
3. `.githooks/pre-push` lässt nur Commits durch, deren Autor und Committer `user.email` sind.

Die Git-Hooks greifen nur, wenn `git config core.hooksPath` den Wert `.githooks` hat. In einem neuen Klon einmal ausführen:
`git config core.hooksPath .githooks`

### Ablauf

1. `git status` lesen. Nur die eigenen Änderungen dieses Auftrags stagen, einzeln mit Pfad: `git add -- "Tutorial 2/Task 1/main.py" …`. Nie `git add -A` oder `git add .`. Fremde oder unfertige Änderungen des Nutzers bleiben liegen.
2. Nie stagen:
   - externe Aufgabendaten (siehe oben),
   - `.venv/` und `__pycache__/`,
   - Schlüssel und Zugangsdaten,
   - `.claude/settings.local.json`.
3. Ein Commit pro abgeschlossener Einheit, also eine Aufgabe oder eine Regeländerung. Tutorials nicht mischen.
4. Commit mit einer Nachricht nach dem Format unten, per Heredoc: `git commit -F - <<'EOF' … EOF`.
5. `git push`. Wird er abgelehnt, weil der Server neuere Commits hat: `git pull --rebase --autostash`, dann erneut `git push`.
   - Bei einem Konflikt `git rebase --abort` ausführen, nicht pushen und im Bericht melden.
6. Nie Force-Push und keine neuen Branches, außer der Nutzer verlangt es.
7. Im Bericht Commit-Hash und Kopfzeile nennen.

### Commit-Nachrichten

```text
<typ>(<bereich>): <Zusammenfassung>

Was:
- <konkrete Änderung>
- <konkrete Änderung>

Warum:
- <Anlass oder Ziel>

Ergebnis:
- <Messwert oder Wirkung aus dem echten Lauf>
```

| Typ | Wann |
|---|---|
| `feat` | neue Lösung oder neue Teilaufgabe |
| `fix` | falsches Ergebnis, Absturz, falsche Formel |
| `docs` | `concept.md`, `graphguide.md`, `style.md`, `CLAUDE.md` |
| `refactor` | Code umbauen, ohne dass sich Ergebnisse ändern, z. B. an `style.md` angleichen |
| `plot` | nur Diagramme, Farben, Beschriftungen |
| `data` | Datensätze hinzufügen oder ersetzen, die ins Repo gehören |
| `chore` | Repo-Struktur, `.gitignore`, Hooks, Einstellungen |

- **Bereich:** `T2/3b` für einen Task, `T2` für mehrere Tasks eines Tutorials, `repo` für alles außerhalb der Tutorials oder über mehrere Tutorials.
- **Kopfzeile:** höchstens 72 Zeichen und auf Deutsch. Sie beschreibt das Ergebnis im Infinitiv („Tschebyscheff-Vergleich ergänzen“) und hat keinen Punkt am Ende.
- **Text:** steht nach einer Leerzeile.
  - `Was:` ist bei `feat`, `fix` und `refactor` Pflicht, sonst empfohlen.
  - `Warum:` steht, wenn der Anlass nicht offensichtlich ist.
  - `Ergebnis:` nennt bei Lösungen und Korrekturen die wichtigsten Zahlen aus dem echten Lauf.
- **Stichpunkte konkret:** Datei oder Größe nennen, nicht „Code verbessert“.
- **Git-eigene Nachrichten** (`Merge …`, `Revert "…"`) bleiben, wie Git sie erzeugt.

Beispiel:

```text
feat(T2/3b): Einfluss der Kalibratorrundung untersuchen

Was:
- main.py berechnet Interpolations- und Datenfehler für n = 2 bis 40
- Lebesgue-Konstante auf dem Prüfraster als Schranke für den Datenfehler
- concept.md mit „Einfach erklärt“ zur Fehlerverstärkung

Warum:
- Aufgabe 3b vergleicht äquidistante und Tschebyscheff-Stützstellen

Ergebnis:
- n = 20: Datenfehler rund 11,1 °C (äquidistant) gegenüber 0,006 °C
```
