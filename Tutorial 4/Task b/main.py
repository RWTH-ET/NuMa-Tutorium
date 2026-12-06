import importlib.util
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ORDNER = Path(__file__).resolve().parent
VERFAHREN = ["Euler explizit", "Heun", "RK4", "Euler implizit", "Crank-Nicolson", "Gauß"]

# Aufgabe 3: Prothero-Robinson-Gleichung auf [0, T_PR] mit y0 = 1, also y(t) = cos(t).
T_PR = 10.0
LAMBDA_INSTABIL = -10.0  # Instabilität: mit H_INSTABIL ist z = h * lambda = -2,5.
H_INSTABIL = 0.25
LAMBDA_STEIF = -100.0  # Steifheit: mit H_STEIF ist z = -5.
H_STEIF = 0.05
H_GENAU = 0.01  # Genauigkeit: explizites Euler stabil für |lambda| <= 2 / h = 200.
# Das Blatt fordert "jedes lambda" im stabilen Bereich: 60 Werte von -0,1 bis -200,
# auf der logarithmischen Achse gleichmäßig verteilt.
LAMBDA_GENAU = -np.geomspace(0.1, 200.0, 60)

# Aufgabe 4: Van-der-Pol-Oszillator.
H_REFERENZ = 0.001  # Schrittweite der Gauß-Referenzlösungen.
MU_WERTE = [1.0, 10.0, 100.0]
T_PERIODE = [8.0, 22.0, 180.0]  # Etwas mehr als eine Periode für das jeweilige mu.
MU_ABSCHNITT = 100.0
# Abschnitte als (Name, Startwert (x, v), Länge T).
ABSCHNITTE = [("(i) langsamer Abschnitt", [2.0, 0.0], 50.0),
              ("(ii) Sprung", [1.0, -0.222], 0.4)]
TOLERANZ = 1e-3  # Geforderter maximaler Fehler in x.

# Farben aus Tutorial 4/graphguide.md.
FARBE_SCHRANKE = "gray"
FARBE_Y = "tab:blue"
FARBE_EULER = "tab:purple"
FARBE_HEUN = "tab:brown"
FARBE_RK4 = "tab:pink"
FARBE_EULER_IMPLIZIT = "tab:olive"
FARBE_CRANK_NICOLSON = "tab:cyan"
FARBE_GAUSS = "navy"
FARBE_LAMBDA1 = "magenta"
FARBE_LAMBDA2 = "teal"
FARBE_QUOTIENT = "darkgoldenrod"
# Farbe und Marker je Verfahren, damit Schleifen über alle sechs Verfahren laufen können.
# Explizite Verfahren durchgezogen, implizite gestrichelt.
STIL = {
    "Euler explizit": (FARBE_EULER, "v-"),
    "Heun": (FARBE_HEUN, "x-"),
    "RK4": (FARBE_RK4, "*-"),
    "Euler implizit": (FARBE_EULER_IMPLIZIT, "P--"),
    "Crank-Nicolson": (FARBE_CRANK_NICOLSON, "<--"),
    "Gauß": (FARBE_GAUSS, "h--"),
}

# Tableaus, Testgleichung und Löser direkt aus Task a wiederverwenden.
# Der Dateipfad umgeht die Leerzeichen im Ordnernamen; main() wird nicht gestartet.
spec = importlib.util.spec_from_file_location(
    "task_a", ORDNER.parent / "Task a" / "main.py")
task_a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task_a)


def prothero_robinson(lam):
    """Gib f und J der Prothero-Robinson-Gleichung zurück."""
    def f(t, y):
        return lam * (y - np.cos(t)) - np.sin(t)

    def J(t, y):
        return np.array([[lam]])

    return f, J


def van_der_pol(mu):
    """Gib f und J des Van-der-Pol-Oszillators für y = (x, v) zurück."""
    def f(t, y):
        x, v = y
        return np.array([v, mu * (1 - x**2) * v - x])

    def J(t, y):
        x, v = y
        return np.array([[0.0, 1.0],
                         [-2 * mu * x * v - 1, mu * (1 - x**2)]])

    return f, J


def stabilitaetsfunktion(A, b, c, z):
    """Miss R(z) als einen Schritt für y' = z y, y(0) = 1 mit h = 1."""
    f, J = task_a.testgleichung(z)
    ts, Y = task_a.loese(f, J, A, b, c, np.array([1.0 + 0.0j]), 1.0, 1)
    return Y[1, 0]


