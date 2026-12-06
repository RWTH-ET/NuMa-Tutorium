# Aufgaben 3–4 – Wann ist ein Problem steif?

Manche Vorgänge haben einen schnellen und einen langsamen Anteil, etwa ein Schwingkreis mit einem stark gedämpften Bauteil. Der schnelle Anteil ist oft längst abgeklungen. Trotzdem zwingt er explizite Verfahren zu winzigen Schritten. Solche Probleme heißen **steif**. Wir messen, welche Runge-Kutta-Verfahren damit zurechtkommen: an der Prothero-Robinson-Gleichung (Aufgabe 3) und am Van-der-Pol-Oszillator (Aufgabe 4).

## Die Idee

Die sechs Verfahren kennen wir aus [Aufgaben 1–2](../Task%20a/concept.md): explizites Euler, Heun und RK4 sowie implizites Euler, Crank-Nicolson und Gauß. Dort ging es um **Genauigkeit**: Wie schnell wird der Fehler kleiner, wenn $h$ kleiner wird? Jetzt geht es um **Stabilität**: Schaukeln sich kleine Fehler von Schritt zu Schritt auf, oder sterben sie aus?

Auf der **Testgleichung** $y'=\lambda y$ wird jeder Schritt zu einer Multiplikation:

$$
y_{j+1}=R(z)\,y_j,\qquad z=h\lambda.
$$

Dabei ist $h$ die Schrittweite und $\lambda$ die Zahl aus der Gleichung. $R$ heißt **Stabilitätsfunktion** des Verfahrens. Beim expliziten Euler-Verfahren ist $R(z)=1+z$. Die exakte Lösung $y(t)=e^{\lambda t}$ macht pro Schritt den Faktor $e^{z}$. Das Verfahren ersetzt ihn durch $R(z)$.

**Was ist $z$?** $z$ ist keine Funktion, sondern eine einzelne Zahl. Gesucht ist weiterhin die Funktion $y(t)$. $z=h\lambda$ sagt, wie stark sich die Lösung innerhalb eines Schritts ändert. Für das Verfahren zählt nur dieses Produkt, nicht $h$ und $\lambda$ einzeln:

| $\lambda$ | $h$ | $z=h\lambda$ | Euler-Faktor $1+z$ |
|---|---|---|---|
| $-4$ | $0{,}125$ | $-0{,}5$ | $0{,}5$ |
| $-1000$ | $0{,}001$ | $-1$ | $0$ |
| $-1$ | $1$ | $-1$ | $0$ |
| $-1000$ | $0{,}003$ | $-3$ | $-2$ |

Die zweite und dritte Zeile verhalten sich gleich, obwohl $\lambda$ und $h$ ganz verschieden sind. In der letzten Zeile wechselt die Näherung in jedem Schritt das Vorzeichen und verdoppelt sich.

Jeder kleine Fehler, der einmal entstanden ist, wird in jedem weiteren Schritt mit $R(z)$ multipliziert. Ist $|R(z)|\le1$, heißt das Verfahren für dieses $z$ **stabil**, sonst **instabil**.

> **Einfach erklärt:** Jeder Schritt multipliziert einen alten Fehler mit $R(z)$. Bei $|R|=0{,}5$ wird aus $0{,}01$ nach zwei Schritten $0{,}0025$, der Fehler stirbt aus. Bei $|R|=1{,}5$ wird aus $0{,}01$ nach zehn Schritten schon $0{,}58$ und nach vierzig Schritten über 100.000. Das Verfahren ist dann **instabil**. Ob das passiert, hängt nur vom Produkt $z=h\lambda$ ab. Die Zahlen hier sind ausgedacht. Den echten Fall mit $|R|=1{,}5$ zeigt `aufgabe3_instabilitaet.png` in Teil 2.

## Aufgabe 3, Teil 1 – Wo ist ein Verfahren stabil?

