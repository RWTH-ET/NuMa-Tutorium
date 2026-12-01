from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# Pfade definieren & Ordner erstellen

try:
    ORDNER = Path(__file__).resolve().parent
except NameError:
    ORDNER = Path.cwd()

TASK_1 = ORDNER.parent / "Task 1"
TASK_1.mkdir(parents=True, exist_ok=True)

# Helper-Funktion zum Speichern in beiden Ordnern
def speichere_diagramm(dateiname: str):
    plt.savefig(ORDNER / dateiname, dpi=300, bbox_inches='tight')
    plt.savefig(TASK_1 / dateiname, dpi=300, bbox_inches='tight')
    plt.show()

# Basis-Quadraturfunktionen

def gauss_formel(N: int):
    """Gauß-Legendre Knoten und Gewichte auf [-1, 1] via Eigenwertproblem."""
    if N == 1:
        return np.array([0.0]), np.array([2.0])
    k = np.arange(1, N)
    beta = 1.0 / np.sqrt(4.0 - (k ** -2.0))
    J = np.diag(beta, -1) + np.diag(beta, 1)
    evals, evecs = np.linalg.eigh(J)
    w_hat = 2.0 * (evecs[0, :] ** 2)
    return evals, w_hat

def nc_formel(N: int):
    """Newton-Cotes Knoten und Gewichte auf [-1, 1]."""
    if N < 2:
        raise ValueError("Newton-Cotes erfordert N >= 2")
    x_hat = np.linspace(-1.0, 1.0, N)
    w_hat = np.zeros(N)
    # Auswertung der Lagrange-Polynome via Gauß-Quadratur
    xg, wg = gauss_formel(max(60, N + 10))
    for i in range(N):
        li = np.ones_like(xg)
        for j in range(N):
            if j != i:
                li *= (xg - x_hat[j]) / (x_hat[i] - x_hat[j])
        w_hat[i] = np.sum(wg * li)
    return x_hat, w_hat

def transformiere(x_hat, w_hat, a: float, b: float):
    """Transformiert Quadraturknoten/Gewichte von [-1, 1] auf [a, b]."""
    x = a + (b - a) * (x_hat + 1.0) / 2.0
    w = w_hat * (b - a) / 2.0
    return x, w

def summierte_formel(x_hat, w_hat, a: float, b: float, M: int):
    """Summierte Quadraturformel über M Teilintervalle."""
    edges = np.linspace(a, b, M + 1)
    x_list, w_list = [], []
    for i in range(M):
        xi, wi = transformiere(x_hat, w_hat, edges[i], edges[i + 1])
        x_list.append(xi)
        w_list.append(wi)
    return np.concatenate(x_list), np.concatenate(w_list)

def quadratur(y, w):
    """Berechnet Näherungsintegral Q = sum(w_i * y_i)."""
    return np.sum(w * y)

# Physikalisches Modell

def C_kondensator(v):
    return 10.0 / (1.0 + (v / 8.0) ** 2)

def f_kondensator(v):
    return v * C_kondensator(v)

# Exakter Wert W = 320 * ln(3.25) ≈ 377.17027583688925 µJ
W_EXAKT = 320.0 * np.log(13.0 / 4.0)
A_VOLT, B_VOLT = 0.0, 12.0

# Experimente für Aufgabe 5

def experiment_A_offset():
    """Experiment A: Systematischer Offset im Messgerät."""
    offsets = [0.0, 0.05, 0.1, 0.5] # in µF/V oder konstantes Delta
    M_values = np.arange(1, 21)
    
    plt.figure(figsize=(8, 5))
    for delta in offsets:
        errors = []
        for M in M_values:
            x_hat, w_hat = nc_formel(2) # Summierte Trapezregel
            x, w = summierte_formel(x_hat, w_hat, A_VOLT, B_VOLT, M)
            y_gestoert = f_kondensator(x) + delta
            Q_val = quadratur(y_gestoert, w)
            errors.append(abs(Q_val - W_EXAKT))
        plt.semilogy(M_values, errors, 'o-', label=f'Offset $\delta = {delta}$')
    
    plt.xlabel('Anzahl Teilintervalle M (Trapezregel)')
    plt.ylabel('Absoluter Fehler $|Q - W|$ [µJ]')
    plt.title('Aufgabe 5A: Systematischer Offset im Messgerät')
    plt.grid(True, which='both', ls='--')
    plt.legend()
    speichere_diagramm('aufgabe5_expA_offset.png')

