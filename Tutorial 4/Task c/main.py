import importlib.util
import math
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ORDNER = Path(__file__).resolve().parent
LAMBDA = -1.0e4  # Parameter der Prothero-Robinson-Gleichung (Fall D).
Y0 = 1.0  # Startwert y(0); mit y0 = 1 ist die exakte Lösung cos(t).
T_ENDE = 10.0  # Ende des Zeitintervalls [0, T_ENDE].
TOL = 1e-8  # Geforderter maximaler Fehler über alle Gitterpunkte.
N_START = 10  # Kleinste Schrittzahl, damit h = T_ENDE / N höchstens 1 ist.
K_MAX = 17  # Höchstens N = N_START * 2^K_MAX Schritte beim Verdoppeln.
WIEDERHOLUNGEN = 5  # Läufe pro Zeitmessung; gezählt wird der schnellste.
MAX_NEWTON = 20  # Höchstzahl der Newton-Schritte pro Zeitschritt.
NEWTON_TOL = 1e-12  # Relative Schranke für die letzte Newton-Korrektur.
Y_UNTEN = 1e-11  # Untere Grenze der Fehlerachse; kein Fehler liegt darunter.
Y_OBEN = 1e2  # Obere Grenze der Fehlerachse; größere Fehler heißen instabil.

# Farben aus Tutorial 4/graphguide.md.
FARBE_ZIEL = "black"
FARBE_SCHRANKE = "gray"
FARBE_EULER = "tab:purple"
FARBE_HEUN = "tab:brown"
FARBE_RK4 = "tab:pink"
FARBE_EULER_IMPLIZIT = "tab:olive"
FARBE_CRANK_NICOLSON = "tab:cyan"
FARBE_GAUSS = "navy"

# Name im Diagramm, Farbe und Marker/Linie für jedes Verfahren.
STIL = {
    "Euler explizit": (FARBE_EULER, "v-"),
    "Heun": (FARBE_HEUN, "x-"),
    "RK4": (FARBE_RK4, "*-"),
    "Euler implizit": (FARBE_EULER_IMPLIZIT, "P--"),
    "Crank-Nicolson": (FARBE_CRANK_NICOLSON, "<--"),
    "Gauß": (FARBE_GAUSS, "h--"),
}

# Tableaus und den expliziten Runge-Kutta-Schritt direkt aus Task a wiederverwenden.
# Der Dateipfad umgeht die Leerzeichen im Ordnernamen; main() wird nicht gestartet.
spec = importlib.util.spec_from_file_location(
    "task_a_runge_kutta", ORDNER.parent / "Task a" / "main.py")
task_a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task_a)


def tableau(name):
    """Hole das Butcher-Tableau aus Task a als Listen einfacher Python-Zahlen."""
    # Einzelne Python-Zahlen rechnen schneller als NumPy-Einträge.
    # Das zählt hier, weil der Benchmark die Laufzeit misst.
    A, b, c = task_a.tableau(name)
    return A.tolist(), b.tolist(), c.tolist()


def f_pr(t, y):
    """Rechte Seite der Prothero-Robinson-Gleichung."""
    return LAMBDA * (y - math.cos(t)) - math.sin(t)


def J_pr(t, y):
    """Ableitung der rechten Seite nach y (hier eine Zahl)."""
    return LAMBDA


def y_exakt(t):
    """Exakte Lösung y(t) = cos(t) + (y0 - 1) exp(lambda t)."""
    return np.cos(t) + (Y0 - 1) * np.exp(LAMBDA * t)


