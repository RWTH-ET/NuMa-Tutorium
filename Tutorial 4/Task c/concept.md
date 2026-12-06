# Aufgabe 5 – Welches Verfahren ist am schnellsten genau genug?

Ein Simulator soll nicht nur richtig rechnen, sondern auch schnell. Wir vergleichen deshalb die sechs Runge-Kutta-Verfahren aus Teil A in einem Wettrennen. Jedes Verfahren muss eine feste Genauigkeit erreichen, und dann zählt nur die Laufzeit. Gewählt ist **Fall D**: die Prothero-Robinson-Gleichung mit $\lambda=-10^4$, Startwert $1$, $T=10$ und Toleranz $10^{-8}$. Der Fall ist steif, und trotzdem schaffen alle sechs Verfahren die Toleranz in wenigen Sekunden.

## Die Idee

Die **Prothero-Robinson-Gleichung** zieht jede Lösung sehr stark zur Kurve $\cos t$ hin:

$$
y'=\lambda\,(y-\cos t)-\sin t,\qquad y(0)=1,\qquad y(t)=\cos t.
$$

Dabei bestimmt $\lambda$, wie stark der Zug ist. Mit $y(0)=1$ liegt die Lösung schon auf der Kurve, sie ist einfach $\cos t$. Trotzdem ist das Problem **steif**: Bei expliziten Verfahren begrenzt die Stabilität die Schrittweite, nicht die Genauigkeit.

> **Einfach erklärt:** Ein Wagen fährt eine kurvige Straße entlang. Eine sehr straffe Feder zieht ihn zur Straßenmitte. Ein explizites Verfahren lenkt nur am Anfang jedes Schritts. Bei straffer Feder lenkt es zu stark und schießt über die Mitte hinaus, jedes Mal weiter. Ein implizites Verfahren lenkt mit Blick auf das Ende des Schritts und bleibt in der Mitte. Der Vergleich hinkt nur darin, dass das implizite Verfahren dafür in jedem Schritt eine Gleichung lösen muss.

Das Wettrennen läuft für jedes Verfahren gleich ab:

```mermaid
flowchart LR
    A[N = 10, also h = 1] --> B{"Fehler < 1e-8?"}
    B -- nein --> C[N verdoppeln] --> B
    B -- ja --> D[Bisektion: kleinstes N] --> E[Laufzeit messen, bester von 5 Läufen]
```

Beide Diagramme zeigen dieses Rennen. Jeder kleine Punkt einer Kurve ist ein Verdopplungsschritt $N=10,20,40,\ldots$. In `aufgabe5_fehler_ueber_h.png` steht er über der Schrittweite $h$, in `aufgabe5_aufwand.png` über der Laufzeit. Das Ergebnis der Bisektion ist nur in `aufgabe5_aufwand.png` eingezeichnet, als großer Marker mit schwarzem Rand.

Der **Fehler** ist das Maximum von $|y_j-\cos t_j|$ über alle Gitterpunkte. Er ist in beiden Diagrammen auf der senkrechten Achse aufgetragen. Weniger Schritte heißt bei jedem Verfahren weniger Laufzeit. Also suchen wir das kleinste $N$.

## Vorhersage: Wie klein muss $h$ sein?

Ein Schritt für $y'=\lambda y$ multipliziert den alten Fehler mit der **Stabilitätsfunktion** $R(h\lambda)$. Ist $|R|>1$, wächst jeder Fehler mit jedem Schritt. Für das explizite Euler-Verfahren gilt $R(z)=1+z$, also

$$
|1+h\lambda|\le 1\quad\Longleftrightarrow\quad h\le\frac{2}{|\lambda|}=2\cdot10^{-4}.
$$

Dabei ist $z=h\lambda$. In `aufgabe5_fehler_ueber_h.png` ist diese Grenze die graue gestrichelte senkrechte Linie bei $h=2\cdot10^{-4}$. Das Programm misst die Grenze für alle expliziten Verfahren und gibt sie in der Konsole aus: Euler und Heun vertragen $|h\lambda|\le2$, also mindestens $50.000$ Schritte. RK4 verträgt $|h\lambda|\le2{,}785$, also mindestens $35.907$ Schritte. Diese Grenze ist im selben Bild die graue gepunktete Linie bei $h\approx2{,}8\cdot10^{-4}$. Die drei impliziten Verfahren sind **A-stabil**: $|R(z)|\le1$ für alle $z$ mit negativem Realteil. Für sie gibt es keine solche Grenze.