def experiment_B_rauschen():
    """Experiment B: Zufälliges Rauschen der Messwerte."""
    sigma_list = [0.0, 0.01, 0.05, 0.1]
    M_values = np.logspace(0.5, 3, 15, dtype=int)
    np.random.seed(42)
    
    plt.figure(figsize=(8, 5))
    for sigma in sigma_list:
        errors = []
        for M in M_values:
            x_hat, w_hat = nc_formel(2)
            x, w = summierte_formel(x_hat, w_hat, A_VOLT, B_VOLT, M)
            rauschen = np.random.normal(0, sigma, size=len(x))
            y_gestoert = f_kondensator(x) + rauschen
            Q_val = quadratur(y_gestoert, w)
            errors.append(abs(Q_val - W_EXAKT))
        plt.loglog(M_values, errors, 'o-', label=f'Rauschen $\sigma = {sigma}$')
    
    plt.xlabel('Anzahl Teilintervalle M (Trapezregel)')
    plt.ylabel('Absoluter Fehler $|Q - W|$ [µJ]')
    plt.title('Aufgabe 5B: Einfluss von zufälligem Rauschen')
    plt.grid(True, which='both', ls='--')
    plt.legend()
    speichere_diagramm('aufgabe5_expB_rauschen.png')

def experiment_C_richardson():
    """Experiment C: Fehlerabschätzung via Richardson-Extrapolation."""
    M_values = 2 ** np.arange(1, 9)
    x_hat, w_hat = nc_formel(2) # Trapezregel
    
    T_h_list = []
    for M in M_values:
        x, w = summierte_formel(x_hat, w_hat, A_VOLT, B_VOLT, M)
        T_h_list.append(quadratur(f_kondensator(x), w))
    
    tatsaechlicher_fehler = [abs(T - W_EXAKT) for T in T_h_list[:-1]]
    geschaetzter_fehler = [abs(T_h_list[i+1] - T_h_list[i]) / 3.0 for i in range(len(T_h_list)-1)]
    
    plt.figure(figsize=(8, 5))
    plt.loglog(M_values[:-1], tatsaechlicher_fehler, 's-', label='Tatsächlicher Fehler $|T(h) - W|$')
    plt.loglog(M_values[:-1], geschaetzter_fehler, 'o--', label='Schätzer $\\frac{|T(h/2) - T(h)|}{3}$')
    
    plt.xlabel('Anzahl Teilintervalle M')
    plt.ylabel('Fehler [µJ]')
    plt.title('Aufgabe 5C: Richardson-Fehlerschätzung ohne exaktes W')
    plt.grid(True, which='both', ls='--')
    plt.legend()
    speichere_diagramm('aufgabe5_expC_richardson.png')

def experiment_D_E_periodisch():
    """Experiment D & E: Periodischer Integrand & Auswirkung unvollständiger Periode."""
    # Integrand: sin^2(2*pi*t) über Periodenbereich
    f_per = lambda t: np.sin(2 * np.pi * t) ** 2
    
    N_range = np.arange(2, 25)
    
    # Exakt über [0, 1] ist Integral = 0.5
    err_trapez_ganz = []
    err_gauss_ganz = []
    
    # Unvollständige Periode [0, 0.85] -> Exakt = 0.425 - sin(3.4*pi)/(8*pi)
    b_part = 0.85
    I_part_exakt = b_part / 2.0 - np.sin(4 * np.pi * b_part) / (8 * np.pi)
    err_trapez_teil = []
    
    for N in N_range:
        # 1. Ganzes Intervall [0, 1]
        x_t, w_t = transformiere(*nc_formel(N), 0.0, 1.0)
        x_g, w_g = transformiere(*gauss_formel(N), 0.0, 1.0)
        err_trapez_ganz.append(abs(quadratur(f_per(x_t), w_t) - 0.5))
        err_gauss_ganz.append(abs(quadratur(f_per(x_g), w_g) - 0.5))
        
        # 2. Teil-Intervall [0, 0.85]
        x_tp, w_tp = transformiere(*nc_formel(N), 0.0, b_part)
        err_trapez_teil.append(abs(quadratur(f_per(x_tp), w_tp) - I_part_exakt))

    plt.figure(figsize=(8, 5))
    plt.semilogy(N_range, err_trapez_ganz, 'o-', label='Trapez (ganze Periode [0,1])')
    plt.semilogy(N_range, err_gauss_ganz, 's-', label='Gauß (ganze Periode [0,1])')
    plt.semilogy(N_range, err_trapez_teil, '^--', label='Trapez (unvollständig [0,0.85])')
    
    plt.xlabel('Anzahl Auswertungen N')
    plt.ylabel('Absoluter Fehler')
    plt.title('Aufgabe 5D/E: Periodische Integranden & Trapezregel')
    plt.grid(True, which='both', ls='--')
    plt.legend()
    speichere_diagramm('aufgabe5_expDE_periodisch.png')