Das **Stabilitätsgebiet** eines Verfahrens ist die Menge aller $z$ mit $|R(z)|\le1$. Wir messen es, ohne eine Formel für $R$ zu kennen. Mit $y_0=1$ und $h=1$ liefert ein einziger Schritt direkt $y_1=R(\lambda)$. Das Programm macht diesen Schritt für jedes $z$ auf einem Gitter über $[-5,3]\times[-4,4]\,\mathrm{i}$.

Das Ergebnis ist `aufgabe3_stabilitaetsgebiete.png` mit sechs Teilbildern. Die obere Reihe zeigt die expliziten Verfahren: Euler explizit, Heun und RK4. Die untere Reihe zeigt die impliziten: Euler implizit, Crank-Nicolson und Gauß.

**Warum eine Fläche?** $\lambda$ darf komplex sein, und dann ist es auch $z$. Das passiert bei Schwingungen: $e^{\lambda t}$ mit $\lambda=-1+3\mathrm{i}$ ist eine abklingende Schwingung. Der Realteil steuert das Abklingen, der Imaginärteil die Frequenz. Deshalb zeigt jedes Teilbild von `aufgabe3_stabilitaetsgebiete.png` $\mathrm{Re}\,z$ nach rechts und $\mathrm{Im}\,z$ nach oben. Ist $\lambda$ reell und negativ wie in Teil 2, zählt nur die negative reelle Achse. Im Bild ist das die waagrechte Linie $\mathrm{Im}\,z=0$ links von null.

So liest man jedes Teilbild von `aufgabe3_stabilitaetsgebiete.png`. Die Fläche hat die Farbe des Verfahrens:

| Bereich | Bedeutung | Ein alter Fehler wird pro Schritt … |
|---|---|---|
| farbig | $\lvert R(z)\rvert<1$ | kleiner |
| Randlinie | $\lvert R(z)\rvert=1$ | gleich groß gehalten |
| weiß | $\lvert R(z)\rvert>1$ | größer |

> **Einfach erklärt:** Das Stabilitätsgebiet ist wie eine Landkarte mit sicheren und gefährlichen Zonen. Die Karte ist `aufgabe3_stabilitaetsgebiete.png`, ein Teilbild pro Verfahren. Wir rechnen $z=h\lambda$ aus und suchen diesen Ort auf der Karte. Liegt er im farbigen Bereich, bleibt die Rechnung ruhig. Liegt er im weißen Bereich, wächst jeder Fehler mit jedem Schritt. Bei Euler (Teilbild oben links) endet die sichere Zone auf der reellen Achse bei $z=-2$. Für $\lambda=-1000$ muss also $h\le2/1000=0{,}002$ sein.

Die Formen in `aufgabe3_stabilitaetsgebiete.png` folgen direkt aus $R$. Bei expliziten Verfahren ist $R$ ein Polynom, bei impliziten ein Bruch:

$$
R_\mathrm{Euler}(z)=1+z,\qquad R_\mathrm{impl.\,Euler}(z)=\frac{1}{1-z},\qquad R_\mathrm{CN}(z)=\frac{1+z/2}{1-z/2}.
$$

Dabei gehört die erste Formel zum expliziten Euler-Verfahren, die zweite zum impliziten und die dritte zu Crank-Nicolson.

- **Euler explizit** (oben links, lila): $|1+z|\le1$ heißt: $z$ liegt höchstens $1$ von $-1$ entfernt. Das ist die Kreisscheibe um $-1$ mit Radius $1$.
- **Euler implizit** (unten links, olivgrün): $|1/(1-z)|\le1$ heißt $|1-z|\ge1$. $z$ liegt also mindestens $1$ von $+1$ entfernt. Stabil ist alles außer der Kreisscheibe um $+1$. Im Bild ist sie der weiße Kreis.
- **Crank-Nicolson und Gauß** (unten Mitte, türkis, und unten rechts, dunkelblau): Stabil ist genau die linke Halbebene. Der Rand ist die imaginäre Achse, also die senkrechte Linie bei $\mathrm{Re}\,z=0$.

