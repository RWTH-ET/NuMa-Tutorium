# Graphguide – Tutorial 4

Gilt für alle Diagramme dieses Tutorials. Vorhandene Zeilen wiederverwenden,
neue unten anhängen, bestehende nicht umfärben.

## Grundeinstellungen

- `plt.figure(figsize=(9, 5))`, speichern mit `dpi=160`
- `plt.grid(True, which="both", alpha=0.3)`
- Fehler und Konditionszahlen auf `semilogy`, Fehler über der Schrittweite $h$ auf `loglog`
- Fehler mit Vorzeichen auf `symlog` mit `linthresh`, sodass kleine Fehler im linearen Teil sichtbar bleiben (Task b: `linthresh=0.1`)
- Gemessene Ordnung $q$ über $h$ auf `semilogx`, Konsistenzordnungen $p$ als graue `--`-Linien
- Dichte Kurven (Tausende Punkte) ohne Marker mit `-`; bei einigen Hundert Punkten den Marker mit `markevery` ausdünnen
- Fehlerachse nur so weit wie nötig (Task c: $10^{-11}$ bis $10^{2}$); explodierende Fehler dürfen oben aus dem Bild laufen, ein grauer Text weist darauf hin
- Viele Legendeneinträge (mehr als etwa 6) unter das Bild: `bbox_to_anchor=(0.5, -0.15)`, `loc="upper center"`, Spalten nach Gruppen (explizit, implizit, Referenzen)
- Stabilitätsgebiete: Fläche `contourf` in der Farbe des Verfahrens mit `alpha=0.35`, Rand $|R(z)|=1$ als `contour` in derselben Farbe

## Zuordnung

| Bedeutung | Farbe | Marker/Linie | Konstante im Code | Verwendet in |
|---|---|---|---|---|
| Ziel / Toleranz | `black` | `--` | `FARBE_ZIEL` | Task c |
| Schranke / Referenz (z. B. exakte Lösung, Konsistenzordnung $p$, Stabilitätsgrenze, Schranke $Th/2$) | `gray` | `--` | `FARBE_SCHRANKE` | Task a, Task b, Task c |
| Zweite Referenz im selben Bild (z. B. Stabilitätsgrenze neben $Th/2$ oder RK4-Grenze neben Euler/Heun) | `gray` | `:` | `FARBE_SCHRANKE` | Task b, Task c |
| Lösung $y$ (bei Van der Pol $x$) | `tab:blue` | `o-` | `FARBE_Y` | Task b |
| Explizites Euler-Verfahren | `tab:purple` | `v-` | `FARBE_EULER` | Task a, Task b, Task c |
| Verfahren von Heun | `tab:brown` | `x-` | `FARBE_HEUN` | Task a, Task b, Task c |
| Klassisches Runge-Kutta-Verfahren (RK4) | `tab:pink` | `*-` | `FARBE_RK4` | Task a, Task b, Task c |
| Implizites Euler-Verfahren | `tab:olive` | `P--` | `FARBE_EULER_IMPLIZIT` | Task a, Task b, Task c |
| Crank-Nicolson | `tab:cyan` | `<--` | `FARBE_CRANK_NICOLSON` | Task a, Task b, Task c |
| Gauß-Legendre, 2-stufig | `navy` | `h--` | `FARBE_GAUSS` | Task a, Task b, Task c |
| Gewählte Punkte $z=h\lambda$ im Stabilitätsgebiet | `gray` | `X` (nur Marker) | `FARBE_SCHRANKE` | Task b |
| Betragsgrößter Eigenwert $\lvert\lambda_1\rvert$ der Jacobi-Matrix | `magenta` | `-` | `FARBE_LAMBDA1` | Task b |
| Betragskleinster Eigenwert $\lvert\lambda_2\rvert$ der Jacobi-Matrix | `teal` | `--` | `FARBE_LAMBDA2` | Task b |
| Steifheitsquotient $\lvert\lambda_1\rvert/\lvert\lambda_2\rvert$ | `darkgoldenrod` | `-` | `FARBE_QUOTIENT` | Task b |

Explizite Verfahren haben eine durchgezogene Linie (`-`), implizite eine gestrichelte (`--`).

## Noch frei

Farben: `tab:orange`, `tab:green`, `tab:red` (wieder frei, seit Task a neu aufgebaut ist).
`navy` (Gauß), `magenta`, `teal` und `darkgoldenrod` sind Zusatzfarben, weitere nur in klar
unterscheidbaren benannten Farben (z. B. `darkgreen`).
Marker: `o`, `v`, `x`, `*`, `P`, `<`, `h`, `X` vergeben; frei `s`, `^`, `D` und z. B. `+`, `>`, `p`