def experiment_F_knick():
    """Experiment F: Nicht-glatter Integrand mit Knick."""
    f_knick = lambda x: np.abs(x - 0.5)
    I_exakt = 0.25 # Integral von |x - 0.5| von 0 bis 1
    
    N_range = np.arange(2, 30)
    err_gauss = []
    err_trapez = []
    
    for N in N_range:
        xg, wg = transformiere(*gauss_formel(N), 0.0, 1.0)
        xt, wt = transformiere(*nc_formel(N), 0.0, 1.0)
        err_gauss.append(abs(quadratur(f_knick(xg), wg) - I_exakt))
        err_trapez.append(abs(quadratur(f_knick(xt), wt) - I_exakt))
        
    plt.figure(figsize=(8, 5))
    plt.loglog(N_range, err_gauss, 's-', label='Gauß-Legendre')
    plt.loglog(N_range, err_trapez, 'o-', label='Newton-Cotes (Trapez/Gl.)')
    
    plt.xlabel('Anzahl Auswertungen N')
    plt.ylabel('Absoluter Fehler')
    plt.title('Aufgabe 5F: Einfluss von Nicht-Glattheit (Knick bei x=0.5)')
    plt.grid(True, which='both', ls='--')
    plt.legend()
    speichere_diagramm('aufgabe5_expF_knick.png')

def experiment_G_eulermaclaurin():
    """Experiment G: Korrektur der Trapezregel nach Euler-Maclaurin."""
    # Ableitung f'(v) = d/dv (v * C(v)) = C(v) + v * C'(v)
    def df_kondensator(v):
        c = C_kondensator(v)
        dc = -20.0 * v / (64.0 * (1.0 + (v / 8.0) ** 2) ** 2)
        return c + v * dc

    M_values = np.arange(1, 30)
    err_trapez = []
    err_em = []
    
    df_a = df_kondensator(A_VOLT)
    df_b = df_kondensator(B_VOLT)
    
    for M in M_values:
        h = (B_VOLT - A_VOLT) / M
        x_hat, w_hat = nc_formel(2)
        x, w = summierte_formel(x_hat, w_hat, A_VOLT, B_VOLT, M)
        
        T_h = quadratur(f_kondensator(x), w)
        T_em = T_h - (h ** 2 / 12.0) * (df_b - df_a)
        
        err_trapez.append(abs(T_h - W_EXAKT))
        err_em.append(abs(T_em - W_EXAKT))
        
    plt.figure(figsize=(8, 5))
    plt.loglog(M_values, err_trapez, 'o-', label='Trapezregel $\\mathcal{O}(h^2)$')
    plt.loglog(M_values, err_em, 's-', label='Euler-Maclaurin Korrigiert $\\mathcal{O}(h^4)$')
    
    plt.xlabel('Anzahl Teilintervalle M')
    plt.ylabel('Absoluter Fehler $|Q - W|$ [µJ]')
    plt.title('Aufgabe 5G: Euler-Maclaurin Korrektur der Trapezregel')
    plt.grid(True, which='both', ls='--')
    plt.legend()
    speichere_diagramm('aufgabe5_expG_eulermaclaurin.png')

# Hauptausführung aller Experimente
if __name__ == "__main__":
    print("Starte Experimente zu Aufgabe 5...")
    experiment_A_offset()
    experiment_B_rauschen()
    experiment_C_richardson()
    experiment_D_E_periodisch()
    experiment_F_knick()
    experiment_G_eulermaclaurin()
    print("Alle Experimente erfolgreich ausgeführt und Diagramme gespeichert.")