Ein Polynom wächst für große $|z|$ über alle Grenzen. Deshalb ist das Gebiet eines expliziten Verfahrens eine beschränkte Insel, wie in der oberen Reihe des Bilds. Ein Bruch wie $1/(1-z)$ bleibt dagegen in der ganzen linken Halbebene höchstens $1$. Solche Verfahren heißen **A-stabil**. Das ist die untere Reihe des Bilds.

Die folgende Tabelle rechnet das Programm auf demselben Gitter aus, auf dem auch das Bild entsteht. Den Rand auf der negativen reellen Achse sieht man im Bild dort, wo die Randlinie die waagrechte Achse links von null schneidet. „Jenseits von $-5$“ heißt: Das Gebiet reicht über den linken Bildrand hinaus.

| Verfahren | Rand auf der negativen reellen Achse | größtes $\lvert R(z)\rvert$ bei $\mathrm{Re}\,z<0$ im Fenster |
|---|---|---|
| Euler explizit | $-2$ | rund $5{,}7$ |
| Heun | $-2$ | rund $16$ |
| RK4 | rund $-2{,}79$ | rund $44$ |
| Euler implizit | jenseits von $-5$ | rund $0{,}94$ |
| Crank-Nicolson | jenseits von $-5$ | rund $0{,}99$ |
| Gauß | jenseits von $-5$ | rund $0{,}96$ |

Der weiße Bereich rechts von null ist kein Problem. Gemeint sind in `aufgabe3_stabilitaetsgebiete.png` der weiße Kreis bei implizitem Euler und die weiße rechte Hälfte bei Crank-Nicolson und Gauß. Dort ist $\mathrm{Re}\,\lambda>0$, und auch die exakte Lösung wächst. Wichtig ist die linke Hälfte: Dort klingt die echte Lösung ab, und das Verfahren soll das auch tun.

Für die Versuche in Teil 2 wählen wir zwei Punkte auf der negativen reellen Achse. In `aufgabe3_stabilitaetsgebiete.png` sind das die beiden grauen Kreuze in jedem Teilbild: eins bei $z=-2{,}5$ und eins ganz am linken Rand bei $z=-5$. Ein Schritt mit dem Programm liefert:

| Verfahren | $\lvert R(-2{,}5)\rvert$ | $\lvert R(-5)\rvert$ |
|---|---|---|
| Euler explizit | $1{,}5$ | $4$ |
| Heun | rund $1{,}6$ | $8{,}5$ |
| RK4 | rund $0{,}65$ | rund $13{,}7$ |
| Euler implizit | rund $0{,}29$ | rund $0{,}17$ |
| Crank-Nicolson | rund $0{,}11$ | rund $0{,}43$ |
| Gauß | rund $0{,}10$ | rund $0{,}10$ |

Bei $z=-2{,}5$ sind Euler und Heun instabil, RK4 ist noch stabil. Im Bild liegt das rechte Kreuz bei Euler und Heun im Weißen, bei RK4 gerade noch in der rosa Fläche. Bei $z=-5$ sind alle expliziten Verfahren instabil und alle impliziten stabil. Das linke Kreuz liegt oben überall im Weißen und unten überall in der Fläche.

## Aufgabe 3, Teil 2 – Drei Versuche an der Prothero-Robinson-Gleichung

Die **Prothero-Robinson-Gleichung** hat für $y_0=1$ immer dieselbe Lösung:

$$
y'=\lambda\,(y-\cos t)-\sin t,\qquad y(0)=1,\qquad y(t)=\cos t.
$$

Dabei bestimmt $\lambda<0$ nur, wie schnell Abweichungen von $\cos t$ abklingen. Der Fehler am Ende setzt sich aus den lokalen Fehlern $\tau_j$ aller Schritte zusammen:

$$
e_N=\sum_{j=0}^{N-1}R(h\lambda)^{N-1-j}\,\tau_j.
$$

Dabei ist $R(h\lambda)^{N-1-j}$ der Teil für die **Stabilität** und $\tau_j$ der Teil für die **Genauigkeit**. Beim expliziten Euler gilt $|\tau_j|\le h^2/2$, ganz ohne $\lambda$. Ist $|R|\le1$, folgt $|e_N|\le Th/2$. Mit dieser Formel wählen wir die drei Versuche vorab. Das Programm prüft sie danach auf $[0,10]$:

| Versuch | Verfahren | $\lambda$ | $h$ | $z$ | $\lvert R(z)\rvert$ | Vorhersage | gemessener max. Fehler |
|---|---|---|---|---|---|---|---|
| Instabilität | Euler explizit | $-10$ | $0{,}25$ | $-2{,}5$ | $1{,}5$ | instabil | rund $1{,}4\cdot10^{5}$ |
| | RK4 | $-10$ | $0{,}25$ | $-2{,}5$ | $0{,}65$ | stabil | rund $0{,}025$ |
| Steifheit | Euler explizit | $-100$ | $0{,}05$ | $-5$ | $4$ | instabil | rund $6\cdot10^{116}$ |
| | Heun | $-100$ | $0{,}05$ | $-5$ | $8{,}5$ | instabil | rund $3\cdot10^{182}$ |
| | RK4 | $-100$ | $0{,}05$ | $-5$ | $13{,}7$ | instabil | rund $6\cdot10^{223}$ |
| | Euler implizit | $-100$ | $0{,}05$ | $-5$ | $0{,}17$ | stabil | rund $2{,}5\cdot10^{-4}$ |
| | Crank-Nicolson | $-100$ | $0{,}05$ | $-5$ | $0{,}43$ | stabil | rund $2{,}1\cdot10^{-6}$ |
| | Gauß | $-100$ | $0{,}05$ | $-5$ | $0{,}10$ | stabil | rund $1{,}4\cdot10^{-6}$ |
| Genauigkeit | Euler explizit | 60 Werte von $-0{,}1$ bis $-200$ | $0{,}01$ | $-0{,}001$ bis $-2$ | $\le1$ | stabil | höchstens rund $5{,}3\cdot10^{-3}$ |

Jeder Versuch hat ein eigenes Diagramm (mehr dazu unter „Diagramme lesen“):

- **Instabilität:** `aufgabe3_instabilitaet.png`. Der gemessene Fehler ist jeweils der höchste Punkt einer Kurve. Bei Euler ist das der rechte Rand bei $t=10$.
  Dazu zeigt `aufgabe3_instabilitaet_vorzeichen.png` denselben Versuch ohne Betrag, also mit Vorzeichen.
- **Steifheit:** `aufgabe3_steifheit.png`. Die riesigen Fehler der expliziten Verfahren liegen weit über dem oberen Bildrand bei $10^{30}$. Sie stehen nur in der Konsolenausgabe. Die Fehler der impliziten Verfahren sind die höchsten Punkte der gestrichelten Kurven.
- **Genauigkeit:** `aufgabe3_genauigkeit.png`. Jeder Punkt ist der maximale Fehler für ein $\lambda$. Der Wert $5{,}3\cdot10^{-3}$ ist das flache Stück ganz links bei kleinem $|\lambda|$.

Jede Vorhersage trifft ein. **Für steife Probleme eignen sich die impliziten Verfahren:** Ihr Stabilitätsgebiet enthält die ganze linke Halbebene. Dort begrenzt nur die Genauigkeit die Schrittweite, nicht die Stabilität.

> **Einfach erklärt:** Steifheit ist wie eine Dusche, die sehr schnell auf den Regler reagiert. Ist das Wasser zu heiß, drehst du kräftig Richtung kalt. Drehst du zu weit, wird es kälter, als es vorher heiß war. Dann drehst du noch weiter zurück, und alles schaukelt sich auf. Genau das macht das explizite Euler-Verfahren bei $z<-2$: $R=1+z$ ist negativ und betragsmäßig größer als $1$. In `aufgabe3_steifheit.png` ist das die steil steigende lila Linie. Ein implizites Verfahren schaut, wo das Wasser *nach* dem Drehen landet. Deshalb schaukelt es sich nicht auf. Der Vergleich hinkt nur darin, dass ein Mensch irgendwann vorsichtiger dreht.

## Aufgabe 4 – Der Van-der-Pol-Oszillator