## Wie genau sind die Verfahren im steifen Bereich?

Sobald ein Verfahren stabil ist, dämpft es alte Fehler sehr stark. Übrig bleibt ungefähr der Fehler eines einzelnen Schritts, geteilt durch $|h\lambda|$. Dieser **lokale Fehler** hängt nur von $\cos t$ ab, nicht von $\lambda$:

$$
e_\mathrm{Euler\,impl.}\approx\frac{h^2/2}{h|\lambda|}=\frac{h}{2|\lambda|},\qquad
e_\mathrm{CN}\approx\frac{h^3/12}{h|\lambda|}=\frac{h^2}{12|\lambda|}.
$$

Dabei ist $h^2/2$ der lokale Fehler des Euler-Schritts und $h^3/12$ der der Trapezregel. Beim expliziten Euler-Verfahren ist der allererste Schritt am schlimmsten. Dort ist der Fehler $h^2/2$, weil noch nichts gedämpft wurde. Die Formeln treffen die Messung genau. Zu jedem gemessenen $N$ gehört der große Marker der jeweiligen Kurve in `aufgabe5_aufwand.png`:

| Verfahren | Bedingung für $10^{-8}$ | gemessenes kleinstes $N$ |
|---|---|---|
| Euler explizit | $h^2/2\le10^{-8}$, also $h\le1{,}414\cdot10^{-4}$ | $70.711$ |
| Euler implizit | $h/(2\lvert\lambda\rvert)\le10^{-8}$, also $h\le2\cdot10^{-4}$ | $50.000$ |
| Crank-Nicolson | $h^2/(12\lvert\lambda\rvert)\le10^{-8}$, also $h\le0{,}0346$ | $289$ |

Das Gauß-Verfahren hat eigentlich Ordnung 4. Bei großem $|h\lambda|$ gilt aber $R(z)\to1$: Alte Fehler werden kaum gedämpft und summieren sich. Das sieht man an der dunkelblauen Kurve in `aufgabe5_fehler_ueber_h.png` (siehe „Diagramme lesen“). Bei Crank-Nicolson gilt $R(z)\to-1$. Dort wechselt der alte Fehler jeden Schritt sein Vorzeichen und hebt sich weitgehend auf.

## Die Rangliste

Die Rangliste stammt aus der Konsolenausgabe. In `aufgabe5_aufwand.png` ist jede Zeile ein großer Marker: Seine Lage nach rechts ist die Laufzeit, die Höhe der Fehler.

| Platz | Verfahren | $N$ | $h$ | Laufzeit |
|---|---|---|---|---|
| 1 | Crank-Nicolson | $289$ | $0{,}0346$ | $11{,}2\,\mathrm{ms}$ |
| 2 | Euler explizit | $70.711$ | $1{,}41\cdot10^{-4}$ | $36{,}2\,\mathrm{ms}$ |
| 3 | Heun | $80.902$ | $1{,}24\cdot10^{-4}$ | $62{,}8\,\mathrm{ms}$ |
| 4 | RK4 | $44.984$ | $2{,}22\cdot10^{-4}$ | $64{,}9\,\mathrm{ms}$ |
| 5 | Gauß | $2.194$ | $4{,}56\cdot10^{-3}$ | $87{,}5\,\mathrm{ms}$ |
| 6 | Euler implizit | $50.000$ | $2\cdot10^{-4}$ | $1598\,\mathrm{ms}$ |

Die **Top 3** sind also Crank-Nicolson, Euler explizit und Heun. Heun und RK4 liegen aber praktisch gleichauf, rund $2\,\mathrm{ms}$ auseinander. Welches von beiden Platz 3 bekommt, entscheidet der Zufall der Zeitmessung. Laufzeiten hängen außerdem vom Rechner ab. Die Schrittzahlen $N$ und die Fehler sind dagegen auf jedem Rechner gleich.

