# Graphguide – Tutorial 4

Gilt für alle Diagramme dieses Tutorials. Vorhandene Zeilen wiederverwenden,
neue unten anhängen, bestehende nicht umfärben.

## Grundeinstellungen

- `plt.figure(figsize=(9, 5))`, speichern mit `dpi=160`
- `plt.grid(True, which="both", alpha=0.3)`
- Fehler und Konditionszahlen auf `semilogy`, Fehler über der Schrittweite $h$ auf `loglog`
- Dichte Kurven (Tausende Punkte) ohne Marker mit `-`; bei einigen Hundert Punkten den Marker mit `markevery` ausdünnen
- Stabilitätsgebiete: Fläche `contourf` in der Farbe des Verfahrens mit `alpha=0.35`, Rand $|R(z)|=1$ als `contour` in derselben Farbe

## Zuordnung

| Bedeutung | Farbe | Marker/Linie | Konstante im Code | Verwendet in |
|---|---|---|---|---|
| Ziel / Toleranz | `black` | `--` | `FARBE_ZIEL` | Task c |
| Schranke / Referenz (z. B. exakte Lösung, Steigung $h^3$, Stabilitätsgrenze, Schranke $Th/2$) | `gray` | `--` | `FARBE_SCHRANKE` | Task a, Task b, Task c |
| Zweite Referenz im selben Bild (z. B. Steigung $h^1$, Stabilitätsgrenze neben $Th/2$) | `gray` | `:` | `FARBE_SCHRANKE` | Task a, Task b |
| Lösung $y$ (Komponente $z_0$, bei Van der Pol $x$) | `tab:blue` | `o-` | `FARBE_Y` | Task a, Task b |
| Erste Ableitung $y'$ (Komponente $z_1$) | `tab:orange` | `s-` | `FARBE_Y1` | Task a |
| Zweite Ableitung $y''$ (Komponente $z_2$) | `tab:green` | `^-` | `FARBE_Y2` | Task a |
| Runge-Kutta 3 (Simpson / Kutta) | `tab:red` | `D-` | `FARBE_RK3` | Task a |
| Explizites Euler-Verfahren | `tab:purple` | `v-` | `FARBE_EULER` | Task a, Task b, Task c |
| Verfahren von Heun | `tab:brown` | `x-` | `FARBE_HEUN` | Task b, Task c |
| Klassisches Runge-Kutta-Verfahren (RK4) | `tab:pink` | `*-` | `FARBE_RK4` | Task b, Task c |
| Implizites Euler-Verfahren | `tab:olive` | `P--` | `FARBE_EULER_IMPLIZIT` | Task b, Task c |
| Crank-Nicolson | `tab:cyan` | `<--` | `FARBE_CRANK_NICOLSON` | Task b, Task c |
| Gauß-Legendre, 2-stufig | `navy` | `h--` | `FARBE_GAUSS` | Task b, Task c |
| Gewählte Punkte $z=h\lambda$ im Stabilitätsgebiet | `gray` | `X` (nur Marker) | `FARBE_SCHRANKE` | Task b |
| Betragsgrößter Eigenwert $\lvert\lambda_1\rvert$ der Jacobi-Matrix | `magenta` | `-` | `FARBE_LAMBDA1` | Task b |
| Betragskleinster Eigenwert $\lvert\lambda_2\rvert$ der Jacobi-Matrix | `teal` | `--` | `FARBE_LAMBDA2` | Task b |
| Steifheitsquotient $\lvert\lambda_1\rvert/\lvert\lambda_2\rvert$ | `darkgoldenrod` | `-` | `FARBE_QUOTIENT` | Task b |

Explizite Verfahren haben eine durchgezogene Linie (`-`), implizite eine gestrichelte (`--`).

## Noch frei

Farben: keine aus der tab10-Palette mehr. `navy` (Gauß), `magenta`, `teal` und `darkgoldenrod`
sind Zusatzfarben, weitere nur in klar unterscheidbaren benannten Farben (z. B. `darkgreen`).
Marker: `o`, `s`, `^`, `D`, `v`, `x`, `*`, `P`, `<`, `h`, `X` vergeben; frei z. B. `+`, `>`, `p`
