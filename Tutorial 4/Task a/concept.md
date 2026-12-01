# Aufgaben A-1 bis A-3 – Vom Anfangswertproblem zum Runge-Kutta-Verfahren

Viele Vorgänge in der Technik beschreibt eine **Differentialgleichung**: eine Gleichung, die sagt, wie schnell sich eine Größe ändert. Ein Schwingkreis, ein Motor oder ein Ladevorgang gehören dazu. Löser im Computer verstehen aber nur eine Form: $z'=F(t,z)$ mit einem Startwert. Diese drei Aufgaben zeigen, wie man ein Problem in diese Form bringt (A-1, A-2) und wie man ein gutes Lösungsverfahren baut (A-3).

## Die Idee

Ein **Anfangswertproblem** besteht aus einer Änderungsregel $y'=f(t,y)$ und einem Startwert $y(0)$. Ein **Einschrittverfahren** läuft damit in kleinen Schritten der Länge $h$ durch die Zeit. Ein **Runge-Kutta-Verfahren** schaut dabei innerhalb eines Schritts an mehreren Stellen nach der Steigung und mittelt sie geschickt.

> **Einfach erklärt:** Du fährst Auto und kennst nur deinen Startort und den Tacho. Das **Euler-Verfahren** schaut einmal auf den Tacho und fährt dann blind eine Minute geradeaus. Ein Runge-Kutta-Verfahren schaut am Anfang, in der Mitte und am Ende der Minute auf den Tacho. Daraus bildet es eine gute mittlere Geschwindigkeit. So landet es viel genauer am richtigen Ort.

## A-1 – Aus dritter Ordnung werden drei Gleichungen erster Ordnung

Die Gleichung $y'''-3y''+2y'-y=\sin(t)$ enthält die dritte Ableitung. Der Trick: Wir geben jeder Ableitung einen eigenen Namen.

$$
z_0=y,\qquad z_1=y',\qquad z_2=y''.
$$

Jede neue Größe ist die Ableitung der vorigen. Nur die letzte liefert die Gleichung selbst:

$$
\begin{pmatrix}z_0\\ z_1\\ z_2\end{pmatrix}'=
\begin{pmatrix}z_1\\ z_2\\ \sin(t)+z_0-2z_1+3z_2\end{pmatrix},
\qquad
\begin{pmatrix}z_0(0)\\ z_1(0)\\ z_2(0)\end{pmatrix}=
\begin{pmatrix}2\\ 0\\ 1\end{pmatrix}.
$$

Dabei ist die dritte Zeile die nach $y'''$ umgestellte Ausgangsgleichung. Die Startwerte sind $y(0)=2$, $y'(0)=0$ und $y''(0)=1$.

## A-2 – Aus der Integralgleichung wird ein Anfangswertproblem

Gegeben ist $y(t)=2+\int_0^t s^2\sin(y(s))\,\mathrm{d}s$. Zwei Schritte reichen:

1. **Ableiten:** Nach dem Hauptsatz der Analysis ist die Ableitung des Integrals der Integrand an der Stelle $t$.
2. **Startwert:** Bei $t=0$ ist das Integral leer, also null.

$$
y'(t)=t^2\sin(y(t)),\qquad y(0)=2.
$$

Diese Gleichung lässt sich sogar exakt lösen, durch **Trennung der Variablen** (alle $y$ auf eine Seite, alle $t$ auf die andere):

$$
y(t)=2\arctan\!\left(\tan(1)\,e^{t^3/3}\right).
$$

Dabei ist $\tan(1)$ so gewählt, dass $y(0)=2$ gilt. Für große $t$ läuft $y$ gegen $\pi$, denn dort ist $\sin(y)=0$ und nichts ändert sich mehr.

## A-3 – Ein Runge-Kutta-Verfahren aus der Simpson-Regel

Ein Schritt muss $\int f\,\mathrm{d}t$ über das Intervall annähern. Dafür nimmt man eine **Quadraturformel**, also eine gewichtete Summe von Funktionswerten. Die **Simpson-Regel** liefert direkt die Knoten $c$ und Gewichte $b$:

$$
c=\left(0,\tfrac12,1\right),\qquad b=\left(\tfrac16,\tfrac46,\tfrac16\right).
$$

**Explizit** heißt: Jede Stufe nutzt nur Stufen davor. Die Matrix $A$ hat also nur unter der Diagonalen Einträge $a_{21}$, $a_{31}$, $a_{32}$. Für **Konsistenzordnung 3** (der Fehler pro Schritt schrumpft wie $h^4$) müssen gelten:

$$
\sum_i b_i=1,\quad \sum_i b_ic_i=\tfrac12,\quad \sum_i b_ic_i^2=\tfrac13,\quad \sum_{i,j} b_ia_{ij}c_j=\tfrac16,\quad c_i=\sum_j a_{ij}.
$$

Die ersten drei erfüllt Simpson schon. Die letzte Summe hat nur einen Summanden ungleich null, nämlich $b_3a_{32}c_2$.

> **Einfach erklärt:** $\tfrac16\cdot a_{32}\cdot\tfrac12=\tfrac16$ ergibt $a_{32}=2$. Die Zeilensumme in Zeile 3 muss $c_3=1$ sein, also $a_{31}=1-2=-1$. Zeile 2 muss $c_2=\tfrac12$ ergeben, also $a_{21}=\tfrac12$. Bei jedem Schritt gab es genau eine Möglichkeit. Deshalb ist das Verfahren eindeutig.

| $c$ | $A$ | | |
|---|---|---|---|
| $0$ | | | |
| $\tfrac12$ | $\tfrac12$ | | |
| $1$ | $-1$ | $2$ | |
| | $\tfrac16$ | $\tfrac46$ | $\tfrac16$ |

Das Programm rechnet diese Bedingungen mit exakten Brüchen nach. Alle vier stimmen.

## Diagramme lesen

![Die drei Komponenten y, y' und y'' wachsen auf [0, 2] stark an](a1_system.png)

Das neue Verfahren löst das System aus A-1 mit $h=0{,}1$. Bei $t=2$ ist $y$ rund $44{,}7$, $y''$ schon rund $265$. Die Lösung wächst sehr schnell. Mit halber Schrittweite ändert sich das Ergebnis bei $t=2$ nur um rund $0{,}47$, also unter einem Prozent.

![Numerische und exakte Lösung von A-2 liegen fast aufeinander](a2_integralgleichung.png)

Schon mit nur zehn Schritten ($h=0{,}2$) liegen die roten Punkte auf der exakten Kurve. Bei $t=2$ ist der Fehler ungefähr $0{,}0019$. Man sieht auch, wie $y$ sich dem Grenzwert $\pi$ nähert.

![Fehler über der Schrittweite: RK3 fällt mit Steigung 3, Euler mit Steigung 1](a3_konvergenz.png)

Beide Achsen sind logarithmisch. Dann wird $\text{Fehler}\sim h^p$ zu einer Geraden mit Steigung $p$. Halbieren wir $h$, fällt der RK3-Fehler auf ein Achtel: Die gemessene Ordnung geht von rund $3{,}3$ auf $3{,}01$. Beim Euler-Verfahren halbiert sich der Fehler nur, Ordnung rund $1{,}01$. Bei $h\approx0{,}003$ ist der RK3-Fehler rund $5\cdot10^{-9}$, der Euler-Fehler rund $3\cdot10^{-4}$.

## Kurz gesagt

- Jede Gleichung höherer Ordnung wird zu einem System erster Ordnung: Jede Ableitung bekommt einen eigenen Namen.
- Eine Integralgleichung wird durch Ableiten zur Differentialgleichung, der Startwert steht beim leeren Integral.
- Die Simpson-Regel legt $b$ und $c$ fest, die Ordnungsbedingungen dann eindeutig $A$. Das Ergebnis hat im Experiment wirklich Ordnung 3.
