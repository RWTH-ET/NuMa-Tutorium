# Aufgaben 3–4 – Wann ist ein Problem steif?

Manche Vorgänge haben einen schnellen und einen langsamen Anteil, etwa ein Schwingkreis mit einem stark gedämpften Bauteil. Der schnelle Anteil ist oft längst abgeklungen. Trotzdem zwingt er explizite Verfahren zu winzigen Schritten. Solche Probleme heißen **steif**. Wir messen, welche Runge-Kutta-Verfahren damit zurechtkommen: an der Prothero-Robinson-Gleichung (Aufgabe 3) und am Van-der-Pol-Oszillator (Aufgabe 4).

## Die Idee

Ein **Runge-Kutta-Verfahren** geht in Schritten der Länge $h$ durch die Zeit. In jedem Schritt wertet es die Steigung $f$ an Zwischenstellen aus, den **Stufen** $k_i$:

$$
k_i=f\Big(t_j+c_ih,\;y_j+h\sum_{n=1}^{s}a_{in}k_n\Big),\qquad y_{j+1}=y_j+h\sum_{i=1}^{s}b_ik_i.
$$

Dabei stehen $a_{in}$, $b_i$ und $c_i$ im **Butcher-Tableau** des Verfahrens, $s$ ist die Zahl der Stufen. Hängt jede Stufe nur von früheren ab, ist das Verfahren **explizit** (Euler, Heun, RK4). Sonst ist es **implizit** (implizites Euler, Crank-Nicolson, Gauß). Dann muss in jedem Schritt ein Gleichungssystem gelöst werden. Das übernimmt hier das Newton-Verfahren.

Auf der **Testgleichung** $y'=\lambda y$ wird jeder Schritt zu einer Multiplikation:

$$
y_{j+1}=R(z)\,y_j,\qquad z=h\lambda.
$$

Dabei ist $R$ die **Stabilitätsfunktion** des Verfahrens. Das **Stabilitätsgebiet** ist die Menge aller $z$ mit $|R(z)|\le1$. Dort werden alte Fehler nicht verstärkt.

> **Einfach erklärt:** Jeder Schritt multipliziert einen alten Fehler mit $R(z)$. Bei $|R|=0{,}5$ wird aus $0{,}01$ nach zwei Schritten $0{,}0025$, der Fehler stirbt aus. Bei $|R|=1{,}5$ wird aus $0{,}01$ nach zehn Schritten schon $0{,}58$ und nach vierzig Schritten über 100.000. Das Verfahren ist dann **instabil**. Ob das passiert, hängt nur vom Produkt $z=h\lambda$ ab.

## Aufgabe 3 – Stabilitätsgebiete und Prothero-Robinson

Mit $y_0=1$ und $h=1$ liefert ein einziger Schritt direkt $y_1=R(\lambda)$. So messen wir $R$ auf einem Gitter über $[-5,3]\times[-4,4]\,\mathrm{i}$, ohne eine Formel zu kennen. Bei expliziten Verfahren ist $R$ ein Polynom, bei impliziten ein Bruch:

$$
R_\mathrm{Euler}(z)=1+z,\qquad R_\mathrm{impl.\,Euler}(z)=\frac{1}{1-z},\qquad R_\mathrm{CN}(z)=\frac{1+z/2}{1-z/2}.
$$

Dabei gehört die erste Formel zum expliziten Euler-Verfahren, die zweite zum impliziten und die dritte zu Crank-Nicolson. Ein Polynom wächst für große $|z|$ über alle Grenzen. Deshalb ist das Gebiet eines expliziten Verfahrens beschränkt. Ein Bruch wie $1/(1-z)$ bleibt dagegen in der ganzen linken Halbebene höchstens $1$. Solche Verfahren heißen **A-stabil**.

| Verfahren | Rand auf der negativen reellen Achse | größtes $\lvert R(z)\rvert$ bei $\mathrm{Re}\,z<0$ im Fenster |
|---|---|---|
| Euler explizit | $-2$ | rund $5{,}7$ |
| Heun | $-2$ | rund $16$ |
| RK4 | rund $-2{,}79$ | rund $44$ |
| Euler implizit | jenseits von $-5$ | rund $0{,}94$ |
| Crank-Nicolson | jenseits von $-5$ | rund $0{,}99$ |
| Gauß | jenseits von $-5$ | rund $0{,}96$ |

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
| Genauigkeit | Euler explizit | $-1$ bis $-200$ | $0{,}01$ | $-0{,}01$ bis $-2$ | $\le1$ | stabil | höchstens $3{,}6\cdot10^{-3}$ |

Jede Vorhersage trifft ein. **Für steife Probleme eignen sich die impliziten Verfahren:** Ihr Stabilitätsgebiet enthält die ganze linke Halbebene. Dort begrenzt nur die Genauigkeit die Schrittweite, nicht die Stabilität.

