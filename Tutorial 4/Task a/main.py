from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ORDNER = Path(__file__).resolve().parent
T_ENDE = 2.0  # Ende des Zeitintervalls [0, T_ENDE] für alle Teilaufgaben.
H_A1 = 0.1  # Schrittweite für die Lösung des Systems aus A-1.
N_WERTE = [5, 10, 20, 40, 80, 160, 320, 640]  # Schrittzahlen für den Konvergenztest.

# Farben aus Tutorial 4/graphguide.md.
FARBE_SCHRANKE = "gray"
FARBE_Y = "tab:blue"
FARBE_Y1 = "tab:orange"
FARBE_Y2 = "tab:green"
FARBE_RK3 = "tab:red"
FARBE_EULER = "tab:purple"


def f_a1(t, z):
    """Rechte Seite des Systems erster Ordnung aus Aufgabe A-1."""
    # z = (y, y', y''). Aus y''' - 3y'' + 2y' - y = sin(t) folgt y''' = sin(t) + y - 2y' + 3y''.
    return np.array([z[1], z[2], np.sin(t) + z[0] - 2 * z[1] + 3 * z[2]])


def f_a2(t, y):
    """Rechte Seite des Anfangswertproblems aus Aufgabe A-2."""
    # Ableiten von y(t) = 2 + Integral von s^2 sin(y(s)) ergibt y'(t) = t^2 sin(y(t)).
    return t**2 * np.sin(y)


def y_exakt_a2(t):
    """Exakte Lösung von y' = t^2 sin(y), y(0) = 2, durch Trennung der Variablen."""
    # Aus dy / sin(y) = t^2 dt folgt tan(y/2) = tan(1) * exp(t^3 / 3).
    return 2 * np.arctan(np.tan(1.0) * np.exp(t**3 / 3))


def a3_simpson_tableau():
    """Bestimme b, c und A des expliziten 3-stufigen Verfahrens zur Simpson-Regel."""
    # a) Simpson-Regel auf [0, 1]: Knoten 0, 1/2, 1 mit Gewichten 1/6, 4/6, 1/6.
    c = [Fraction(0), Fraction(1, 2), Fraction(1)]
    b = [Fraction(1, 6), Fraction(4, 6), Fraction(1, 6)]

    # c) Die Knotenbedingung c_i = Summe der a_ij liefert a21 = c2.
    a21 = c[1]
    # Die Bedingung Summe b_i a_ij c_j = 1/6 hat nur den Summanden b3 * a32 * c2.
    a32 = Fraction(1, 6) / (b[2] * c[1])
    # Wieder die Knotenbedingung: a31 + a32 = c3.
    a31 = c[2] - a32

    # b) Explizit heißt: Auf und über der Diagonalen steht nur 0.
    A = [[Fraction(0), Fraction(0), Fraction(0)],
         [a21, Fraction(0), Fraction(0)],
         [a31, a32, Fraction(0)]]
    return A, b, c


def pruefe_ordnungsbedingungen(A, b, c):
    """Gib die vier Bedingungen für Konsistenzordnung 3 aus."""
    summe_b = sum(b)
    summe_bc = sum(b[i] * c[i] for i in range(3))
    summe_bc2 = sum(b[i] * c[i] ** 2 for i in range(3))
    summe_bac = sum(b[i] * A[i][j] * c[j] for i in range(3) for j in range(3))
    print(f"{'Bedingung':<22} {'Wert':>6} {'Soll':>6}")
    print(f"{'Summe b_i':<22} {str(summe_b):>6} {'1':>6}")
    print(f"{'Summe b_i c_i':<22} {str(summe_bc):>6} {'1/2':>6}")
    print(f"{'Summe b_i c_i^2':<22} {str(summe_bc2):>6} {'1/3':>6}")
    print(f"{'Summe b_i a_ij c_j':<22} {str(summe_bac):>6} {'1/6':>6}")
    for i in range(3):
        zeilensumme = sum(A[i])
        print(f"Zeile {i + 1}: Summe a_ij = {str(zeilensumme):>3}, c_{i + 1} = {c[i]}")


def rk_schritt(f, t, y, h, A, b, c):
    """Mache einen Schritt eines expliziten Runge-Kutta-Verfahrens."""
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


