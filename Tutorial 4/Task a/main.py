from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ORDNER = Path(__file__).resolve().parent
LAMBDA = -4.0  # Parameter der Testgleichung y' = lambda y (Bsp. 4.11).
Y0 = 1.0  # Startwert y(0).
T = 1.0  # Ende des Zeitintervalls [0, T]; gemessen wird der Fehler bei t = T.
K_WERTE = range(1, 11)  # Schrittweiten h = 2^-k für k = 1, ..., 10.
NEWTON_TOL = 1e-12  # Relative Schranke für die letzte Newton-Korrektur.
NEWTON_MAX = 20  # Höchstens so viele Newton-Schritte pro Zeitschritt.
ABWEICHUNG_Q = 0.1  # So nah muss die gemessene Ordnung q an der Ordnung p liegen.

EXPLIZIT = ["Euler explizit", "Heun", "RK4"]
IMPLIZIT = ["Euler implizit", "Crank-Nicolson", "Gauß"]
# Konsistenzordnung p jedes Verfahrens nach Vorlesung (Satz 4.10 und Satz 4.18).
KONSISTENZORDNUNG = {
    "Euler explizit": 1,
    "Heun": 2,
    "RK4": 4,
    "Euler implizit": 1,
    "Crank-Nicolson": 2,
    "Gauß": 4,
}

# Farben aus Tutorial 4/graphguide.md.
FARBE_SCHRANKE = "gray"
FARBE_EULER = "tab:purple"
FARBE_HEUN = "tab:brown"
FARBE_RK4 = "tab:pink"
FARBE_EULER_IMPLIZIT = "tab:olive"
FARBE_CRANK_NICOLSON = "tab:cyan"
FARBE_GAUSS = "navy"
# Name im Diagramm, Farbe und Marker/Linie je Verfahren.
# Explizite Verfahren durchgezogen, implizite gestrichelt.
STIL = {
    "Euler explizit": ("Explizites Euler", FARBE_EULER, "v-"),
    "Heun": ("Heun", FARBE_HEUN, "x-"),
    "RK4": ("RK4", FARBE_RK4, "*-"),
    "Euler implizit": ("Implizites Euler", FARBE_EULER_IMPLIZIT, "P--"),
    "Crank-Nicolson": ("Crank-Nicolson", FARBE_CRANK_NICOLSON, "<--"),
    "Gauß": ("Gauß (2-stufig)", FARBE_GAUSS, "h--"),
}


def tableau(name):
    """Gib das Butcher-Tableau (A, b, c) des Verfahrens zurück."""
    if name == "Euler explizit":
        A = [[0.0]]
        b = [1.0]
        c = [0.0]
    elif name == "Heun":
        A = [[0.0, 0.0],
             [1.0, 0.0]]
        b = [0.5, 0.5]
        c = [0.0, 1.0]
    elif name == "RK4":
        # Klassisches Runge-Kutta-Verfahren aus Bsp. 4.16.
        A = [[0.0, 0.0, 0.0, 0.0],
             [0.5, 0.0, 0.0, 0.0],
             [0.0, 0.5, 0.0, 0.0],
             [0.0, 0.0, 1.0, 0.0]]
        b = [1 / 6, 1 / 3, 1 / 3, 1 / 6]
        c = [0.0, 0.5, 0.5, 1.0]
    elif name == "Euler implizit":
        A = [[1.0]]
        b = [1.0]
        c = [1.0]
    elif name == "Crank-Nicolson":
        # Trapezregel: Die erste Stufe ist f(t, y), die zweite steckt implizit im Ende.
        A = [[0.0, 0.0],
             [0.5, 0.5]]
        b = [0.5, 0.5]
        c = [0.0, 1.0]
    elif name == "Gauß":
        # Satz 4.18: Die Knoten c sind die beiden Gauß-Legendre-Punkte auf [0, 1].
        w = np.sqrt(3) / 6
        A = [[0.25, 0.25 - w],
             [0.25 + w, 0.25]]
        b = [0.5, 0.5]
        c = [0.5 - w, 0.5 + w]
    else:
        raise ValueError(f"Unbekanntes Verfahren: {name}")
    return np.array(A), np.array(b), np.array(c)


def ist_explizit(A):
    """Prüfe, ob a_in = 0 für alle n >= i gilt, also nur unter der Diagonalen Einträge stehen."""
    return np.all(np.triu(A) == 0)


def testgleichung(lam):
    """Gib rechte Seite f und Jacobi-Matrix J der Testgleichung y' = lambda y zurück."""
    def f(t, y):
        return lam * y

    def J(t, y):
        return np.array([[lam]])

    return f, J


def y_exakt(t):
    """Exakte Lösung der Testgleichung: y(t) = y0 * exp(lambda t)."""
    return Y0 * np.exp(LAMBDA * t)