Der Oszillator $x''-\mu(1-x^2)\,x'+x=0$ wird mit $v=x'$ zum System:

$$
f_\mu(y)=\begin{pmatrix}v\\ \mu(1-x^2)\,v-x\end{pmatrix},\qquad
J_{f_\mu}(y)=\begin{pmatrix}0&1\\ -2\mu xv-1&\mu(1-x^2)\end{pmatrix},\qquad y(0)=\begin{pmatrix}2\\0\end{pmatrix}.
$$

Dabei ist $x$ die Auslenkung, $v$ die Geschwindigkeit und $J_{f_\mu}$ die **Jacobi-Matrix**, also die Ableitung von $f_\mu$ nach $y$. Kleine Abweichungen $w$ von der Lösung gehorchen ungefähr $w'=J_{f_\mu}w$. Die Eigenwerte $\lambda_1,\lambda_2$ von $J_{f_\mu}$ übernehmen also die Rolle von $\lambda$, aber nur an der Stelle, an der die Lösung gerade ist. Der **Steifheitsquotient** $|\lambda_1|/|\lambda_2|$ mit $|\lambda_1|\ge|\lambda_2|$ vergleicht die schnellste mit der langsamsten Zeitskala.

Zu jedem $\mu$ gibt es ein Diagramm: `aufgabe4_mu1.png`, `aufgabe4_mu10.png` und `aufgabe4_mu100.png`. Jedes hat drei Teilbilder: oben $x(t)$, in der Mitte $|\lambda_1|$ und $|\lambda_2|$, unten den Quotienten. Die Spalten der Tabelle rechnet das Programm aus. Im Bild findet man $|\lambda_1|$ und $|\lambda_2|$ im mittleren Teilbild, die Quotienten im unteren.

| $\mu$ | größtes $\lvert\lambda_1\rvert$ | Median des Quotienten | größter Quotient | $\lvert\lambda_1\rvert$ dort | $\lvert\lambda_2\rvert$ dort |
|---|---|---|---|---|---|
| $1$ | rund $3{,}0$ | rund $2{,}2$ | rund $4{,}7\cdot10^{4}$ | rund $2{,}9$ | rund $6\cdot10^{-5}$ |
| $10$ | rund $31$ | rund $190$ | rund $5{,}5\cdot10^{4}$ | rund $31$ | rund $6\cdot10^{-4}$ |
| $100$ | rund $300$ | rund $2\cdot10^{4}$ | rund $9\cdot10^{5}$ | rund $300$ | rund $3\cdot10^{-4}$ |

Der größte Quotient ist bei allen drei $\mu$ riesig. Er entsteht jedes Mal, weil $|\lambda_2|$ kurz durch null läuft. Im mittleren Teilbild ist das eine Zacke der blaugrünen gestrichelten Linie nach unten. Im unteren Teilbild ist es eine dünne Spitze nach oben. Das sagt nichts über Steifheit. **Ein großer Quotient ist nur dann ein Hinweis, wenn er von einem großen $|\lambda_1|$ kommt.** Groß heißt: Die Stabilität verlangt ein viel kleineres $h$ als die Genauigkeit. Bei $\mu=1$ bleibt $|\lambda_1|$ unter $3$, bei $\mu=100$ liegt es auf dem langsamen Ast bei rund $300$.

> **Einfach erklärt:** RK4 ist auf der negativen reellen Achse bis rund $-2{,}79$ stabil (Teilbild oben rechts in `aufgabe3_stabilitaetsgebiete.png`). Die Werte für $|\lambda_1|$ stehen im mittleren Teilbild von `aufgabe4_mu1.png` und `aufgabe4_mu100.png`. Bei $\mu=1$ ist $|\lambda_1|\le3$, also reicht $h\le2{,}79/3\approx0{,}93$. Das ist kaum eine Einschränkung. Bei $\mu=100$ ist $|\lambda_1|\approx300$, also muss $h\le2{,}79/300\approx0{,}0093$ sein. Für den Abschnitt der Länge $50$ sind das mindestens rund 5400 Schritte, als Zweierpotenz $N=8192$. Und das, obwohl sich $x$ dort nur langsam ändert.