def loese_awp(f, y0, t_ende, n_schritte, A, b, c):
    """Löse y' = f(t, y), y(0) = y0 mit n_schritte gleich großen Schritten."""
    h = t_ende / n_schritte
    t_werte = [0.0]
    y_werte = [y0]
    for i in range(n_schritte):
        y_neu = rk_schritt(f, t_werte[-1], y_werte[-1], h, A, b, c)
        t_werte.append((i + 1) * h)
        y_werte.append(y_neu)
    return np.array(t_werte), np.array(y_werte)


def speichere_diagramm(name):
    """Schließe ein Diagramm einheitlich ab und speichere es im Task-Ordner."""
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ORDNER / name, dpi=160)


def plotte_a1(t_werte, z_werte):
    """Zeichne y, y' und y'' der Lösung aus Aufgabe A-1."""
    plt.figure(figsize=(9, 5))
    plt.plot(t_werte, z_werte[:, 0], "o-", color=FARBE_Y, label=r"$z_0 = y$")
    plt.plot(t_werte, z_werte[:, 1], "s-", color=FARBE_Y1, label=r"$z_1 = y'$")
    plt.plot(t_werte, z_werte[:, 2], "^-", color=FARBE_Y2, label=r"$z_2 = y''$")
    plt.xlabel("Zeit t")
    plt.ylabel("Wert der Komponente")
    plt.title("Aufgabe A-1: Lösung des Systems erster Ordnung (RK3, h = 0,1)")
    speichere_diagramm("a1_system.png")


def plotte_a2(t_fein, y_fein, t_werte, y_werte):
    """Zeichne die exakte und die numerische Lösung aus Aufgabe A-2."""
    plt.figure(figsize=(9, 5))
    plt.plot(t_fein, y_fein, "--", color=FARBE_SCHRANKE,
             label=r"exakt: $y = 2\arctan(\tan(1)\,e^{t^3/3})$")
    plt.plot(t_werte, y_werte, "D-", color=FARBE_RK3, label="RK3 (Simpson), h = 0,2")
    plt.axhline(np.pi, color=FARBE_SCHRANKE, linestyle=":", label=r"Grenzwert $\pi$")
    plt.xlabel("Zeit t")
    plt.ylabel("Lösung y(t)")
    plt.title(r"Aufgabe A-2: Anfangswertproblem $y' = t^2 \sin(y)$, $y(0) = 2$")
    speichere_diagramm("a2_integralgleichung.png")


def plotte_a3(h_werte, fehler_rk3, fehler_euler):
    """Zeichne den Fehler bei t = T_ENDE über der Schrittweite."""
    h_werte = np.array(h_werte)
    plt.figure(figsize=(9, 5))
    plt.loglog(h_werte, fehler_rk3, "D-", color=FARBE_RK3, label="RK3 (Simpson)")
    plt.loglog(h_werte, fehler_euler, "v-", color=FARBE_EULER, label="Explizites Euler")
    # Referenzgeraden durch den ersten Messpunkt zeigen die erwartete Steigung.
    plt.loglog(h_werte, fehler_rk3[0] * (h_werte / h_werte[0]) ** 3, "--",
               color=FARBE_SCHRANKE, label=r"Steigung 3: $\sim h^3$")
    plt.loglog(h_werte, fehler_euler[0] * (h_werte / h_werte[0]), ":",
               color=FARBE_SCHRANKE, label=r"Steigung 1: $\sim h$")
    plt.xlabel("Schrittweite h")
    plt.ylabel("Absoluter Fehler bei t = 2")
    plt.title("Aufgabe A-3: Konsistenzordnung im Experiment")
    speichere_diagramm("a3_konvergenz.png")