def eigenwerte(J, ts, Y):
    """Berechne die Eigenwerte von J_f entlang der Lösung, betragsgrößter zuerst."""
    Lambda = np.zeros((len(ts), Y.shape[1]), dtype=complex)
    for j in range(len(ts)):
        lam = np.linalg.eigvals(J(ts[j], Y[j]))
        Lambda[j] = lam[np.argsort(-np.abs(lam))]
    return Lambda


def a3_stabilitaetsgebiete():
    """Miss |R(z)| aller Verfahren auf dem Fenster [-5, 3] x [-4, 4] i."""
    re = np.linspace(-5.0, 3.0, 121)
    # Gerade Punktzahl: Im z = 0 kommt nicht vor, so trifft kein Punkt einen reellen Pol.
    im = np.linspace(-4.0, 4.0, 120)
    betrag_R = {}
    for name in VERFAHREN:
        A, b, c = task_a.tableau(name)
        werte = np.zeros((len(im), len(re)))
        for zeile in range(len(im)):
            for spalte in range(len(re)):
                z = re[spalte] + 1j * im[zeile]
                werte[zeile, spalte] = abs(stabilitaetsfunktion(A, b, c, z))
        betrag_R[name] = werte
    return re, im, betrag_R


def a3_reelle_grenze(A, b, c):
    """Gib den letzten stabilen Punkt auf der negativen reellen Achse bis -5 zurück."""
    for schritt in range(5001):
        z = -0.001 * schritt
        if abs(stabilitaetsfunktion(A, b, c, z)) > 1:
            return z + 0.001
    # Bis zum Fensterrand ist alles stabil.
    return np.nan


def a3_versuch(name, lam, h):
    """Löse Prothero-Robinson mit y0 = 1; gib t, Fehler mit Vorzeichen, z und |R(z)|."""
    A, b, c = task_a.tableau(name)
    f, J = prothero_robinson(lam)
    N = round(T_PR / h)
    ts, Y = task_a.loese(f, J, A, b, c, np.array([1.0]), T_PR, N)
    # Mit y0 = 1 ist die exakte Lösung cos(t), für jedes lambda.
    abweichung = Y[:, 0] - np.cos(ts)
    z = h * lam
    return ts, abweichung, z, abs(stabilitaetsfunktion(A, b, c, z))


