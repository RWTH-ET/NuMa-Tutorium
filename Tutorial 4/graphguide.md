# Graphguide – Tutorial 4

Gilt für alle Diagramme dieses Tutorials. Vorhandene Zeilen wiederverwenden,
neue unten anhängen, bestehende nicht umfärben.

## Grundeinstellungen

- `plt.figure(figsize=(9, 5))`, speichern mit `dpi=160`
- `plt.grid(True, which="both", alpha=0.3)`
- Fehler und Konditionszahlen auf `semilogy`, Fehler über der Schrittweite $h$ auf `loglog`

## Zuordnung

| Bedeutung | Farbe | Marker/Linie | Konstante im Code | Verwendet in |
|---|---|---|---|---|
| Ziel / Toleranz | `black` | `--` | `FARBE_ZIEL` | Task c |
| Schranke / Referenz (z. B. exakte Lösung, Steigung $h^3$, Stabilitätsgrenze) | `gray` | `--` | `FARBE_SCHRANKE` | Task a, Task c |
| Zweite Referenz im selben Bild (z. B. Steigung $h^1$) | `gray` | `:` | `FARBE_SCHRANKE` | Task a |
| Lösung $y$ (Komponente $z_0$) | `tab:blue` | `o-` | `FARBE_Y` | Task a |
| Erste Ableitung $y'$ (Komponente $z_1$) | `tab:orange` | `s-` | `FARBE_Y1` | Task a |
| Zweite Ableitung $y''$ (Komponente $z_2$) | `tab:green` | `^-` | `FARBE_Y2` | Task a |
| Runge-Kutta 3 (Simpson / Kutta) | `tab:red` | `D-` | `FARBE_RK3` | Task a |
| Explizites Euler-Verfahren | `tab:purple` | `v-` | `FARBE_EULER` | Task a, Task c |
| Verfahren von Heun | `tab:brown` | `x-` | `FARBE_HEUN` | Task c |
| Klassisches Runge-Kutta-Verfahren (RK4) | `tab:pink` | `*-` | `FARBE_RK4` | Task c |
| Implizites Euler-Verfahren | `tab:olive` | `P--` | `FARBE_EULER_IMPLIZIT` | Task c |
| Crank-Nicolson | `tab:cyan` | `<--` | `FARBE_CRANK_NICOLSON` | Task c |
| Gauß-Legendre, 2-stufig | `navy` | `h--` | `FARBE_GAUSS` | Task c |

Explizite Verfahren haben eine durchgezogene Linie (`-`), implizite eine gestrichelte (`--`).

## Noch frei

Farben: keine aus der tab10-Palette mehr. `navy` (Gauß) ist eine Zusatzfarbe, weitere nur
in klar unterscheidbaren benannten Farben (z. B. `darkgoldenrod`, `teal`).
Marker: `o`, `s`, `^`, `D`, `v`, `x`, `*`, `P`, `<`, `h` vergeben; frei z. B. `+`, `X`, `>`, `p`
