# Aufgaben 1–2 – Wie schnell wird ein Runge-Kutta-Verfahren genau?

Ein Schwingkreis oder ein Ladevorgang wird durch eine **Differentialgleichung** beschrieben: eine Regel, wie schnell sich eine Größe ändert. Ein **Runge-Kutta-Verfahren** löst sie in kleinen Zeitschritten der Länge $h$. Wir testen sechs solche Verfahren an einer Gleichung mit bekannter Lösung. Dabei messen wir, wie schnell ihr Fehler schrumpft, wenn $h$ kleiner wird.

## Die Idee

Jedes Verfahren steckt in seinem **Butcher-Tableau** $(A,b,c)$. Das ist eine kleine Tabelle mit allen Zahlen, die ein Schritt braucht. Ein Schritt wertet die Steigung $f$ an Zwischenstellen aus, den **Stufen** $k_i$, und mittelt sie:

$$
k_i=f\Big(t_j+c_ih,\;y_j+h\sum_{n=1}^{s}a_{in}k_n\Big),\qquad y_{j+1}=y_j+h\sum_{i=1}^{s}b_ik_i.
$$

Dabei ist $s$ die Zahl der Stufen und $y_j$ die Näherung zur Zeit $t_j=jh$. Die **Konsistenzordnung** $p$ sagt, wie schnell der Fehler mit $h$ schrumpft: ungefähr wie $C\,h^p$.

> **Einfach erklärt:** Halbieren wir $h$, wird der Fehler um den Faktor $2^p$ kleiner. Beim Euler-Verfahren ($p=1$) halbiert er sich nur. Bei RK4 ($p=4$) wird er 16-mal kleiner. Im linken Teilbild von `aufgabe1_konvergenz.png` sind das die rosa Sterne von RK4. In unserem Lauf hat RK4 bei $h\approx0{,}0039$ einen Fehler von rund $3{,}7\cdot10^{-11}$. Bei halbem $h$ sind es rund $2{,}3\cdot10^{-12}$, also wirklich etwa ein Sechzehntel.

Getestet wird an der **Testgleichung** $y'=\lambda y$ mit $y(0)=1$, $\lambda=-4$ und $T=1$. Ihre exakte Lösung ist $y(t)=e^{-4t}$. So kennen wir den Fehler $|y_N-y(1)|$ genau.

Zu jeder Aufgabe gibt es ein Diagramm mit zwei Teilbildern: `aufgabe1_konvergenz.png` für Aufgabe 1 und `aufgabe2_konvergenz.png` für Aufgabe 2. Das linke Teilbild zeigt jeweils den Fehler über $h$, das rechte die gemessene Ordnung $q$.

## Aufgabe 1 – Explizite Verfahren

Ein Verfahren ist **explizit**, wenn jede Stufe nur die Stufen davor braucht. Dann ist $a_{in}=0$ für $n\ge i$, und alle Einträge von $A$ stehen unter der Diagonalen. Ein einziger Schritt reicht so für alle Tableaus. Wir vergleichen drei Verfahren:

| Verfahren | Stufen $s$ | Ordnung $p$ | Ein Schritt auf $y'=\lambda y$ mit $z=h\lambda$ |
|---|---|---|---|
| Explizites Euler | 1 | 1 | $y_{j+1}=(1+z)\,y_j$ |
| Heun | 2 | 2 | $y_{j+1}=\big(1+z+\tfrac{z^2}{2}\big)\,y_j$ |
| RK4 | 4 | 4 | $y_{j+1}=\big(1+z+\tfrac{z^2}{2}+\tfrac{z^3}{6}+\tfrac{z^4}{24}\big)\,y_j$ |

Die exakte Lösung macht pro Schritt $y(t_{j+1})=e^{z}\,y(t_j)$. Jedes Verfahren trifft die ersten $p+1$ Glieder der Reihe $e^z=1+z+\tfrac{z^2}{2}+\ldots$ genau.

In `aufgabe1_konvergenz.png` sind die drei Verfahren so gezeichnet: explizites Euler als lila Dreiecke, Heun als braune Kreuze, RK4 als rosa Sterne. Alle drei haben durchgezogene Linien.

Die **gemessene Ordnung** $q$ ist die Steigung der Fehlerkurve im linken Teilbild von `aufgabe1_konvergenz.png`. Dort sind beide Achsen logarithmisch. Das rechte Teilbild trägt genau diese Steigung $q$ über $h$ auf:

$$
q=\frac{\log\big(e(2h)/e(h)\big)}{\log 2}.
$$

Dabei ist $e(h)$ der Fehler bei $t=1$ mit Schrittweite $h$. Jeder Punkt im rechten Teilbild gehört also zu einem Paar benachbarter Punkte im linken Teilbild.

## Aufgabe 2 – Implizite Verfahren

Bei einem **impliziten** Verfahren steht $k_i$ auch auf der rechten Seite der eigenen Gleichung. Die Stufen sind dann die Lösung eines Gleichungssystems $G(k)=0$. Das löst in jedem Schritt das **Newton-Verfahren** (Skriptum, Algorithmus 8.1). Gestartet wird mit $k_i=f(t_j,y_j)$.

