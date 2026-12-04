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
| Ziel / Toleranz | `black` | `--` | `FARBE_ZIEL` | |
| Schranke / Referenz (z. B. exakte Lösung, Steigung $h^3$, Schranke $Th/2$) | `gray` | `--` | `FARBE_SCHRANKE` | Task a, Task b |
| Zweite Referenz im selben Bild (z. B. Steigung $h^1$, Stabilitätsgrenze) | `gray` | `:` | `FARBE_SCHRANKE` | Task a, Task b |
| Gewählte Punkte $z=h\lambda$ im Stabilitätsgebiet | `gray` | `x` (nur Marker) | `FARBE_SCHRANKE` | Task b |
| Lösung $y$ (Komponente $z_0$, bei Van der Pol $x$) | `tab:blue` | `o-` | `FARBE_Y` | Task a, Task b |
| Erste Ableitung $y'$ (Komponente $z_1$) | `tab:orange` | `s-` | `FARBE_Y1` | Task a |
| Zweite Ableitung $y''$ (Komponente $z_2$) | `tab:green` | `^-` | `FARBE_Y2` | Task a |
| Runge-Kutta 3 (Simpson / Kutta) | `tab:red` | `D-` | `FARBE_RK3` | Task a |
| Explizites Euler-Verfahren | `tab:purple` | `v-` | `FARBE_EULER` | Task a, Task b |
| Verfahren von Heun | `tab:brown` | `<-` | `FARBE_HEUN` | Task b |
| Klassisches Runge-Kutta-Verfahren (RK4) | `tab:pink` | `>-` | `FARBE_RK4` | Task b |
| Implizites Euler-Verfahren | `tab:olive` | `p-` | `FARBE_EULER_IMPLIZIT` | Task b |
| Crank-Nicolson | `tab:cyan` | `h-` | `FARBE_CRANK_NICOLSON` | Task b |
| Gauß-Verfahren (2-stufiges Gauß-Legendre) | `navy` | `*-` | `FARBE_GAUSS` | Task b |
| Betragsgrößter Eigenwert $\lvert\lambda_1\rvert$ der Jacobi-Matrix | `magenta` | `-` | `FARBE_LAMBDA1` | Task b |
| Betragskleinster Eigenwert $\lvert\lambda_2\rvert$ der Jacobi-Matrix | `teal` | `--` | `FARBE_LAMBDA2` | Task b |
| Steifheitsquotient $\lvert\lambda_1\rvert/\lvert\lambda_2\rvert$ | `goldenrod` | `-` | `FARBE_QUOTIENT` | Task b |

## Noch frei

Farben: Die tab10-Palette ist vergeben. Task b hat sie um `navy`, `magenta`, `teal` und `goldenrod` erweitert. Weitere Farben bei Bedarf aus den benannten matplotlib-Farben, deutlich verschieden von allen oben, z. B. `darkgreen` oder `sienna`.
Marker: `o`, `s`, `^`, `D`, `v`, `<`, `>`, `p`, `h`, `*`, `x` sind vergeben; frei sind noch `+`, `d`, `P`, `X`
