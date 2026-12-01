# Stilregeln für das NuMa-Tutorium

Diese Regeln gelten für alle Lösungen in `Tutorial N/Task X/`. Sie sind aus Tutorial 1 und 2 abgeleitet. Wenn eine ältere Lösung etwas anders macht, gilt dieses Dokument (siehe Abschnitt 8).

## 1. Grundsatz: so schlicht wie möglich

- Pro Task gibt es genau eine Code-Datei: `main.py`. Daneben liegen nur `concept.md` (Pflicht, siehe Abschnitt 6), die vorgegebenen Daten und die Dateien, die `main.py` erzeugt.
- Im Task-Ordner gibt es keine `requirements.txt`, `.gitignore`, Hilfsmodule, README, Notebooks oder Zweitskripte. Ausnahme: Die Aufgabe verlangt so eine Datei ausdrücklich. Externe Daten schließt die `.gitignore` auf Tutorial-Ebene aus.
- Erlaubte Pakete sind die Standardbibliothek, `numpy` und `matplotlib`. Alles andere (pandas, scipy, …) nur, wenn die Aufgabe es fordert.
- Keine Klassen, Type Hints, `argparse`, `logging` und Dekoratoren.
- Eine Zeile macht einen Schritt. Lieber eine einfache Schleife mit sprechenden Namen als verschachtelte Comprehensions oder Broadcasting-Tricks.
- Ist ein Verfahren der Lernstoff (DFT, Horner, baryzentrische Interpolation, Quadratur, …), wird es selbst geschrieben. Fertige NumPy-Funktionen nur für Nebenrechnungen (`np.linalg.solve`, `np.max`, `np.loadtxt`).
- Für sehr kleine Aufgaben reicht die Standardbibliothek (`cmath`, `math`), dann ganz ohne NumPy.

Faustregel: Wer die Vorlesung kennt, soll `main.py` von oben nach unten lesen und jede Zeile verstehen können.

## 2. Ordner und Dateinamen

```text
Tutorial N/
├── .gitignore               schließt externe Daten aus (siehe CLAUDE.md)
├── graphguide.md            Farben und Diagrammstil für alle Tasks dieses Tutorials
├── Task 1/
│   ├── main.py
│   ├── concept.md
│   ├── pruefraster.csv      vorgegebene Daten, steht in .gitignore
│   └── 1a_kondition.png     von main.py erzeugt
└── Task 2/
    └── …
```

- Ordnernamen wie im Aufgabenblatt: `Task 1`, `Task 3b`.
- Erzeugte Dateien heißen klein, in ASCII (ä → ae, ö → oe, ü → ue, ß → ss) und mit `_` zwischen den Wörtern.
- Diagramme: `<Teilaufgabe>_<inhalt>.png`, z. B. `1a_kondition.png` oder `3b_aequidistant.png`. Ohne Teilbuchstaben: `aufgabe2_<inhalt>.png`.
- Ergebnistabellen nur, wenn die Aufgabe sie verlangt: `ergebnisse_<inhalt>.csv`.
- Alles Erzeugte landet im eigenen Task-Ordner (`ORDNER / dateiname`), nie im aktuellen Arbeitsverzeichnis.

## 3. Aufbau einer `main.py`

```python
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ORDNER = Path(__file__).resolve().parent
ZIEL = 0.1  # Maximaler Temperaturfehler in °C.

# Farben aus Tutorial 2/graphguide.md.
FARBE_VANDERMONDE = "tab:blue"
FARBE_ZIEL = "black"


def horner(a, E):
    """Werte das Polynom mit den Koeffizienten a an der Stelle E aus."""
    p = 0.0
    # Aus a_0 + a_1*E + a_2*E^2 wird a_0 + E*(a_1 + E*a_2).
    for a_j in reversed(a):
        p = p * E + a_j
    return p


def plotte_fehler(n_werte, e_max):
    """Zeichne den maximalen Fehler über dem Polynomgrad."""
    plt.figure(figsize=(9, 5))
    plt.semilogy(n_werte, e_max, "o-", color=FARBE_VANDERMONDE,
                 label="Vandermonde + Horner")
    plt.axhline(ZIEL, color=FARBE_ZIEL, linestyle="--", label="Ziel: 0,1 °C")
    plt.xlabel("Polynomgrad n")
    plt.ylabel("Maximaler absoluter Fehler [°C]")
    plt.title("Aufgabe 1a: Fehler von Vandermonde + Horner")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ORDNER / "1a_fehler.png", dpi=160)


def main():
    # Die CSV-Dateien haben Leerzeichen als Trenner und eine #-Kopfzeile.
    E_raster, T_exakt = np.loadtxt(ORDNER / "pruefraster.csv").T

    # a) Fehler für jeden Polynomgrad bestimmen.
    n_werte = range(2, 41)
    e_max = []
    ...

    plotte_fehler(n_werte, e_max)
    print(f"Diagramme gespeichert in: {ORDNER}")
    plt.show()


if __name__ == "__main__":
    main()
```