| Verfahren | Stufen $s$ | Ordnung $p$ | Ein Schritt auf $y'=\lambda y$ |
|---|---|---|---|
| Implizites Euler | 1 | 1 | $y_{j+1}=\dfrac{1}{1-z}\,y_j$ |
| Crank-Nicolson | 2 | 2 | $y_{j+1}=\dfrac{1+z/2}{1-z/2}\,y_j$ |
| Gauß (2-stufig) | 2 | 4 | $y_{j+1}=\dfrac{1+z/2+z^2/12}{1-z/2+z^2/12}\,y_j$ |

Das Gauß-Verfahren erreicht mit nur zwei Stufen Ordnung 4. Seine Knoten $c_{1,2}=\tfrac12\mp\tfrac{\sqrt3}{6}$ sind die Gauß-Legendre-Punkte.

`aufgabe2_konvergenz.png` zeigt alle sechs Verfahren. Die drei expliziten sehen aus wie in `aufgabe1_konvergenz.png`. Die impliziten sind gestrichelt: implizites Euler als olivgrüne Pluszeichen, Crank-Nicolson als türkise Dreiecke, Gauß als dunkelblaue Sechsecke.

## Diagramme lesen

### `aufgabe1_konvergenz.png` – die drei expliziten Verfahren

![Fehler und gemessene Ordnung der drei expliziten Verfahren über h](aufgabe1_konvergenz.png)

**Linkes Teilbild** („Fehler bei t = 1“): Hier ist der Fehler über $h$ aufgetragen, beide Achsen logarithmisch. Dann wird $C\,h^p$ zu einer Geraden mit Steigung $p$. Kleine $h$ liegen links, große rechts. Bei $h=2^{-10}\approx0{,}001$, also ganz links, hat Euler rund $1{,}4\cdot10^{-4}$, Heun rund $1{,}9\cdot10^{-7}$ und RK4 rund $1{,}4\cdot10^{-13}$.

**Rechtes Teilbild** („gemessene Ordnung q“): Hier steht die gemessene Ordnung, ganz links rund $1{,}00$, $2{,}00$ und $4{,}00$. Die grauen gestrichelten Linien sind die Konsistenzordnungen $p=1$, $2$ und $4$.

Für große $h$, also am rechten Rand beider Teilbilder, passt das noch nicht. Bei $h=0{,}25$ ist $z=-1$, und Euler multipliziert mit $1+z=0$. Die Näherung springt sofort auf null. Im linken Teilbild knickt die lila Kurve dort ab. Die Steigung zwischen $h=0{,}5$ und $0{,}25$ ergibt ein falsches $q$ von rund $5{,}7$. Im rechten Teilbild liegt dieser Punkt über dem oberen Rand, die Achse endet bei $5{,}5$. Man sieht nur die lila Linie, die oben aus dem Bild läuft.

### `aufgabe2_konvergenz.png` – alle sechs Verfahren

![Fehler und gemessene Ordnung aller sechs Verfahren über h](aufgabe2_konvergenz.png)

**Linkes Teilbild:** Bei gleicher Ordnung liegen die Kurven für kleine $h$ nah beieinander. Die olivgrüne Kurve (implizites Euler) und die lila Kurve (explizites Euler) fallen dort fast zusammen. Die dunkelblaue Kurve (Gauß) liegt noch unter der rosa Kurve (RK4), bei $h=2^{-10}$ rund $2{,}4\cdot10^{-14}$.

**Rechtes Teilbild und Antwort auf die Frage:** Die gemessene Ordnung stimmt nur für kleine $h$ mit der Konsistenzordnung überein. Erst dann ist $z=h\lambda$ klein, und die vernachlässigten höheren Glieder in $h$ spielen keine Rolle mehr. Im rechten Teilbild von `aufgabe2_konvergenz.png` heißt das: Von rechts kommend legt sich jede Kurve erst ab einem bestimmten $h$ an ihre graue Linie. Das Programm rechnet aus, ab wann $|q-p|\le0{,}1$ bis zum Ende gilt:

| Verfahren | ab $h\le$ | also $\lvert h\lambda\rvert\le$ |
|---|---|---|
| Explizites Euler | $2^{-5}\approx0{,}031$ | $0{,}125$ |
| Heun, RK4 | $2^{-6}\approx0{,}016$ | $0{,}0625$ |
| Crank-Nicolson, Gauß | $2^{-3}=0{,}125$ | $0{,}5$ |
| Implizites Euler | $2^{-2}=0{,}25$ | $1$ |

Die impliziten Verfahren erreichen ihre Ordnung also schon bei viel größeren Schritten. Im rechten Teilbild sieht man das daran, dass die gestrichelten Kurven schon weiter rechts an ihrer grauen Linie anliegen.

## Kurz gesagt

- Jedes Runge-Kutta-Verfahren ist durch sein Butcher-Tableau gegeben; explizite brauchen nur einen gemeinsamen Schritt, implizite zusätzlich einen Gleichungslöser.
- Im log-log-Plot ist der Fehler eine Gerade mit Steigung $p$: Euler 1, Heun und Crank-Nicolson 2, RK4 und Gauß 4.
- Das gilt erst, wenn $h\lambda$ klein ist. Für große Schritte weicht die gemessene Ordnung ab, bei expliziten Verfahren stärker als bei impliziten.