Das Programm sagt für beide Abschnitte bei $\mu=100$ das kleinste stabile $N=2^k$ voraus. Dazu prüft es, ob alle $h\lambda_i$ mit $\mathrm{Re}\,\lambda_i<0$ im Stabilitätsgebiet liegen. Eigenwerte mit $\mathrm{Re}\,\lambda_i\ge0$ zählen nicht, denn dort wächst auch die exakte Lösung. Dann sucht es das kleinste $N$ mit $\max_i|x_i-x(t_i)|<10^{-3}$. Zu dieser Tabelle gibt es kein Diagramm. Die Werte stammen aus der Konsolenausgabe von `main.py`:

| Abschnitt | RK4 stabil ab | RK4 genau ab | Gauß stabil ab | Gauß genau ab |
|---|---|---|---|---|
| (i) langsam, $y_0=(2;\,0)$, $T=50$ | $N=8192$ | $N=8192$ (bei $4096$ Überlauf) | jedes $N$ | $N=64$ |
| (ii) Sprung, $y_0=(1;\,-0{,}222)$, $T=0{,}4$ | $N=64$ | $N=128$ | jedes $N$ | $N=128$ |

**Im langsamen Abschnitt (i) lohnt sich das implizite Verfahren.** Gauß braucht 128-mal weniger Schritte als RK4, weil nur RK4 von der Stabilität ausgebremst wird. Dabei ist $N=64$ gar nicht durch die Genauigkeit begrenzt. Es ist das kleinste $N$ mit $h\le1$. Der Fehler liegt dort schon bei rund $2{,}1\cdot10^{-5}$, also rund 50-mal unter der Toleranz. Im Sprung (ii) brauchen beide gleich viele Schritte. Dort ändert sich $x$ selbst schnell, also begrenzt die Genauigkeit $h$. Das Problem ist dort nicht steif, und der billigere explizite Schritt gewinnt.

Im Sprung zeigt sich noch eine zweite Grenze des impliziten Verfahrens. In jedem Schritt muss das Newton-Verfahren die Stufen bestimmen. Es tastet sich von einem Startwert aus schrittweise an die Lösung heran. Bei $N=1$, $2$, $4$ und $16$ kommt es im Sprung nicht an. Das Programm meldet das in der Konsolenausgabe und wertet den Lauf als ungültig. Ausgerechnet bei $N=8$ klappt es, aber der Fehler ist dort noch zu groß. A-stabil heißt also nicht, dass jedes große $h$ funktioniert: Auch der Gleichungslöser muss mitkommen.

## Diagramme lesen

### `aufgabe3_stabilitaetsgebiete.png` – Aufgabe 3, Teil 1

![Gemessene Stabilitätsgebiete der sechs Verfahren mit den gewählten Punkten z = -2,5 und z = -5](aufgabe3_stabilitaetsgebiete.png)

In jedem der sechs Teilbilder ist farbig $|R(z)|<1$, die Linie ist der Rand $|R(z)|=1$, weiß ist instabil. Die expliziten Gebiete in der oberen Reihe sind kleine Inseln links von null: der Euler-Kreis um $-1$, das Oval von Heun bis $-2$ und RK4 bis rund $-2{,}79$. In der unteren Reihe ist bei implizitem Euler nur der Kreis um $+1$ weiß, bei Crank-Nicolson und Gauß die rechte Halbebene. Die grauen Kreuze sind $z=-2{,}5$ und $z=-5$. Von den expliziten Verfahren enthält nur RK4 den Punkt $z=-2{,}5$. Den Punkt $z=-5$ enthalten nur die impliziten Verfahren.

### `aufgabe3_instabilitaet.png` – Versuch Instabilität

![Fehler über der Zeit: Euler wächst gerade nach oben, RK4 bleibt klein](aufgabe3_instabilitaet.png)