### Reihenfolge in der Datei

Imports → Konstanten → Farbkonstanten → Rechenfunktionen → Ausgabe- und Plotfunktionen → `main()` → `if __name__ == "__main__":`.

### Imports und Konstanten

- Zuerst die Standardbibliothek, dann eine Leerzeile, dann numpy und matplotlib (alphabetisch). Danach zwei Leerzeilen.
- `ORDNER = Path(__file__).resolve().parent` steht in jeder Datei, die Dateien liest oder schreibt.
- Feste Werte als Konstanten in GROSSBUCHSTABEN mit Kommentar zu Bedeutung und Einheit: `RUNDUNGSFEHLER = 0.005  # Halbe Anzeigestelle des Kalibrators in °C.`
- Farben als `FARBE_<BEDEUTUNG>`, direkt aus der graphguide übernommen (Abschnitt 5).

### Namen

- Funktionen: deutsches Verb plus Objekt, klein mit `_`, z. B. `lese_werte`, `berechne_fehler`, `plotte_ergebnisse`, `speichere_diagramm`, `zeige_auswertung`. Verfahren dürfen ihren Fachnamen tragen: `dft`, `horner`, `vandermonde`, `baryzentrisch`.
- Gehört eine Funktion zu genau einer Teilaufgabe, darf sie deren Buchstaben als Präfix tragen: `b_schaetze_h`, `c_plotte_symbole`.
- Mathematische Größen heißen wie in der Formel oder im Aufgabenblatt: `E_j`, `T`, `w_j`, `H_k`, `kappa`, `X`, `Y`. Großbuchstaben sind dafür erlaubt.
- Alles andere bekommt sprechende deutsche Namen wie `stuetzwerte`, `n_werte`, `e_max_v` oder `passende_grade`. Keine englischen Mischnamen wie `times_dft` oder `E_nodes`.
- Bezeichner nur in ASCII (`stuetz`, `aequidistant`). In Kommentaren, Docstrings und Strings echte Umlaute und `°C`.

### Kommentare und Docstrings

- Docstrings bestehen aus einer Zeile: ein deutscher Satz mit Punkt. Nur dort, wo der Name nicht schon alles sagt.
- Kommentare sind ganze deutsche Sätze mit Punkt und einem Leerzeichen nach `#`.
- Ein Kommentar erklärt das Warum oder die Formel dahinter (`# An den Piloten gilt Y[k] = H[k] * X[k].`), nicht das, was offensichtlich dasteht.
- In `main()` beginnt jede Teilaufgabe mit `# a) …`, `# b) …`.
- Keine Nummern-Banner (`# 1. Algorithmen definieren`) und keine Trennlinien aus `#----`.

### Programmrahmen

- Auf Modulebene stehen nur Imports, Konstanten und gegebenenfalls der Import aus einem anderen Task. Alles andere steht in Funktionen.
- Jede Datei hat `def main():` und am Ende `if __name__ == "__main__": main()`. So kann ein anderer Task sie importieren, ohne dass sie losläuft.
- Strings in doppelten Anführungszeichen, Ausgaben mit f-Strings.
- Zeilen höchstens etwa 90 Zeichen. Lange Aufrufe innerhalb der Klammern umbrechen.

### Daten laden

- Die vorgegebenen CSVs haben Leerzeichen als Trenner und eine `#`-Kopfzeile. `np.loadtxt(ORDNER / "datei.csv")` liest sie direkt.
- Spalten per Index auswählen und dazuschreiben, was drinsteht: `x = daten[:, 2]  # Spannungen der Stützstellen.`
- Ohne NumPy: `read_text().splitlines()` und die Kopfzeile überspringen (siehe `Tutorial 1/Task 1/main.py`).

### Fehlerfälle

- Kann ein Gleichungssystem singulär werden, `np.linalg.LinAlgError` abfangen, eine deutsche Meldung ausgeben und mit `np.nan` bzw. `np.inf` weiterrechnen. Das Programm bricht nicht ab.
- Ungültige Eingaben (zum Beispiel zu wenige Stützstellen) als `ValueError` mit deutscher Meldung.
- Darüber hinaus keine defensiven Prüfungen.