def impliziter_schritt(f, J, t, y, h, A, b, c):
    """Mache einen Runge-Kutta-Schritt, die Stufen löst das Newton-Verfahren."""
    # Eigene Fassung für eine einzelne Zahl y statt eines Vektors wie in Task a:
    # ohne Matrix-Blöcke und Arrays.
    # So misst der Benchmark das Verfahren und nicht den Verwaltungsaufwand.
    s = len(b)
    # Startwert für alle Stufen: k_i = f(t_j, y_j).
    k = np.full(s, f(t, y))
    konvergiert = False
    for _ in range(MAX_NEWTON):
        G = np.zeros(s)
        DG = np.eye(s)
        for i in range(s):
            t_i = t + c[i] * h
            y_i = y + h * sum(A[i][n] * k[n] for n in range(s))
            # G_i(k) = k_i - f(t_j + c_i h, y_j + h * Summe a_in k_n).
            G[i] = k[i] - f(t_i, y_i)
            # dG_i / dk_n = delta_in - h a_in J(t_i, y_i).
            for n in range(s):
                DG[i, n] -= h * A[i][n] * J(t_i, y_i)
        korrektur = np.linalg.solve(DG, -G)
        k = k + korrektur
        if np.max(np.abs(korrektur)) <= NEWTON_TOL * (1 + np.max(np.abs(k))):
            konvergiert = True
            break
    if not konvergiert:
        print(f"Warnung: Newton-Verfahren bei t = {t:.6f} nicht konvergiert.")
    return y + h * sum(b[i] * k[i] for i in range(s))


def loese(f, J, y0, T, N, A, b, c):
    """Löse y' = f(t, y), y(0) = y0 mit N gleich großen Schritten."""
    h = T / N
    explizit = task_a.ist_explizit(A)
    t_werte = [0.0]
    y_werte = [y0]
    for j in range(N):
        if explizit:
            y_neu = task_a.rk_schritt(f, t_werte[-1], y_werte[-1], h, A, b, c)
        else:
            y_neu = impliziter_schritt(f, J, t_werte[-1], y_werte[-1], h, A, b, c)
        t_werte.append((j + 1) * h)
        y_werte.append(y_neu)
    return np.array(t_werte), np.array(y_werte)


def stabilitaetsfunktion(A, b, c, z):
    """Mache einen Schritt für y' = z y, y(0) = 1 mit h = 1; das ergibt R(z)."""
    def f_test(t, y):
        return z * y

    def J_test(t, y):
        return z

    _, y = loese(f_test, J_test, 1.0, 1.0, 1, A, b, c)
    return y[1]


def stabilitaetsgrenze(A, b, c):
    """Suche das größte r mit |R(-x)| <= 1 für alle x in [0, r], geprüft bis x = 10."""
    r = 0.0
    for x in np.arange(0.001, 10.0, 0.001):
        if abs(stabilitaetsfunktion(A, b, c, -x)) > 1 + 1e-12:
            return r
        r = x
    return math.inf


def max_fehler(A, b, c, N):
    """Löse Fall D mit N Schritten; gib den Fehler über alle Gitterpunkte und die Zeit."""
    start = time.perf_counter()
    t_werte, y_werte = loese(f_pr, J_pr, Y0, T_ENDE, N, A, b, c)
    laufzeit = time.perf_counter() - start
    with np.errstate(invalid="ignore", over="ignore"):
        fehler = np.max(np.abs(y_werte - y_exakt(t_werte)))
    # Bei Instabilität wächst y bis inf oder nan; das zählt als unendlicher Fehler.
    if not math.isfinite(fehler):
        fehler = math.inf
    return fehler, laufzeit


def miss_laufzeit(A, b, c, N):
    """Miss die Laufzeit des Lösers mehrfach und gib die kürzeste zurück."""
    zeiten = []
    for _ in range(WIEDERHOLUNGEN):
        fehler, laufzeit = max_fehler(A, b, c, N)
        zeiten.append(laufzeit)
    return min(zeiten), fehler


def suche_kleinstes_n(A, b, c):
    """Verdopple N, bis die Toleranz hält, und halbiere dann das Intervall."""
    verlauf = []
    N = N_START
    for _ in range(K_MAX + 1):
        # Mehrfach messen, sonst verfälscht der Kaltstart die kurzen Läufe.
        laufzeit, fehler = miss_laufzeit(A, b, c, N)
        verlauf.append((N, fehler, laufzeit))
        if fehler < TOL:
            break
        N = 2 * N
    if fehler >= TOL:
        return verlauf, None
    if N == N_START:
        return verlauf, N
    # Zwischen N/2 (zu ungenau) und N (genau genug) liegt die gesuchte Schrittzahl.
    n_links = N // 2
    n_rechts = N
    while n_rechts - n_links > 1:
        n_mitte = (n_links + n_rechts) // 2
        fehler_mitte, _ = max_fehler(A, b, c, n_mitte)
        if fehler_mitte < TOL:
            n_rechts = n_mitte
        else:
            n_links = n_mitte
    return verlauf, n_rechts