Aufgetragen ist der Fehler $|y_j-\cos t_j|$ über der Zeit, mit $\lambda=-10$ und $h=0{,}25$. Auf der logarithmischen Achse wird Wachstum um den Faktor $1{,}5$ pro Schritt zur Geraden. Die graue gestrichelte Linie ist die Vorhersage. Sie hat dieselbe Steigung wie der Euler-Fehler (lila Dreiecke), der bis $t=10$ auf rund $1{,}4\cdot10^{5}$ steigt. RK4 (rosa Sterne) bleibt mit gleichem $h$ unter rund $0{,}03$.

### `aufgabe3_instabilitaet_vorzeichen.png` – Versuch Instabilität mit Vorzeichen

![Fehler mit Vorzeichen: Euler springt immer weiter zwischen plus und minus hin und her, RK4 bleibt nahe null](aufgabe3_instabilitaet_vorzeichen.png)

Das ist derselbe Versuch wie oben, aber aufgetragen ist der Fehler $y_j-\cos t_j$ selbst, nicht sein Betrag. Die Achse ist zwischen $-0{,}1$ und $0{,}1$ linear, außerhalb logarithmisch. So passen der kleine RK4-Fehler und der riesige Euler-Fehler in ein Bild.

Jetzt sieht man, was der Betrag versteckt: Der Euler-Fehler (lila Dreiecke) wechselt in jedem Schritt das Vorzeichen. Der Grund ist $R(z)=1+z=1-2{,}5=-1{,}5$. Der Faktor ist negativ. Jeder Schritt dreht also das Vorzeichen um und macht den Fehler $1{,}5$-mal so groß. Die graue gestrichelte Vorhersage $e_1\cdot R(z)^{j-1}$ zackt genauso und liegt fast genau auf den Dreiecken. Am Ende bei $t=10$ ist der Euler-Fehler rund $-1{,}4\cdot10^{5}$.

> **Einfach erklärt:** Ein Fehler von $0{,}1$ wird mit $-1{,}5$ multipliziert. Daraus wird $-0{,}15$, dann $+0{,}225$, dann $-0{,}3375$. Das Vorzeichen kippt jedes Mal, die Größe wächst jedes Mal. Wie eine Schaukel, die bei jedem Ausschlag einen Stoß bekommt: Sie pendelt hin und her und schwingt immer weiter aus. Das Bild mit dem Betrag zeigt nur die wachsende Weite, dieses Bild zeigt auch das Hin und Her.

RK4 (rosa Sterne) hat dagegen $R(z)\approx0{,}65$, also positiv und kleiner als $1$. Sein Fehler zackt nicht. Er bleibt zwischen rund $-0{,}025$ und $+0{,}025$ und ändert sich nur langsam.

### `aufgabe3_steifheit.png` – Versuch Steifheit

![Steifheit: drei explizite Fehler explodieren, drei implizite bleiben klein](aufgabe3_steifheit.png)

Aufgetragen ist wieder der Fehler über der Zeit, jetzt mit $\lambda=-100$ und $h=0{,}05$ für alle sechs Verfahren. Die drei expliziten Kurven (durchgezogen: lila Euler, braun Heun, rosa RK4) verlassen das Bild nach kurzer Zeit nach oben. Die impliziten (gestrichelt: olivgrün Euler implizit, türkis Crank-Nicolson, dunkelblau Gauß) bleiben über die ganze Zeit unter $10^{-3}$. Die kurzen Zacken nach unten sind Stellen, an denen der Fehler gerade sein Vorzeichen wechselt.

### `aufgabe3_genauigkeit.png` – Versuch Genauigkeit

![Maximaler Fehler des expliziten Euler-Verfahrens über |λ| bleibt unter T h/2](aufgabe3_genauigkeit.png)

Hier ist nicht die Zeit aufgetragen, sondern $|\lambda|$. Jedes lila Dreieck ist ein kompletter Lauf: 1000 Schritte mit $h=0{,}01$ von $t=0$ bis $t=10$. Davon ist nur der größte Fehler eingetragen. Das Aufgabenblatt verlangt „jedes $\lambda$“ im stabilen Bereich. Deshalb sind es 60 Läufe von $|\lambda|=0{,}1$ bis zur Stabilitätsgrenze $200$. Die lila Linie verbindet nur die Punkte; dazwischen ist nichts gerechnet. Die graue gepunktete senkrechte Linie ist die Stabilitätsgrenze $|\lambda|=200$. Die graue gestrichelte waagrechte Linie oben ist die Schranke $Th/2=0{,}05$. Alle 60 Läufe liegen darunter, der größte bei rund $5{,}3\cdot10^{-3}$.