### Code aus einem anderen Task wiederverwenden

Nicht kopieren, sondern importieren. Wegen der Leerzeichen im Ordnernamen geht das nur über den Dateipfad. `import importlib.util` steht oben bei den anderen Imports.

```python
# Die Interpolationsverfahren direkt aus Task 1 wiederverwenden.
# Der Dateipfad umgeht die Leerzeichen im Ordnernamen; main() wird nicht gestartet.
spec = importlib.util.spec_from_file_location(
    "task1_interpolation", ORDNER.parent / "Task 1" / "main.py")
task1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task1)
```

Danach `task1.horner(...)` oder `task1.ZIEL`. Diese Abhängigkeit ist erlaubt und zählt nicht als Zusatzdatei.

### Konsolenausgabe

- Kurz halten und als Tabelle mit ausgerichteten f-Strings ausgeben:

  ```python
  print(f"{'n':>3} {'Fehler [°C]':>14} {'Kondition':>12}")
  print(f"{n:3d} {e_max_n:14.6e} {kappa:12.6g}")
  ```

- Formate: `.6e` für Fehler, `.6g` für Konditionszahlen, `.3f` für einfache Werte.
- Speichert das Programm Dateien, endet es mit `print(f"Diagramme gespeichert in: {ORDNER}")`.
- Eine Ergebnis-CSV nur, wenn die Aufgabe eine Tabelle verlangt: `np.savetxt(ORDNER / "ergebnisse_x.csv", werte, delimiter=",", header="n,e_max_C", comments="")`.

## 4. Diagramme

- Jede Abbildung beginnt mit `plt.figure(figsize=(9, 5))`. Teilbilder nebeneinander nur, wenn der direkte Vergleich es braucht (`plt.subplots(1, 2, figsize=(12, 5))`).
- Fehler und Konditionszahlen kommen auf `plt.semilogy`, Laufzeiten über N auf `plt.loglog`. Für Abweichungen mit Vorzeichen um null: `plt.yscale("symlog", linthresh=...)`.
- **Farbe, Marker und Linienstil werden immer explizit gesetzt und kommen immer aus der graphguide des Tutorials** (Abschnitt 5). Nie auf die matplotlib-Standardfarben verlassen.
- Zielwerte und Toleranzen als `plt.axhline(...)`, beschriftet mit Wert und Einheit: `"Ziel: 0,1 °C"`.
- Titel: `Aufgabe 1a: <Inhalt>`.
- Achsen auf Deutsch, Einheit in eckigen Klammern: `Maximaler absoluter Fehler [°C]`, `Thermospannung E [mV]`. In allen Beschriftungen Dezimalkomma. Formeln als Raw-String: `r"Konditionszahl $\kappa_\infty(V)$"`.
- Jede Abbildung endet mit `grid(True, which="both", alpha=0.3)`, `legend()`, `tight_layout()` und `savefig(ORDNER / name, dpi=160)`.
- Wiederholen sich diese Abschlusszeilen, kommen sie in eine kleine Funktion `speichere_diagramm(...)` in derselben `main.py` (siehe `Tutorial 2/Task 1/main.py`).
- Genau ein `plt.show()` am Ende von `main()`, nachdem alles gespeichert ist.

## 5. graphguide.md: Farben pro Tutorial

Ein Verfahren oder eine Größe hat im ganzen Tutorial dieselbe Farbe, denselben Marker und denselben Linienstil. Wer Diagramme aus Task 1 und Task 3 nebeneinanderlegt, erkennt sofort, was zusammengehört.