> **Einfach erklärt:** Steifheit ist wie eine Dusche, die sehr schnell auf den Regler reagiert. Ist das Wasser zu heiß, drehst du kräftig Richtung kalt. Drehst du zu weit, wird es kälter, als es vorher heiß war. Dann drehst du noch weiter zurück, und alles schaukelt sich auf. Genau das macht das explizite Euler-Verfahren bei $z<-2$: $R=1+z$ ist negativ und betragsmäßig größer als $1$. Ein implizites Verfahren schaut, wo das Wasser *nach* dem Drehen landet. Deshalb schaukelt es sich nicht auf. Der Vergleich hinkt nur darin, dass ein Mensch irgendwann vorsichtiger dreht.

## Aufgabe 4 – Der Van-der-Pol-Oszillator

Der Oszillator $x''-\mu(1-x^2)\,x'+x=0$ wird mit $v=x'$ zum System:

$$
f_\mu(y)=\begin{pmatrix}v\\ \mu(1-x^2)\,v-x\end{pmatrix},\qquad
J_{f_\mu}(y)=\begin{pmatrix}0&1\\ -2\mu xv-1&\mu(1-x^2)\end{pmatrix},\qquad y(0)=\begin{pmatrix}2\\0\end{pmatrix}.
$$

Dabei ist $x$ die Auslenkung, $v$ die Geschwindigkeit und $J_{f_\mu}$ die **Jacobi-Matrix**, also die Ableitung von $f_\mu$ nach $y$. Kleine Abweichungen $w$ von der Lösung gehorchen ungefähr $w'=J_{f_\mu}w$. Die Eigenwerte $\lambda_1,\lambda_2$ von $J_{f_\mu}$ übernehmen also die Rolle von $\lambda$, aber nur an der Stelle, an der die Lösung gerade ist. Der **Steifheitsquotient** $|\lambda_1|/|\lambda_2|$ mit $|\lambda_1|\ge|\lambda_2|$ vergleicht die schnellste mit der langsamsten Zeitskala.

| $\mu$ | größtes $\lvert\lambda_1\rvert$ | Median des Quotienten | größter Quotient | $\lvert\lambda_1\rvert$ dort | $\lvert\lambda_2\rvert$ dort |
|---|---|---|---|---|---|
| $1$ | rund $3{,}0$ | rund $2{,}2$ | rund $4{,}7\cdot10^{4}$ | rund $2{,}9$ | rund $6\cdot10^{-5}$ |
| $10$ | rund $31$ | rund $190$ | rund $5{,}5\cdot10^{4}$ | rund $31$ | rund $6\cdot10^{-4}$ |
| $100$ | rund $300$ | rund $2\cdot10^{4}$ | rund $9\cdot10^{5}$ | rund $300$ | rund $3\cdot10^{-4}$ |

Der größte Quotient ist bei allen drei $\mu$ riesig. Er entsteht jedes Mal, weil $|\lambda_2|$ kurz durch null läuft. Das sagt nichts über Steifheit. **Ein großer Quotient ist nur dann ein Hinweis, wenn er von einem großen $|\lambda_1|$ kommt.** Groß heißt: Die Stabilität verlangt ein viel kleineres $h$ als die Genauigkeit. Bei $\mu=1$ bleibt $|\lambda_1|$ unter $3$, bei $\mu=100$ liegt es auf dem langsamen Ast bei rund $300$.

> **Einfach erklärt:** RK4 ist auf der negativen reellen Achse bis rund $-2{,}79$ stabil. Bei $\mu=1$ ist $|\lambda_1|\le3$, also reicht $h\le2{,}79/3\approx0{,}93$. Das ist kaum eine Einschränkung. Bei $\mu=100$ ist $|\lambda_1|\approx300$, also muss $h\le2{,}79/300\approx0{,}0093$ sein. Für den Abschnitt der Länge $50$ sind das mindestens rund 5400 Schritte, als Zweierpotenz $N=8192$. Und das, obwohl sich $x$ dort nur langsam ändert.

Das Programm sagt für beide Abschnitte bei $\mu=100$ das kleinste stabile $N=2^k$ voraus. Dazu prüft es, ob alle $h\lambda_i$ mit $\mathrm{Re}\,\lambda_i<0$ im Stabilitätsgebiet liegen. Eigenwerte mit $\mathrm{Re}\,\lambda_i\ge0$ zählen nicht, denn dort wächst auch die exakte Lösung. Dann sucht es das kleinste $N$ mit $\max_i|x_i-x(t_i)|<10^{-3}$:

| Abschnitt | RK4 stabil ab | RK4 genau ab | Gauß stabil ab | Gauß genau ab |
|---|---|---|---|---|
| (i) langsam, $y_0=(2;\,0)$, $T=50$ | $N=8192$ | $N=8192$ (bei $4096$ Überlauf) | jedes $N$ | $N=64$ |
| (ii) Sprung, $y_0=(1;\,-0{,}222)$, $T=0{,}4$ | $N=64$ | $N=128$ | jedes $N$ | $N=128$ |