def speichere_diagramm(name, ort="best", spalten=1, anker=None):
    """Schließe ein Diagramm einheitlich ab und speichere es im Task-Ordner."""
    plt.grid(True, which="both", alpha=0.3)
    # Mit anker steht die Legende außerhalb der Achsen und verdeckt keine Kurve.
    plt.legend(loc=ort, ncol=spalten, bbox_to_anchor=anker)
    plt.tight_layout()
    plt.savefig(ORDNER / name, dpi=160)


def plotte_fehler_ueber_h(verlaeufe, grenzen):
    """Zeichne den maximalen Fehler über der Schrittweite für alle Verfahren."""
    plt.figure(figsize=(9, 5))
    for name in STIL:
        farbe, linie = STIL[name]
        h_werte = [T_ENDE / N for N, fehler, _ in verlaeufe[name] if fehler < math.inf]
        fehler = [fehler for _, fehler, _ in verlaeufe[name] if fehler < math.inf]
        plt.loglog(h_werte, fehler, linie, color=farbe, label=name)
    plt.axhline(TOL, color=FARBE_ZIEL, linestyle="--", label=r"Toleranz $10^{-8}$")
    # Rechts von diesen Linien wachsen die Fehler der expliziten Verfahren unbegrenzt.
    plt.axvline(grenzen["Euler explizit"] / abs(LAMBDA), color=FARBE_SCHRANKE,
                linestyle="--", label=r"Stabilitätsgrenze Euler, Heun: $h=2/|\lambda|$")
    r_rk4 = f"{grenzen['RK4']:.3f}".replace(".", "{,}")
    plt.axvline(grenzen["RK4"] / abs(LAMBDA), color=FARBE_SCHRANKE, linestyle=":",
                label=rf"Stabilitätsgrenze RK4: $h={r_rk4}/|\lambda|$")
    plt.text(3.5e-4, 3e1, "explizite Verfahren instabil →\n(Fehler über dem Bildrand)",
             color=FARBE_SCHRANKE, va="top")
    plt.ylim(Y_UNTEN, Y_OBEN)
    plt.xlabel("Schrittweite $h$")
    plt.ylabel("Maximaler Fehler über alle Gitterpunkte")
    plt.title(r"Aufgabe 5, Fall D: Fehler über der Schrittweite ($\lambda=-10^4$)")


def plotte_aufwand(verlaeufe, ergebnisse):
    """Zeichne den Fehler über der Laufzeit (Arbeitsdiagramm)."""
    plt.figure(figsize=(9, 5))
    zeiten_sichtbar = []
    for name in STIL:
        farbe, linie = STIL[name]
        zeiten = [1000 * zeit for _, fehler, zeit in verlaeufe[name] if fehler < math.inf]
        fehler = [fehler for _, fehler, _ in verlaeufe[name] if fehler < math.inf]
        plt.loglog(zeiten, fehler, linie, color=farbe, label=name)
        # Nur Läufe im Bild bestimmen die Zeitachse, instabile liegen über dem Rand.
        zeiten_sichtbar += [zeit for zeit, e in zip(zeiten, fehler) if e < Y_OBEN]
        if name not in ergebnisse:
            continue
        # Großer Marker: die gewählte Schrittzahl mit ihrer gemessenen Laufzeit.
        N, h, fehler_n, zeit_n = ergebnisse[name]
        plt.loglog(1000 * zeit_n, fehler_n, linie[0], color=farbe, markersize=13,
                   markeredgecolor=FARBE_ZIEL)
    # Leerer Eintrag, damit die Legende die großen Marker erklärt.
    plt.plot([], [], "o", color=FARBE_ZIEL, markerfacecolor="none", markersize=13,
             label="Groß: kleinstes N mit Fehler < Toleranz")
    plt.axhline(TOL, color=FARBE_ZIEL, linestyle="--", label=r"Toleranz $10^{-8}$")
    plt.xlim(min(zeiten_sichtbar) / 2, max(zeiten_sichtbar) * 2)
    plt.ylim(Y_UNTEN, Y_OBEN)
    plt.xlabel("Laufzeit [ms]")
    plt.ylabel("Maximaler Fehler über alle Gitterpunkte")
    plt.title("Aufgabe 5, Fall D: Fehler über der Laufzeit")