1. **Ort:** `Tutorial N/graphguide.md`, außerhalb der Task-Ordner. Eine Datei pro Tutorial.
2. **Anlegen:** Wer in einem Tutorial als Erstes Code mit Diagrammen schreibt, legt die graphguide aus der Vorlage unten an, bevor der Plot-Code entsteht. Hat ein Tutorial schon Diagramme, aber keine graphguide, wird sie beim nächsten Eingriff aus den vorhandenen Diagrammen aufgebaut.
3. **Wiederverwenden:** Vor jedem neuen Diagramm die graphguide lesen. Kommt eine Größe dort schon vor, werden Farbe, Marker und Linienstil übernommen.
4. **Ergänzen:** Eine neue Größe bekommt die nächste freie Farbe und den nächsten freien Marker und eine neue Zeile in der Tabelle. In „Verwendet in“ wird jeder Task nachgetragen, der den Eintrag nutzt.
5. **Nicht umfärben:** Bestehende Zuordnungen bleiben. Muss doch eine geändert werden, werden alle betroffenen Diagramme neu erzeugt und die Tabelle angepasst.
6. **Eindeutig:** Eine Farbe hat im ganzen Tutorial genau eine Bedeutung. `black` ist für Ziel- und Toleranzlinien reserviert, `gray` für Schranken und Referenzkurven.
7. **Nicht nur Farbe:** Zwei Kurven im selben Diagramm unterscheiden sich immer auch im Marker oder Linienstil. So bleiben sie in Graustufen und für farbschwache Leser unterscheidbar.
8. **Im Code:** Die benötigten Einträge als `FARBE_<BEDEUTUNG>`-Konstanten oben in `main.py` übernehmen, mit dem Kommentar `# Farben aus Tutorial N/graphguide.md.`

**Palette in Vergabereihenfolge** (matplotlib-tab10, gut unterscheidbar, im Code lesbar):
`tab:blue`, `tab:orange`, `tab:green`, `tab:red`, `tab:purple`, `tab:brown`, `tab:pink`, `tab:olive`, `tab:cyan`. `tab:gray` wird nicht vergeben, weil `gray` reserviert ist.

**Marker in Vergabereihenfolge:** `o-`, `s-`, `^-`, `D-`, `v-`. Kurven ohne Messpunkte: `-`.

### Vorlage

```markdown
# Graphguide – Tutorial N

Gilt für alle Diagramme dieses Tutorials. Vorhandene Zeilen wiederverwenden,
neue unten anhängen, bestehende nicht umfärben.

## Grundeinstellungen

- `plt.figure(figsize=(9, 5))`, speichern mit `dpi=160`
- `plt.grid(True, which="both", alpha=0.3)`
- Fehler und Konditionszahlen auf `semilogy`

## Zuordnung

| Bedeutung | Farbe | Marker/Linie | Konstante im Code | Verwendet in |
|---|---|---|---|---|
| Ziel / Toleranz | `black` | `--` | `FARBE_ZIEL` | |
| Schranke / Referenz | `gray` | `--` | `FARBE_SCHRANKE` | |
| <Verfahren oder Größe> | `tab:blue` | `o-` | `FARBE_<NAME>` | Task 1 |

## Noch frei

Farben: `tab:orange`, `tab:green`, `tab:red`, `tab:purple`, `tab:brown`, `tab:pink`, `tab:olive`, `tab:cyan`
Marker: `s-`, `^-`, `D-`, `v-`
```

## 6. `concept.md`: die Wissenschaft hinter der Aufgabe

Jeder Task hat eine `concept.md`. Sie erklärt das **Thema** der Aufgabe, nicht den Code. Wer sie gelesen hat, versteht, welches Problem gelöst wird, warum das Verfahren funktioniert (oder scheitert) und was die Ergebnisse bedeuten. Geschrieben wird sie für jemanden, der das Thema noch nicht kennt.

### Aufbau

````markdown
# Aufgabe 2 – Tschebyscheff-Stützstellen

Worum geht es, und wo kommt das in der Technik vor? Zwei bis vier Sätze.

## Die Idee

Erst das Problem in Worten, dann die Lösungsidee.

> **Einfach erklärt:** Ein Alltagsvergleich oder eine Mini-Rechnung
> mit kleinen Zahlen, drei bis sechs Sätze.

## 2a – <Thema>

Erst die Idee in Worten, dann die Formel, dann jedes Symbol.

$$
E_j=\frac{a+b}{2}+\frac{b-a}{2}\,t_j,\qquad j=0,\ldots,n.
$$

Dabei ist $[a,b]$ der Spannungsbereich und $t_j$ ein Punkt auf $[-1,1]$.

## Diagramme lesen

![Maximaler Fehler über dem Polynomgrad](aufgabe2_tschebyscheff.png)

Was ist aufgetragen, und was sieht man? Konkrete Werte aus dem eigenen Lauf,
dann ein Satz Fazit.

## Kurz gesagt

- Zwei bis drei Sätze, die man behalten soll.
````