**Im langsamen Abschnitt (i) lohnt sich das implizite Verfahren.** Gauß braucht 128-mal weniger Schritte als RK4, weil nur RK4 von der Stabilität ausgebremst wird. Dabei ist $N=64$ gar nicht durch die Genauigkeit begrenzt. Es ist das kleinste $N$ mit $h\le1$. Der Fehler liegt dort schon bei rund $2{,}1\cdot10^{-5}$, also rund 50-mal unter der Toleranz. Im Sprung (ii) brauchen beide gleich viele Schritte. Dort ändert sich $x$ selbst schnell, also begrenzt die Genauigkeit $h$. Das Problem ist dort nicht steif, und der billigere explizite Schritt gewinnt.

Im Sprung zeigt sich noch eine zweite Grenze des impliziten Verfahrens. In jedem Schritt muss das Newton-Verfahren die Stufen bestimmen. Es tastet sich von einem Startwert aus schrittweise an die Lösung heran. Bei $N=1$, $2$, $4$ und $16$ kommt es im Sprung nicht an. Das Programm meldet das und wertet den Lauf als ungültig. Ausgerechnet bei $N=8$ klappt es, aber der Fehler ist dort noch zu groß. A-stabil heißt also nicht, dass jedes große $h$ funktioniert: Auch der Gleichungslöser muss mitkommen.

## Diagramme lesen

![Gemessene Stabilitätsgebiete der sechs Verfahren mit den gewählten Punkten z = -2,5 und z = -5](aufgabe3_stabilitaetsgebiete.png)

Die expliziten Gebiete oben sind kleine Inseln links von null. Die impliziten Gebiete unten füllen die ganze linke Hälfte. Die grauen Kreuze sind $z=-2{,}5$ und $z=-5$: Nur RK4 enthält den ersten Punkt, nur die impliziten Verfahren enthalten beide.

![Fehler über der Zeit: Euler wächst gerade nach oben, RK4 bleibt klein](aufgabe3_instabilitaet.png)

Auf der logarithmischen Achse wird Wachstum um den Faktor $1{,}5$ pro Schritt zur Geraden. Die graue Vorhersage hat dieselbe Steigung wie der Euler-Fehler, der bis $t=10$ auf rund $1{,}4\cdot10^{5}$ steigt. RK4 bleibt mit gleichem $h$ unter rund $0{,}03$.

![Steifheit: drei explizite Fehler explodieren, drei implizite bleiben klein](aufgabe3_steifheit.png)

Die drei expliziten Kurven verlassen das Bild nach kurzer Zeit nach oben. Die impliziten bleiben über die ganze Zeit unter $10^{-3}$. Die kurzen Zacken nach unten sind Stellen, an denen der Fehler gerade sein Vorzeichen wechselt.

![Maximaler Fehler des expliziten Euler-Verfahrens über |λ| bleibt unter T h/2](aufgabe3_genauigkeit.png)

Für jedes $\lambda$ bis zur Stabilitätsgrenze $|\lambda|=200$ liegt der Fehler weit unter $Th/2=0{,}05$. Er sinkt sogar mit $|\lambda|$, weil ein großes $|\lambda|$ alte Fehler stärker dämpft.

![Van der Pol mit µ = 100: x, Eigenwerte und Steifheitsquotient über der Zeit](aufgabe4_mu100.png)

Oben sieht man zwei lange langsame Äste und die Sprünge bei rund $t=81$ und $t=162$. In der Mitte startet $|\lambda_1|$ auf jedem langsamen Ast bei rund $300$, $|\lambda_2|$ liegt weit darunter. Unten ist der Quotient deshalb auf den langsamen Ästen groß, und zwar wegen $|\lambda_1|$.

![Van der Pol mit µ = 1: weiche Schwingung, Quotient nur in kurzen Spitzen groß](aufgabe4_mu1.png)

Bei $\mu=1$ ist die Schwingung weich. Der Quotient springt nur kurz hoch, immer wenn $|\lambda_2|$ fast null wird. $|\lambda_1|$ bleibt dabei klein.

![Van der Pol mit µ = 10: Zwischenstufe mit schon deutlichen Sprüngen](aufgabe4_mu10.png)

$\mu=10$ liegt dazwischen. Die Sprünge werden steiler, $|\lambda_1|$ erreicht rund $31$.

## Kurz gesagt

- Ob ein Verfahren stabil rechnet, hängt nur von $z=h\lambda$ ab. Liegt $z$ außerhalb des Stabilitätsgebiets, wächst der Fehler mit jedem Schritt um den Faktor $|R(z)|$.
- Steif ist ein Problem, wenn die Stabilität und nicht die Genauigkeit die Schrittweite begrenzt. Dann gewinnen A-stabile implizite Verfahren wie Gauß deutlich.
- Ein großer Steifheitsquotient ist nur dann ein Warnsignal, wenn er von einem großen $|\lambda_\mathrm{max}|$ kommt und nicht von einem kleinen $|\lambda_\mathrm{min}|$.