def rk_schritt(f, t, y, h, A, b, c):
    """Mache einen Schritt eines expliziten Runge-Kutta-Verfahrens."""
    # Task b und Task c rufen genau diesen Schritt mit dieser Reihenfolge der Argumente auf.
    s = len(b)
    k = []
    for i in range(s):
        # Explizit: Stufe i braucht nur die schon bekannten k_1 bis k_(i-1).
        y_stufe = y
        for j in range(i):
            y_stufe = y_stufe + h * A[i][j] * k[j]
        k.append(f(t + c[i] * h, y_stufe))
    y_neu = y
    for i in range(s):
        y_neu = y_neu + h * b[i] * k[i]
    return y_neu


def rk_schritt_implizit(f, J, t, y, h, A, b, c):
    """Mache einen impliziten Runge-Kutta-Schritt, die Stufen löst das Newton-Verfahren."""
    s = len(b)
    n = len(y)
    # Startwert wie auf dem Aufgabenblatt: jede Stufe k_i = f(t, y).
    k = np.array([f(t, y) for i in range(s)])
    for newton_schritt in range(NEWTON_MAX):
        # Gleicher Zahlentyp wie k: Task b misst R(z) mit komplexem z.
        G = np.zeros((s, n), dtype=k.dtype)
        DG = np.eye(s * n, dtype=k.dtype)
        for i in range(s):
            y_stufe = y + h * (A[i] @ k)
            # G_i(k) = k_i - f(t + c_i h, y + h * Summe a_in k_n) soll null werden.
            G[i] = k[i] - f(t + c[i] * h, y_stufe)
            J_stufe = J(t + c[i] * h, y_stufe)
            for m in range(s):
                # Block (i, m) der Ableitung: dG_i/dk_m = delta_im I - h a_im J_f(Stufe i).
                DG[i * n:(i + 1) * n, m * n:(m + 1) * n] -= h * A[i, m] * J_stufe
        try:
            korrektur = np.linalg.solve(DG, -G.reshape(s * n))
        except np.linalg.LinAlgError:
            print(f"Newton-Matrix singulär bei t = {t:.4f}, der Schritt ist ungültig.")
            return np.full(n, np.nan)
        k = k + korrektur.reshape(s, n)
        if np.max(np.abs(korrektur)) <= NEWTON_TOL * (1 + np.max(np.abs(k))):
            return y + h * (b @ k)
    # Ohne Konvergenz ist der Schritt ungültig; nan macht das im Fehler sichtbar.
    # Gemeldet wird nur der erste ungültige Schritt, nicht jeder danach mit nan.
    if np.all(np.isfinite(y)):
        print(f"Newton-Verfahren konvergiert nicht bei t = {t:.4f}.")
    return np.full(n, np.nan)


def loese(f, J, A, b, c, y0, T, N):
    """Löse y' = f(t, y), y(0) = y0 auf [0, T] mit N gleich großen Schritten."""
    h = T / N
    ts = np.linspace(0.0, T, N + 1)
    Y = np.zeros((N + 1, len(y0)), dtype=y0.dtype)
    Y[0] = y0
    for j in range(N):
        if ist_explizit(A):
            Y[j + 1] = rk_schritt(f, ts[j], Y[j], h, A, b, c)
        else:
            Y[j + 1] = rk_schritt_implizit(f, J, ts[j], Y[j], h, A, b, c)
    return ts, Y


def ordnung(hs, fehler):
    """Gib die Steigung q zwischen je zwei Nachbarpunkten im log-log-Plot zurück."""
    q = []
    for i in range(1, len(hs)):
        # Aus fehler ~ C h^q folgt q = log(fehler_1 / fehler_2) / log(h_1 / h_2).
        q.append(np.log(fehler[i - 1] / fehler[i]) / np.log(hs[i - 1] / hs[i]))
    return np.array(q)


def konvergenztest(namen):
    """Berechne für jedes Verfahren den Fehler bei t = T für alle h = 2^-k."""
    f, J = testgleichung(LAMBDA)
    hs = np.array([T / 2**k for k in K_WERTE])
    fehler = {}
    for name in namen:
        A, b, c = tableau(name)
        fehler_name = []
        for k in K_WERTE:
            ts, Y = loese(f, J, A, b, c, np.array([Y0]), T, 2**k)
            fehler_name.append(abs(Y[-1, 0] - y_exakt(T)))
        fehler[name] = np.array(fehler_name)
    return hs, fehler


def ab_wann_passt(hs, q, p):
    """Gib das größte h zurück, ab dem jede gemessene Ordnung bis zum Ende nah an p liegt."""
    # q[i] gehört zum Paar (hs[i], hs[i + 1]); gemeldet wird das kleinere h.
    h_ab = None
    for i in range(len(q) - 1, -1, -1):
        if abs(q[i] - p) > ABWEICHUNG_Q:
            break
        h_ab = hs[i + 1]
    return h_ab