- **Pflicht für jeden Task**, auch wenn die Aufgabe nur rechnet und nichts zeichnet. Dann entfällt „Diagramme lesen“.
- **Überschrift:** `# Aufgabe <Nr> – <Titel>` mit Halbgeviertstrich `–`. Bei mehreren Aufgaben `# Aufgaben 1–3 – …`. Der Titel darf eine Frage sein (`Wie stark wirkt sich die Rundung aus?`).
- **Reihenfolge:**
  1. Einleitung ohne Überschrift
  2. `## Die Idee` mit mindestens einem „Einfach erklärt“
  3. pro Teilaufgabe `## 1a – <Thema>` oder eine Frage (`## Wo liegen die Punkte?`)
  4. `## Diagramme lesen`
  5. `## Kurz gesagt`
- **Querverweise** relativ, Leerzeichen als `%20`: `[Aufgabe 1](../Task%201/concept.md)`.

### Wissenschaft statt Code

- Im Mittelpunkt stehen das Problem, das Verfahren und der Grund, warum es funktioniert oder scheitert.
- Der Code kommt höchstens in einem Satz vor, etwa „Das Programm rechnet das für alle Grade von 2 bis 40 durch.“ Keine Funktionsnamen erklären, keine Codeblöcke. Skriptnamen in Backticks (`main.py`).
- Zahlen nur aus dem tatsächlichen Programmlauf, gerundet mit „rund“ oder „ungefähr“. Nichts schätzen oder erfinden.

### Sehr einfache Sprache

- Kurze Sätze, ein Gedanke pro Satz, möglichst nicht mehr als etwa 15 Wörter.
- Alltagswörter statt Fachjargon. Jeder Fachbegriff wird beim ersten Auftreten **fett** gesetzt und im selben Satz erklärt, z. B. „Die **Kondition** sagt, wie stark sich kleine Fehler in den Daten auf das Ergebnis auswirken.“
- Reihenfolge: erst die Idee in Worten, dann die Formel, dann was sie bedeutet.
- Keine Wörter wie „offensichtlich“, „trivial“ oder „bekanntlich“.
- „wir“, Präsens, echte Umlaute.
- Länge: etwa 40–80 Zeilen. Lieber ein Bild mehr als ein Absatz mehr.

### Einfach erklärt

Mindestens ein Teil der Aufgabe wird so erklärt, dass ihn auch jemand versteht, der das Thema gar nicht kennt. Am besten der Teil, an dem man am leichtesten hängen bleibt.

- Form: Zitatblock, der mit `> **Einfach erklärt:**` beginnt, drei bis sechs Sätze.
- Inhalt: entweder ein **Alltagsvergleich** oder eine **Mini-Rechnung** mit kleinen, runden Zahlen.
- Der Vergleich muss im Kern stimmen. Wo er hinkt, sagt ein Halbsatz das dazu.
- Mehrere Kästen sind erlaubt, einer pro schwierigem Gedanken.

Beispiele zu Themen aus Tutorial 1 und 2:

> **Einfach erklärt:** Ein Echo kann eine Frequenz fast auslöschen, etwa auf ein Hundertstel. Beim Entzerren muss man sie dann wieder hundertfach verstärken. Das ist wie ein sehr leises Radio, das man voll aufdreht: Die Stimme wird wieder laut, das Rauschen aber genauso. Eine große Konditionszahl warnt genau davor.

> **Einfach erklärt:** Wir wollen $p(E)=1+2E+3E^2$ bei $E=2$ ausrechnen. Direkt sind das $1+2\cdot2+3\cdot2^2=17$ mit drei Multiplikationen. Horner rechnet von innen nach außen: $3\cdot2+2=8$, dann $8\cdot2+1=17$. Das Ergebnis ist dasselbe, aber es sind nur zwei Multiplikationen. Bei Grad 40 ist der Unterschied viel größer.

### Bilder

Wo immer ein Bild beim Verstehen hilft, kommt eins hinein. In dieser Reihenfolge:

1. **Diagramme aus `main.py`** direkt einbetten, nicht nur verlinken: `![Maximaler Fehler über dem Polynomgrad](1b_fehlervergleich.png)`. Der Alt-Text beschreibt, was zu sehen ist. Darunter steht ein Satz, worauf man achten soll.
2. **Abläufe** als Mermaid-Diagramm. GitHub zeigt es als Grafik an:

   ```mermaid
   flowchart LR
       A[Sendesignal x] --> B[Kanal mit Echo h] --> C[Empfang y]
       C --> D[DFT] --> E[durch H_k teilen] --> F[entzerrtes Signal]
   ```

3. **Vergleiche** als Tabelle, z. B. Verfahren, Aufwand und Fehler nebeneinander.
4. **Kleine Skizzen** als `text`-Block, z. B. fünf Stützstellen auf $[a,b]$:

   ```text
                   a                                       b
   äquidistant     o---------o---------o---------o---------o
   Tschebyscheff   -o------o-----------o-----------o------o-
   ```