def main():
    # Vorhersage: Explizite Verfahren sind nur für h * |lambda| <= r stabil.
    print("Vorhersage aus dem Stabilitätsgebiet auf der negativen reellen Achse")
    print(f"{'Verfahren':<16} {'r':>7} {'N_stabil':>9}")
    grenzen = {}
    for name in STIL:
        A, b, c = tableau(name)
        if task_a.ist_explizit(A):
            r = stabilitaetsgrenze(A, b, c)
            grenzen[name] = r
            n_stabil = math.ceil(T_ENDE * abs(LAMBDA) / r)
            print(f"{name:<16} {r:7.3f} {n_stabil:9d}")
        else:
            print(f"{name:<16} {'> 10':>7} {'-':>9}")

    # Für jedes Verfahren: Fehler beim Verdoppeln von N, dann kleinstes N per Bisektion.
    verlaeufe = {}
    ergebnisse = {}
    for name in STIL:
        A, b, c = tableau(name)
        verlauf, n_best = suche_kleinstes_n(A, b, c)
        verlaeufe[name] = verlauf
        if n_best is None:
            print(f"{name}: Toleranz bis N = {verlauf[-1][0]} nicht erreicht.")
            continue
        # Die Laufzeit wird ohne Plots gemessen, nur der Löser zählt.
        laufzeit, fehler = miss_laufzeit(A, b, c, n_best)
        ergebnisse[name] = (n_best, T_ENDE / n_best, fehler, laufzeit)

    print()
    print("Fehler beim Verdoppeln von N (inf = instabil)")
    print(f"{'h':>10} " + " ".join(f"{name:>16}" for name in STIL))
    for zeile in range(K_MAX + 1):
        h = T_ENDE / (N_START * 2**zeile)
        eintraege = []
        for name in STIL:
            if zeile < len(verlaeufe[name]):
                eintraege.append(f"{verlaeufe[name][zeile][1]:16.3e}")
            else:
                eintraege.append(f"{'':>16}")
        if all(e.strip() == "" for e in eintraege):
            break
        print(f"{h:10.3e} " + " ".join(eintraege))

    print()
    print(f"Kleinste Schrittzahl mit Fehler < {TOL:.0e} und Laufzeit "
          f"(schnellster von {WIEDERHOLUNGEN} Läufen)")
    print(f"{'Platz':>5} {'Verfahren':<16} {'N':>7} {'h':>10} {'Fehler':>12} "
          f"{'Laufzeit [ms]':>14}")
    rangliste = sorted(ergebnisse, key=lambda name: ergebnisse[name][3])
    for platz, name in enumerate(rangliste, start=1):
        N, h, fehler, laufzeit = ergebnisse[name]
        print(f"{platz:5d} {name:<16} {N:7d} {h:10.3e} {fehler:12.3e} "
              f"{1000 * laufzeit:14.3f}")
    print()
    print("Top 3: " + ", ".join(rangliste[:3]))

    plotte_fehler_ueber_h(verlaeufe, grenzen)
    speichere_diagramm("aufgabe5_fehler_ueber_h.png", ort="upper center", spalten=3,
                       anker=(0.5, -0.15))
    plotte_aufwand(verlaeufe, ergebnisse)
    speichere_diagramm("aufgabe5_aufwand.png", ort="upper right")
    print(f"Diagramme gespeichert in: {ORDNER}")
    plt.show()


if __name__ == "__main__":
    main()