def zeige_auswertung(titel, namen, hs, fehler):
    """Gib Fehler, gemessene Ordnungen und den passenden Bereich als Tabellen aus."""
    print(titel)
    print(f"{'h':>10}" + "".join(f"{name:>16}" for name in namen))
    for i in range(len(hs)):
        zeile = "".join(f"{fehler[name][i]:16.6e}" for name in namen)
        print(f"{hs[i]:10.6f}{zeile}")
    print()
    print("Gemessene Ordnung q zwischen 2h und h:")
    print(f"{'h':>10}" + "".join(f"{name:>16}" for name in namen))
    alle_q = {}
    for name in namen:
        alle_q[name] = ordnung(hs, fehler[name])
    for i in range(1, len(hs)):
        zeile = "".join(f"{alle_q[name][i - 1]:16.3f}" for name in namen)
        print(f"{hs[i]:10.6f}{zeile}")
    print()
    print(f"{'Verfahren':<16} {'p':>3} {'q bei h = 2^-10':>16} {'|q - p| <= 0,1 ab h':>21}")
    for name in namen:
        p = KONSISTENZORDNUNG[name]
        h_ab = ab_wann_passt(hs, alle_q[name], p)
        if h_ab is None:
            text_ab = "nie"
        else:
            text_ab = f"{h_ab:.6f}"
        print(f"{name:<16} {p:3d} {alle_q[name][-1]:16.3f} {text_ab:>21}")
    print()
    return alle_q


def speichere_diagramm(achsen, name):
    """Schließe ein Diagramm einheitlich ab und speichere es im Task-Ordner."""
    for ax in achsen:
        ax.grid(True, which="both", alpha=0.3)
        ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(ORDNER / name, dpi=160)


def plotte_konvergenz(aufgabe, namen, hs, fehler, alle_q, dateiname):
    """Zeichne links den Fehler über h und rechts die gemessene Ordnung q."""
    fig, (ax_fehler, ax_q) = plt.subplots(1, 2, figsize=(12, 5))
    for name in namen:
        beschriftung, farbe, stil = STIL[name]
        ax_fehler.loglog(hs, fehler[name], stil, color=farbe, label=beschriftung)
        # Die Verfahren stehen schon links in der Legende; rechts genügt die Sollwert-Linie.
        ax_q.semilogx(hs[1:], alle_q[name], stil, color=farbe)
    # Die Konsistenzordnungen als Sollwerte; jede Ordnung nur einmal zeichnen.
    ordnungen = sorted(set(KONSISTENZORDNUNG[name] for name in namen))
    for nummer, p in enumerate(ordnungen):
        if nummer == 0:
            beschriftung = "Konsistenzordnung p = " + ", ".join(str(o) for o in ordnungen)
        else:
            beschriftung = None
        ax_q.axhline(p, color=FARBE_SCHRANKE, linestyle="--", label=beschriftung)
    ax_fehler.set_xlabel("Schrittweite h")
    ax_fehler.set_ylabel(r"Absoluter Fehler $|y_N - y(1)|$")
    ax_fehler.set_title(f"Aufgabe {aufgabe}: Fehler bei t = 1 für y' = −4y")
    ax_q.set_xlabel("Schrittweite h (Steigung zwischen 2h und h)")
    ax_q.set_ylabel("Gemessene Ordnung q")
    ax_q.set_title(f"Aufgabe {aufgabe}: gemessene Ordnung q")
    ax_q.set_ylim(-0.5, 5.5)
    speichere_diagramm([ax_fehler, ax_q], dateiname)


def main():
    # 1) Explizite Verfahren an der Testgleichung y' = -4y, y(0) = 1 auf [0, 1].
    hs, fehler = konvergenztest(EXPLIZIT)
    alle_q = zeige_auswertung("Aufgabe 1: explizite Verfahren, Fehler bei t = 1",
                              EXPLIZIT, hs, fehler)
    plotte_konvergenz("1", EXPLIZIT, hs, fehler, alle_q, "aufgabe1_konvergenz.png")

    # 2) Implizite Verfahren ergänzen und Aufgabe 1 für alle sechs Verfahren wiederholen.
    alle_verfahren = EXPLIZIT + IMPLIZIT
    hs, fehler = konvergenztest(alle_verfahren)
    alle_q = zeige_auswertung("Aufgabe 2: alle sechs Verfahren, Fehler bei t = 1",
                              alle_verfahren, hs, fehler)
    plotte_konvergenz("2", alle_verfahren, hs, fehler, alle_q, "aufgabe2_konvergenz.png")

    print(f"Diagramme gespeichert in: {ORDNER}")
    plt.show()


if __name__ == "__main__":
    main()
