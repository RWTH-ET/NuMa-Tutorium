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
| Ziel / Toleranz | `black` | `--` | `FARBE_ZIEL` | |
| Schranke / Referenz (z. B. exakte Lösung, Steigung $h^3$) | `gray` | `--` | `FARBE_SCHRANKE` | Task a |
| Zweite Referenz im selben Bild (z. B. Steigung $h^1$) | `gray` | `:` | `FARBE_SCHRANKE` | Task a |
| Lösung $y$ (Komponente $z_0$) | `tab:blue` | `o-` | `FARBE_Y` | Task a |
| Erste Ableitung $y'$ (Komponente $z_1$) | `tab:orange` | `s-` | `FARBE_Y1` | Task a |
| Zweite Ableitung $y''$ (Komponente $z_2$) | `tab:green` | `^-` | `FARBE_Y2` | Task a |
| Runge-Kutta 3 (Simpson / Kutta) | `tab:red` | `D-` | `FARBE_RK3` | Task a |
| Explizites Euler-Verfahren | `tab:purple` | `v-` | `FARBE_EULER` | Task a |

## Noch frei

Farben: `tab:brown`, `tab:pink`, `tab:olive`, `tab:cyan`
Marker: alle fünf vergeben; weitere Kurven mit `-` plus einem der Marker `x`, `+`, `*`