Die Kurve hat drei Abschnitte. Jeder folgt aus $e_{j+1}=R\,e_j+\tau_j$ mit $R=1+h\lambda$:

| Abschnitt | $\lvert\lambda\rvert$ | $R$ | gemessener Fehler | Grund |
|---|---|---|---|---|
| links flach | bis rund $0{,}4$ | fast $1$ | rund $5{,}3\cdot10^{-3}$ | Kaum Dämpfung. Die lokalen Fehler wechseln mit $\cos t$ das Vorzeichen und heben sich teilweise auf. |
| Mitte fallend | rund $1$ bis $100$ | $0$ bis $0{,}99$ | etwa $h/(2\lvert\lambda\rvert)$, z. B. $1{,}5\cdot10^{-4}$ bei $\lvert\lambda\rvert\approx33$ | Alte Fehler verblassen. Es bleiben etwa $\tau/(1-R)=\tau/(h\lvert\lambda\rvert)$ übrig. |
| rechts flach | rund $100$ bis $200$ | $-1$ bis $0$ | $5\cdot10^{-5}=h^2/2$ | Ab $R\le0$ bleibt nur der letzte lokale Fehler sichtbar. |

Ein großes $|\lambda|$ macht den Fehler also nicht größer, sondern kleiner, solange der Lauf stabil ist.

### `aufgabe4_mu100.png` – Van der Pol, $\mu=100$

![Van der Pol mit µ = 100: x, Eigenwerte und Steifheitsquotient über der Zeit](aufgabe4_mu100.png)

Im oberen Teilbild ($x(t)$, blau) sieht man zwei lange langsame Äste und die Sprünge bei rund $t=81$ und $t=162$. Im mittleren Teilbild startet $|\lambda_1|$ (magenta) auf jedem langsamen Ast bei rund $300$. $|\lambda_2|$ (blaugrün gestrichelt) liegt weit darunter. Im unteren Teilbild ist der Quotient (goldbraun) deshalb auf den langsamen Ästen groß, und zwar wegen $|\lambda_1|$.

### `aufgabe4_mu1.png` – Van der Pol, $\mu=1$

![Van der Pol mit µ = 1: weiche Schwingung, Quotient nur in kurzen Spitzen groß](aufgabe4_mu1.png)

Bei $\mu=1$ ist die Schwingung im oberen Teilbild weich. Im unteren Teilbild springt der Quotient nur kurz hoch, immer wenn $|\lambda_2|$ im mittleren Teilbild fast null wird. $|\lambda_1|$ bleibt dabei klein.

### `aufgabe4_mu10.png` – Van der Pol, $\mu=10$

![Van der Pol mit µ = 10: Zwischenstufe mit schon deutlichen Sprüngen](aufgabe4_mu10.png)

$\mu=10$ liegt dazwischen. Die Sprünge im oberen Teilbild werden steiler, $|\lambda_1|$ im mittleren Teilbild erreicht rund $31$.

## Kurz gesagt

- Ob ein Verfahren stabil rechnet, hängt nur von $z=h\lambda$ ab. Liegt $z$ außerhalb des Stabilitätsgebiets, wächst der Fehler mit jedem Schritt um den Faktor $|R(z)|$.
- Steif ist ein Problem, wenn die Stabilität und nicht die Genauigkeit die Schrittweite begrenzt. Dann gewinnen A-stabile implizite Verfahren wie Gauß deutlich.
- Ein großer Steifheitsquotient ist nur dann ein Warnsignal, wenn er von einem großen $|\lambda_\mathrm{max}|$ kommt und nicht von einem kleinen $|\lambda_\mathrm{min}|$.