5. **Erklärbild aus `main.py`** nur, wenn nichts davon reicht und eine kurze Plotfunktion genügt. Dateiname `<teil>_skizze_<inhalt>.png`, Farben aus der graphguide.

### Formeln

- Alle Formeln in LaTeX, auch einzelne Symbole im Fließtext ($n$, $H_k$). Nie als Code oder Klartext (`x^2`).
- Unter jeder abgesetzten Formel erklärt ein Satz „Dabei ist …“ jedes neue Symbol.

| Was | Schreibweise |
|---|---|
| Inline | `$p(E_j)=T_j$` |
| Abgesetzt | `$$` jeweils auf einer eigenen Zeile |
| Mehrere Formeln in einem Block | mit `,\qquad` trennen, am Ende ein Punkt |
| Mehrzeilige Herleitung | `\begin{aligned} … \end{aligned}` |
| Textindizes | `T_\mathrm{exakt}`, `e_\mathrm{daten}` |
| Dezimalkomma | `0{,}1` |
| Einheiten | `0{,}1\,^\circ\mathrm{C}`, `19{,}26\,\mathrm{mV}` |
| Große Zahlen | in Formeln `11\,000`, im Fließtext `14.000` |

## 7. Checkliste vor dem Commit

- [ ] Im Task-Ordner liegt als Code nur `main.py`: keine `requirements.txt`, keine Zusatzskripte (außer die Aufgabe verlangt sie).
- [ ] Nur Standardbibliothek, numpy und matplotlib (außer die Aufgabe verlangt mehr).
- [ ] `main()` und `if __name__ == "__main__":` sind da, auf Modulebene steht keine Logik.
- [ ] Namen und Kommentare sind deutsch, Bezeichner in ASCII, Kommentare ganze Sätze.
- [ ] `Tutorial N/graphguide.md` existiert, alle Farben im Code stammen daraus, und neue Einträge sind nachgetragen.
- [ ] Jede Kurve hat explizit `color=` und einen Marker oder Linienstil. Alle Diagramme sind mit `dpi=160` im Task-Ordner gespeichert.
- [ ] Das Programm läuft ohne Fehler durch: `.venv\Scripts\python.exe "Tutorial N\Task X\main.py"`.
- [ ] `concept.md` existiert und erklärt die Wissenschaft, nicht den Code. Sie ist sehr einfach formuliert, hat mindestens ein „Einfach erklärt“ und Formeln in LaTeX.
- [ ] `concept.md` bettet alle erzeugten Diagramme ein und nennt die Werte aus genau diesem Lauf.

## 8. Bekannte Abweichungen (Stand 01.12.2026)

Diese Dateien entsprechen den Regeln noch nicht. Bei der nächsten Überarbeitung angleichen, sonst so lassen.

- `Tutorial 1/Task 2/main.py`: Skript ohne `main()`, englische Namen (`times_dft`, `slope_dft`), Kommentare ohne Leerzeichen (`#Legt …`), Nummern-Banner.
- `Tutorial 1/Task 2/fast.py`: zweites Skript im Task-Ordner. Gehört in `main.py`, wenn die Aufgabe keine eigene Datei verlangt.
- `Tutorial 2/Task 2/main.py`: pandas, einfache Anführungszeichen, englische Namen (`E_nodes`), `dpi=300`.
- `Tutorial 2/Task 3b/`: `requirements.txt` und `.gitignore` im Task-Ordner.
- `Tutorial 2`: keine graphguide. `tab:blue` steht in Task 1 und 2 für Vandermonde + Horner, in `1a_kondition.png` für die Konditionszahl und in Task 3b für den Interpolationsfehler. Genau das soll die graphguide verhindern.
- `Tutorial 3/Task 1/main.py`: Type Hints, `_private`-Funktionen, eigene Grid- und dpi-Werte (`linestyle=":"`, `dpi=300`).
- `Tutorial 1` bis `3`: noch keine `graphguide.md`. Die Farben kommen aus dem matplotlib-Standard.
- `Tutorial 1/Task 1`: keine `concept.md`.
- Alle bestehenden `concept.md` (Tutorial 1–3): Diagramme sind nur verlinkt statt eingebettet, und es fehlen „Die Idee“, „Einfach erklärt“ und „Kurz gesagt“. Die Texte erklären teils noch den Code.