def a4_vorhersage(A, b, c, T, Lambda_ref, k_min, k_max):
    """Finde das kleinste N = 2^k, bei dem alle h lambda_i im Stabilitätsgebiet liegen."""
    N_ref = len(Lambda_ref) - 1
    for k in range(k_min, k_max + 1):
        N = 2**k
        h = T / N
        # Das Verfahren sieht nur die Eigenwerte an seinen eigenen Gitterpunkten.
        lam = Lambda_ref[::N_ref // N].flatten()
        # Bei Re(lambda) >= 0 wächst auch die exakte Lösung; das ist keine Instabilität.
        lam = lam[lam.real < 0]
        betraege = [abs(stabilitaetsfunktion(A, b, c, h * lam_i)) for lam_i in lam]
        if max(betraege) <= 1:
            return N
    return None


def a4_kleinstes_n(f, J, A, b, c, y0, T, x_ref, k_min, k_max):
    """Verdopple N, bis der maximale Fehler in x unter TOLERANZ liegt."""
    N_ref = len(x_ref) - 1
    # Fehler beim vorigen, halb so großen N; None, solange es keinen gibt.
    fehler_vorher = None
    for k in range(k_min, k_max + 1):
        N = 2**k
        ts, Y = task_a.loese(f, J, A, b, c, y0, T, N)
        # Jeder Gitterpunkt t_i liegt genau auf dem Referenzgitter.
        fehler = np.max(np.abs(Y[:, 0] - x_ref[::N_ref // N]))
        if fehler < TOLERANZ:
            return N, fehler, fehler_vorher
        fehler_vorher = fehler
    return None, np.nan, fehler_vorher


def komma(wert):
    """Schreibe eine Zahl mit Dezimalkomma für Beschriftungen."""
    return f"{wert:g}".replace(".", ",")


def speichere_diagramm(achsen, name):
    """Schließe ein Diagramm einheitlich ab und speichere es im Task-Ordner."""
    for ax in achsen:
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    plt.tight_layout()
    plt.savefig(ORDNER / name, dpi=160)


def plotte_stabilitaetsgebiete(re, im, betrag_R, z_gewaehlt):
    """Zeichne die gemessenen Stabilitätsgebiete der sechs Verfahren."""
    fig, achsen = plt.subplots(2, 3, figsize=(12, 8.5))
    for nummer, name in enumerate(VERFAHREN):
        ax = achsen[nummer // 3, nummer % 3]
        farbe = STIL[name][0]
        # Gefüllt ist, wo |R(z)| <= 1 gilt; die Linie ist der Rand |R(z)| = 1.
        ax.contourf(re, im, betrag_R[name], levels=[0, 1], colors=[farbe], alpha=0.35)
        ax.contour(re, im, betrag_R[name], levels=[1], colors=[farbe])
        ax.plot(z_gewaehlt, np.zeros(len(z_gewaehlt)), "X", color=FARBE_SCHRANKE,
                markersize=9, clip_on=False,
                label=r"gewählte $z = h\lambda$")
        ax.set_aspect("equal")
        ax.set_xlabel("Re z")
        ax.set_ylabel("Im z")
        ax.set_title(name)
    fig.suptitle(r"Aufgabe 3: Gemessene Stabilitätsgebiete $|R(z)| \leq 1$")
    speichere_diagramm(achsen.flatten(), "aufgabe3_stabilitaetsgebiete.png")


def plotte_instabilitaet(ts, fehler_euler, fehler_rk4, R_euler):
    """Zeichne den wachsenden Fehler des expliziten Euler-Verfahrens."""
    plt.figure(figsize=(9, 5))
    z_text = komma(H_INSTABIL * LAMBDA_INSTABIL)
    # Bei t = 0 ist der Fehler genau null und passt nicht auf die log-Achse.
    plt.semilogy(ts[1:], fehler_euler[1:], "v-", color=FARBE_EULER,
                 label=f"Euler explizit, z = {z_text}: instabil")
    plt.semilogy(ts[1:], fehler_rk4[1:], "*-", color=FARBE_RK4,
                 label=f"RK4, z = {z_text}: stabil")
    j = np.arange(1, len(ts))
    plt.semilogy(ts[1:], fehler_euler[1] * R_euler ** (j - 1), "--", color=FARBE_SCHRANKE,
                 label=f"Vorhersage: Faktor |R(z)| = {komma(R_euler)} pro Schritt")
    plt.xlabel("Zeit t")
    plt.ylabel(r"Fehler $|y_j - \cos t_j|$")
    plt.title(f"Aufgabe 3: Instabilität (λ = {komma(LAMBDA_INSTABIL)}, "
              f"h = {komma(H_INSTABIL)})")
    speichere_diagramm([plt.gca()], "aufgabe3_instabilitaet.png")


def plotte_instabilitaet_vorzeichen(ts, abweichung_euler, abweichung_rk4):
    """Zeichne den Fehler mit Vorzeichen statt seines Betrags."""
    plt.figure(figsize=(9, 5))
    z = H_INSTABIL * LAMBDA_INSTABIL
    A, b, c = task_a.tableau("Euler explizit")
    # R(z) ist hier reell; ein negatives R(z) dreht das Vorzeichen in jedem Schritt um.
    R_euler = stabilitaetsfunktion(A, b, c, z).real
    plt.plot(ts, abweichung_euler, "v-", color=FARBE_EULER,
             label=f"Euler explizit, z = {komma(z)}: instabil")
    plt.plot(ts, abweichung_rk4, "*-", color=FARBE_RK4,
             label=f"RK4, z = {komma(z)}: stabil")
    j = np.arange(1, len(ts))
    plt.plot(ts[1:], abweichung_euler[1] * R_euler ** (j - 1), "--", color=FARBE_SCHRANKE,
             label=f"Vorhersage: Faktor R(z) = {komma(R_euler)} pro Schritt")
    # Linear zwischen -0,1 und 0,1, damit RK4 sichtbar bleibt; außerhalb logarithmisch.
    plt.yscale("symlog", linthresh=0.1)
    plt.xlabel("Zeit t")
    plt.ylabel(r"Fehler $y_j - \cos t_j$")
    plt.title(f"Aufgabe 3: Instabilität mit Vorzeichen (λ = {komma(LAMBDA_INSTABIL)}, "
              f"h = {komma(H_INSTABIL)})")
    speichere_diagramm([plt.gca()], "aufgabe3_instabilitaet_vorzeichen.png")


def plotte_steifheit(ergebnisse):
    """Zeichne den Fehler aller sechs Verfahren bei gleichem steifem lambda und h."""
    plt.figure(figsize=(9, 5))
    for name in VERFAHREN:
        ts, fehler = ergebnisse[name]
        farbe, marker = STIL[name]
        plt.semilogy(ts[1:], fehler[1:], marker, color=farbe, markevery=10, label=name)
    plt.ylim(1e-12, 1e30)
    plt.xlabel("Zeit t")
    plt.ylabel(r"Fehler $|y_j - \cos t_j|$")
    plt.title(f"Aufgabe 3: Steifheit (λ = {komma(LAMBDA_STEIF)}, h = {komma(H_STEIF)}, "
              f"z = {komma(H_STEIF * LAMBDA_STEIF)})")
    speichere_diagramm([plt.gca()], "aufgabe3_steifheit.png")


def plotte_genauigkeit(lam_betraege, max_fehler):
    """Zeichne den maximalen Fehler des expliziten Euler-Verfahrens über |lambda|."""
    plt.figure(figsize=(9, 5))
    plt.loglog(lam_betraege, max_fehler, "v-", color=FARBE_EULER, markersize=4,
               label=f"Euler explizit, h = {komma(H_GENAU)}")
    plt.axhline(T_PR * H_GENAU / 2, color=FARBE_SCHRANKE, linestyle="--",
                label=f"Schranke T h / 2 = {komma(T_PR * H_GENAU / 2)}")
    plt.axvline(2 / H_GENAU, color=FARBE_SCHRANKE, linestyle=":",
                label=f"Stabilitätsgrenze |λ| = 2 / h = {komma(2 / H_GENAU)}")
    plt.xlabel("|λ|")
    plt.ylabel(r"Maximaler Fehler $\max_j |y_j - \cos t_j|$")
    plt.title("Aufgabe 3: Genauigkeit unabhängig von λ (explizites Euler)")
    speichere_diagramm([plt.gca()], "aufgabe3_genauigkeit.png")


def plotte_van_der_pol(mu, ts, x, Lambda):
    """Zeichne x(t), |lambda_i(t)| und den Steifheitsquotienten wie auf Folie 13."""
    fig, achsen = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    achsen[0].plot(ts, x, "-", color=FARBE_Y, label="x(t)")
    achsen[0].set_ylabel("x")
    achsen[0].set_title(f"Aufgabe 4: Van der Pol, µ = {komma(mu)} "
                        f"(Gauß, h = {komma(H_REFERENZ)})")
    achsen[1].semilogy(ts, np.abs(Lambda[:, 0]), "-", color=FARBE_LAMBDA1,
                       label=r"$|\lambda_1|$ (betragsgrößter)")
    achsen[1].semilogy(ts, np.abs(Lambda[:, 1]), "--", color=FARBE_LAMBDA2,
                       label=r"$|\lambda_2|$ (betragskleinster)")
    achsen[1].set_ylabel(r"$|\lambda_i|$")
    achsen[2].semilogy(ts, np.abs(Lambda[:, 0]) / np.abs(Lambda[:, 1]), "-",
                       color=FARBE_QUOTIENT, label=r"$|\lambda_1| / |\lambda_2|$")
    achsen[2].set_ylabel("Steifheitsquotient")
    achsen[2].set_xlabel("Zeit t")
    speichere_diagramm(achsen, f"aufgabe4_mu{round(mu)}.png")


def main():
    # Instabile Läufe dürfen überlaufen: inf und nan zeigen dann das Scheitern an.
    np.seterr(over="ignore", invalid="ignore", divide="ignore")

    # 3) Stabilitätsgebiete messen: Ein Schritt für y' = z y liefert R(z).
    re, im, betrag_R = a3_stabilitaetsgebiete()
    print("Aufgabe 3: Gemessene Stabilitätsgebiete")
    print(f"{'Verfahren':<16} {'reeller Rand':>13} {'max |R| bei Re z < 0':>22}")
    for name in VERFAHREN:
        A, b, c = task_a.tableau(name)
        grenze = a3_reelle_grenze(A, b, c)
        max_links = np.max(betrag_R[name][:, re < 0])
        if np.isnan(grenze):
            grenze_text = "unter -5"
        else:
            grenze_text = f"{grenze:.3f}"
        print(f"{name:<16} {grenze_text:>13} {max_links:22.6g}")

    # 3) Vorab: Liegt z = h lambda im Stabilitätsgebiet? Danach den echten Fehler messen.
    print()
    print("Aufgabe 3: Vorhersage aus |R(z)| und gemessener Fehler "
          "(Prothero-Robinson, T = 10)")
    print(f"{'Versuch':<13} {'Verfahren':<16} {'lambda':>7} {'h':>6} {'z':>6} "
          f"{'|R(z)|':>9} {'Vorhersage':>11} {'max. Fehler':>12}")
    versuche = [("Instabilität", "Euler explizit", LAMBDA_INSTABIL, H_INSTABIL),
                ("Instabilität", "RK4", LAMBDA_INSTABIL, H_INSTABIL)]
    for name in VERFAHREN:
        versuche.append(("Steifheit", name, LAMBDA_STEIF, H_STEIF))
    ergebnisse = {}
    for versuch, name, lam, h in versuche:
        ts, abweichung, z, betrag = a3_versuch(name, lam, h)
        fehler = np.abs(abweichung)
        ergebnisse[(versuch, name)] = (ts, fehler, betrag, abweichung)
        if betrag <= 1:
            vorhersage = "stabil"
        else:
            vorhersage = "instabil"
        print(f"{versuch:<13} {name:<16} {lam:7.0f} {h:6.3f} {z:6.2f} "
              f"{betrag:9.4f} {vorhersage:>11} {np.max(fehler):12.3e}")

    # 3) Genauigkeit: explizites Euler mit festem h für viele lambda im stabilen Bereich.
    schranke = T_PR * H_GENAU / 2
    max_fehler_genau = []
    for lam in LAMBDA_GENAU:
        ts, abweichung, z, betrag = a3_versuch("Euler explizit", lam, H_GENAU)
        max_fehler_genau.append(np.max(np.abs(abweichung)))
    max_fehler_genau = np.array(max_fehler_genau)
    j_groesster = np.argmax(max_fehler_genau)
    j_kleinster = np.argmin(max_fehler_genau)
    print()
    print(f"Aufgabe 3: Genauigkeit, explizites Euler mit h = {H_GENAU}, "
          f"{len(LAMBDA_GENAU)} Läufe für lambda von {LAMBDA_GENAU[0]:g} "
          f"bis {LAMBDA_GENAU[-1]:g}")
    print(f"  Schranke T h / 2 = {schranke}")
    print(f"  größter Fehler  = {max_fehler_genau[j_groesster]:.3e} "
          f"bei lambda = {LAMBDA_GENAU[j_groesster]:.3f}")
    print(f"  kleinster Fehler = {max_fehler_genau[j_kleinster]:.3e} "
          f"bei lambda = {LAMBDA_GENAU[j_kleinster]:.3f}")
    print(f"  Läufe unter der Schranke: {np.sum(max_fehler_genau <= schranke)} "
          f"von {len(LAMBDA_GENAU)}")

    plotte_stabilitaetsgebiete(re, im, betrag_R,
                               [H_INSTABIL * LAMBDA_INSTABIL, H_STEIF * LAMBDA_STEIF])
    euler = ergebnisse[("Instabilität", "Euler explizit")]
    ts, fehler_euler, R_euler, abweichung_euler = euler
    ts, fehler_rk4, _, abweichung_rk4 = ergebnisse[("Instabilität", "RK4")]
    plotte_instabilitaet(ts, fehler_euler, fehler_rk4, R_euler)
    plotte_instabilitaet_vorzeichen(ts, abweichung_euler, abweichung_rk4)
    steif = {}
    for name in VERFAHREN:
        ts, fehler, _, _ = ergebnisse[("Steifheit", name)]
        steif[name] = (ts, fehler)
    plotte_steifheit(steif)
    plotte_genauigkeit(np.abs(LAMBDA_GENAU), max_fehler_genau)

    # 4) Referenzlösungen mit dem Gauß-Verfahren über etwas mehr als eine Periode.
    A_gauss, b_gauss, c_gauss = task_a.tableau("Gauß")
    A_rk4, b_rk4, c_rk4 = task_a.tableau("RK4")
    print()
    print(f"Aufgabe 4: Van der Pol, Gauß-Referenz mit h = {H_REFERENZ}")
    print(f"{'mu':>5} {'T':>5} {'max |l1|':>10} {'min |l2|':>10} {'Median Quot.':>13} "
          f"{'max Quotient':>13} {'|l1| dort':>10} {'|l2| dort':>10}")
    for mu, T in zip(MU_WERTE, T_PERIODE):
        f, J = van_der_pol(mu)
        N = round(T / H_REFERENZ)
        ts, Y = task_a.loese(f, J, A_gauss, b_gauss, c_gauss, np.array([2.0, 0.0]), T, N)
        Lambda = eigenwerte(J, ts, Y)
        quotient = np.abs(Lambda[:, 0]) / np.abs(Lambda[:, 1])
        j_max = np.argmax(quotient)
        print(f"{mu:5.0f} {T:5.0f} {np.max(np.abs(Lambda[:, 0])):10.4g} "
              f"{np.min(np.abs(Lambda[:, 1])):10.4g} {np.median(quotient):13.4g} "
              f"{quotient[j_max]:13.4g} {np.abs(Lambda[j_max, 0]):10.4g} "
              f"{np.abs(Lambda[j_max, 1]):10.4g}")
        plotte_van_der_pol(mu, ts, Y[:, 0], Lambda)

    # 4) Vorhersage und Probe in den Abschnitten (i) und (ii) für mu = 100.
    f, J = van_der_pol(MU_ABSCHNITT)
    for name, y0_liste, T in ABSCHNITTE:
        y0 = np.array(y0_liste)
        # Referenzgitter T / 2^m mit h <= H_REFERENZ.
        # So liegt jedes gröbere Gitter T / 2^k genau auf dem Referenzgitter.
        m = int(np.ceil(np.log2(T / H_REFERENZ)))
        ts_ref, Y_ref = task_a.loese(f, J, A_gauss, b_gauss, c_gauss, y0, T, 2**m)
        Lambda = eigenwerte(J, ts_ref, Y_ref)
        quotient = np.abs(Lambda[:, 0]) / np.abs(Lambda[:, 1])
        j_max = np.argmax(quotient)
        # h <= 1 heißt N >= T.
        k_min = max(0, int(np.ceil(np.log2(T))))
        print()
        print(f"Aufgabe 4 {name}: mu = {MU_ABSCHNITT:.0f}, y0 = {y0_liste}, T = {T}, "
              f"Referenz mit N = {2**m}")
        print(f"  max |l1| = {np.max(np.abs(Lambda[:, 0])):.4g}, "
              f"min |l2| = {np.min(np.abs(Lambda[:, 1])):.4g}, "
              f"Median Quotient = {np.median(quotient):.4g}")
        print(f"  max Quotient = {quotient[j_max]:.4g} bei t = {ts_ref[j_max]:.4f} "
              f"mit |l1| = {np.abs(Lambda[j_max, 0]):.4g}, "
              f"|l2| = {np.abs(Lambda[j_max, 1]):.4g}")
        print(f"  {'Verfahren':<10} {'N stabil (Vorhersage)':>22} {'N gemessen':>11} "
              f"{'Fehler':>11} {'Fehler bei N/2':>15}")
        for verfahren, A, b, c in [("RK4", A_rk4, b_rk4, c_rk4),
                                   ("Gauß", A_gauss, b_gauss, c_gauss)]:
            N_vorhersage = a4_vorhersage(A, b, c, T, Lambda, k_min, m - 1)
            N_gemessen, fehler, fehler_vorher = a4_kleinstes_n(
                f, J, A, b, c, y0, T, Y_ref[:, 0], k_min, m - 1)
            # nan heißt: Der Lauf ist übergelaufen, also instabil.
            if fehler_vorher is None:
                vorher_text = "-"
            else:
                vorher_text = f"{fehler_vorher:.3e}"
            print(f"  {verfahren:<10} {str(N_vorhersage):>22} {str(N_gemessen):>11} "
                  f"{fehler:11.3e} {vorher_text:>15}")

    print(f"Diagramme gespeichert in: {ORDNER}")
    plt.show()


if __name__ == "__main__":
    main()