> **Einfach erklärt:** Warum schlägt das einfache Euler-Verfahren RK4? Wir zählen, wie oft die rechte Seite $f$ ausgewertet wird. Euler: $70.711$ Schritte mal $1$ Stufe, also rund $71.000$ Auswertungen. RK4: $44.984$ Schritte mal $4$ Stufen, also rund $180.000$. Heun: $80.902$ mal $2$, also rund $162.000$. Die Stabilität erzwingt bei allen fast dasselbe $h$, deshalb gewinnt das Verfahren mit der wenigsten Arbeit pro Schritt. Die Zahl der Auswertungen steht in keinem Diagramm. In `aufgabe5_aufwand.png` sieht man nur ihre Folge: Der lila Marker von Euler liegt links von den Markern von Heun und RK4.

Ein impliziter Schritt ist teuer. Das Programm löst pro Schritt ein kleines Gleichungssystem mit dem Newton-Verfahren. Beim impliziten Euler-Verfahren kostet ein Schritt so rund $32\,\mu\mathrm{s}$, beim expliziten rund $0{,}5\,\mu\mathrm{s}$. Das ist jeweils die Laufzeit aus der Rangliste geteilt durch $N$. Implizit lohnt sich also nur, wenn es viel größere Schritte erlaubt. Crank-Nicolson schafft das: $289$ statt $70.711$ Schritte.

## Diagramme lesen

### `aufgabe5_fehler_ueber_h.png` – Fehler über der Schrittweite

![Maximaler Fehler über der Schrittweite für alle sechs Verfahren](aufgabe5_fehler_ueber_h.png)

Große $h$ liegen rechts, kleine links. Die schwarze gestrichelte waagrechte Linie ist die Toleranz $10^{-8}$. Die expliziten Verfahren (durchgezogen: lila Euler, braun Heun, rosa RK4) explodieren, solange $h$ über ihrer Stabilitätsgrenze liegt. Ihre Fehler liegen dann über dem oberen Bildrand, man sieht nur die steilen Linien ganz links. Darauf weist auch der graue Text oben im Bild hin. Die graue gestrichelte senkrechte Linie zeigt die Grenze von Euler und Heun, die graue gepunktete die von RK4. Die Legende unter dem Bild ordnet die Kurven in drei Spalten: explizite Verfahren, implizite Verfahren, Referenzlinien. Bei $h=1$ ist der Fehler von Euler rund $4{,}6\cdot10^{35}$. Erst bei $h\approx1{,}2\cdot10^{-4}$ fallen sie unter die Toleranz. Die impliziten Verfahren (gestrichelt: olivgrün Euler implizit, türkis Crank-Nicolson, dunkelblau Gauß) sind bei jedem $h$ stabil. Euler implizit und Crank-Nicolson fallen mit Steigung 1 bzw. 2. Gauß fällt bei großem $h$ nur etwa wie $h^2$: von $0{,}057$ bei $h=1$ auf $0{,}014$ bei $h=0{,}5$. Erst bei kleinem $h$ zeigt es Ordnung 4: von $1{,}35\cdot10^{-6}$ auf $8{,}6\cdot10^{-8}$, ein Faktor rund 16 pro Halbierung.

### `aufgabe5_aufwand.png` – Fehler über der Laufzeit

![Fehler über der Laufzeit, die gewählten Schrittweiten sind groß markiert](aufgabe5_aufwand.png)

Hier steht die Laufzeit nach rechts, also ist links schnell. Es zählt, wer zuerst die schwarze Linie erreicht. Die großen Marker mit schwarzem Rand sind die gewählten Schrittzahlen aus der Rangliste, so steht es auch in der Legende. Der braune Marker von Heun und der rosa von RK4 liegen fast aufeinander, weil beide rund $63$ bis $65\,\mathrm{ms}$ brauchen. Der türkise Marker von Crank-Nicolson liegt ganz links, also am schnellsten. Der olivgrüne Marker von Euler implizit liegt ganz rechts. Die expliziten Verfahren stürzen fast senkrecht ab, sobald sie stabil werden. Danach sind sie sofort genau genug.

## Kurz gesagt

- Bei einem steifen Problem legt die Stabilität die Schrittweite expliziter Verfahren fest. Ihre Ordnung hilft dann kaum, und das billigste Verfahren pro Schritt gewinnt.
- Implizite Verfahren sind stabil, aber pro Schritt teuer. Sie lohnen sich nur, wenn sie viel größere Schritte erlauben, wie hier Crank-Nicolson mit $289$ Schritten.
- Hohe Ordnung allein reicht nicht: Gauß dämpft bei großem $|h\lambda|$ kaum und braucht deshalb $2.194$ Schritte.