def main():
    # A-3 zuerst, weil a) bis c) das Verfahren liefern, mit dem A-1 und A-2 gelöst werden.
    # a) bis c) Butcher-Tableau aus der Simpson-Regel bestimmen.
    A, b, c = a3_simpson_tableau()
    print("A-3: Butcher-Tableau zur Simpson-Regel")
    for i in range(3):
        zeile = " ".join(f"{str(a):>4}" for a in A[i])
        print(f"{str(c[i]):>4} | {zeile}")
    print("-----+---------------")
    print("     | " + " ".join(f"{str(b_i):>4}" for b_i in b))
    print()
    pruefe_ordnungsbedingungen(A, b, c)

    # Für die Rechnung genügen Gleitkommazahlen.
    A_rk3 = [[float(a) for a in zeile] for zeile in A]
    b_rk3 = [float(b_i) for b_i in b]
    c_rk3 = [float(c_i) for c_i in c]
    # Das explizite Euler-Verfahren als einstufiges Tableau zum Vergleich.
    A_euler = [[0.0]]
    b_euler = [1.0]
    c_euler = [0.0]

    # A-1) System erster Ordnung mit z(0) = (y(0), y'(0), y''(0)) = (2, 0, 1) lösen.
    z0 = np.array([2.0, 0.0, 1.0])
    n_a1 = round(T_ENDE / H_A1)
    t_a1, z_a1 = loese_awp(f_a1, z0, T_ENDE, n_a1, A_rk3, b_rk3, c_rk3)
    # Kontrolle mit halber Schrittweite: Bei Ordnung 3 ändert sich wenig.
    t_a1_halb, z_a1_halb = loese_awp(f_a1, z0, T_ENDE, 2 * n_a1, A_rk3, b_rk3, c_rk3)
    print()
    print("A-1: Lösung des Systems z' = F(t, z) mit RK3, h = 0,1")
    print(f"{'t':>5} {'y':>12} {'y_strich':>12} {'y_2strich':>12}")
    for i in range(0, n_a1 + 1, 5):
        print(f"{t_a1[i]:5.2f} {z_a1[i, 0]:12.6f} {z_a1[i, 1]:12.6f} {z_a1[i, 2]:12.6f}")
    abweichung_a1 = np.max(np.abs(z_a1[-1] - z_a1_halb[-1]))
    print(f"Abweichung bei t = 2 zwischen h = 0,1 und h = 0,05: {abweichung_a1:.6e}")

    # A-2) Aus der Integralgleichung wird y' = t^2 sin(y), y(0) = 2.
    t_a2, y_a2 = loese_awp(f_a2, 2.0, T_ENDE, 10, A_rk3, b_rk3, c_rk3)
    t_fein = np.linspace(0.0, T_ENDE, 400)
    print()
    print("A-2: y' = t^2 sin(y), y(0) = 2, RK3 mit h = 0,2")
    print(f"{'t':>5} {'y_RK3':>12} {'y_exakt':>12} {'Fehler':>14}")
    for i in range(0, 11, 2):
        y_ex = y_exakt_a2(t_a2[i])
        print(f"{t_a2[i]:5.2f} {y_a2[i]:12.6f} {y_ex:12.6f} {abs(y_a2[i] - y_ex):14.6e}")

    # A-3) Konsistenzordnung im Experiment am Problem aus A-2 prüfen.
    h_werte = []
    fehler_rk3 = []
    fehler_euler = []
    y_ende = y_exakt_a2(T_ENDE)
    for n in N_WERTE:
        _, y_rk3 = loese_awp(f_a2, 2.0, T_ENDE, n, A_rk3, b_rk3, c_rk3)
        _, y_euler = loese_awp(f_a2, 2.0, T_ENDE, n, A_euler, b_euler, c_euler)
        h_werte.append(T_ENDE / n)
        fehler_rk3.append(abs(y_rk3[-1] - y_ende))
        fehler_euler.append(abs(y_euler[-1] - y_ende))
    print()
    print("A-3: Fehler bei t = 2 und beobachtete Ordnung p = log2(Fehler(2h) / Fehler(h))")
    print(f"{'h':>8} {'Fehler RK3':>14} {'p RK3':>7} {'Fehler Euler':>14} {'p Euler':>8}")
    for i in range(len(N_WERTE)):
        if i == 0:
            print(f"{h_werte[i]:8.5f} {fehler_rk3[i]:14.6e} {'':>7} "
                  f"{fehler_euler[i]:14.6e} {'':>8}")
        else:
            p_rk3 = np.log2(fehler_rk3[i - 1] / fehler_rk3[i])
            p_euler = np.log2(fehler_euler[i - 1] / fehler_euler[i])
            print(f"{h_werte[i]:8.5f} {fehler_rk3[i]:14.6e} {p_rk3:7.3f} "
                  f"{fehler_euler[i]:14.6e} {p_euler:8.3f}")

    plotte_a1(t_a1, z_a1)
    plotte_a2(t_fein, y_exakt_a2(t_fein), t_a2, y_a2)
    plotte_a3(h_werte, np.array(fehler_rk3), np.array(fehler_euler))
    print(f"Diagramme gespeichert in: {ORDNER}")
    plt.show()


if __name__ == "__main__":
    main()
