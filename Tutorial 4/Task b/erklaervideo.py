"""Erklärvideo zu Tutorial 4, Task b (Aufgaben 3 und 4): Wann ist ein Problem steif?

Das Video erklärt die Theorie und die konkreten Versuche aus Task b und wiederholt vorher
die Teile aus Task a, auf denen Task b aufbaut. Alle Kurven und fast alle Zahlen rechnet
dieses Skript mit den Funktionen aus Task a und Task b selbst nach.

Gebaut mit Manim Community 0.22. Die Formeln setzt matplotlib-Mathtext, LaTeX ist nicht nötig.
Aufruf aus dem Repo-Root mit einer Python-Umgebung, die manim, numpy und matplotlib enthält:

    python "Tutorial 4/Task b/erklaervideo.py"              1080p, schreibt erklaervideo.mp4
    python "Tutorial 4/Task b/erklaervideo.py" --vorschau   480p, schreibt erklaervideo_vorschau.mp4
"""
import hashlib
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import av
import contourpy
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from manim import *


matplotlib.use("Agg")
plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["mathtext.fontset"] = "cm"

ORDNER = Path(__file__).resolve().parent
ZWISCHENABLAGE = Path(tempfile.gettempdir()) / "numa_t4b_erklaervideo"
SCHRIFT = "Segoe UI"
FORMEL_MASSSTAB = 0.00036  # Mathtext-SVG-Einheiten pro Schriftgrad, passend zu Manim-Text.

# Ergebnisse aus Aufgabe 4 (i) und (ii), aus dem Lauf von main.py vom 04.12.2026.
# Sie brauchen Referenzlösungen mit bis zu 65.536 Gauß-Schritten und werden hier nicht neu gerechnet.
ABSCHNITT_I = {"RK4 stabil": 8192, "RK4 genau": 8192, "Gauß genau": 64}
ABSCHNITT_II = {"RK4 stabil": 64, "RK4 genau": 128, "Gauß genau": 128}

# Sprecher: eine Tondatei pro Abschnitt in sprecher/<schluessel>.mp3. Fehlt eine Datei,
# läuft das Video an dieser Stelle stumm weiter.
SPRECHER_ORDNER = ORDNER / "sprecher"
SPRECHTEXT = {
    "t0": "Wann ist ein Problem steif? Darum geht es in Task b von Tutorial 4. Erst "
          "wiederholen wir, was wir aus Task a brauchen. Dann klären wir, was "
          "Stabilität heißt, und rechnen die Aufgaben 3 und 4 durch.",
    "t1_awp": "Ein Anfangswertproblem ist eine Änderungsregel plus Startwert, hier y "
              "Strich gleich t Quadrat mal Sinus y, mit Startwert 2.",
    "t1_euler": "Euler schaut einmal auf die Steigung und geht dann geradeaus. Das "
                "liegt deutlich daneben.",
    "t1_rk3": "Runge-Kutta schaut an mehreren Stellen nach der Steigung und mittelt. "
              "Das RK3 aus A 3 ist so etwa dreimal genauer.",
    "t1_system": "Trick aus A 1: Jede Ableitung bekommt einen Namen, hier die "
                 "Geschwindigkeit v. So wird zweite Ordnung zu einem System erster "
                 "Ordnung.",
    "t1_schritt": "Ein Runge-Kutta-Schritt berechnet Stufen k i, Steigungen an "
                  "Zwischenstellen. Die Zahlen dazu stehen im Butcher-Tableau.",
    "t1_tableau": "Bei RK4 stehen auf und über der Diagonalen nur Nullen: Jede Stufe "
                  "braucht nur frühere, das ist explizit. Bei Gauß hängen die Stufen "
                  "voneinander ab, das ist implizit, und das Newton-Verfahren löst sie "
                  "in jedem Schritt.",
    "t1_verfahren": "Task b vergleicht sechs Verfahren, drei explizite und drei "
                    "implizite.",
    "t2_test": "Für die Stabilität nehmen wir die Testgleichung y Strich gleich Lambda "
               "y, mit negativem Lambda.",
    "t2_euler": "Ein Euler-Schritt macht daraus: 1 plus h Lambda, mal y.",
    "t2_R": "Bei jedem Runge-Kutta-Verfahren ist ein Schritt eine Multiplikation mit R "
            "von z, mit z gleich h mal Lambda.",
    "t2_fehler": "Damit wird auch jeder alte Fehler multipliziert. Bei 0,5 stirbt er "
                 "aus, bei 1,5 wird aus einem Hundertstel nach 40 Schritten über "
                 "100.000.",
    "t2_formeln": "Beim expliziten Euler ist R gleich 1 plus z, beim impliziten 1 durch"
                  " 1 minus z. Stabil heißt: Betrag von R höchstens 1.",
    "t2_explizit": "Bei expliziten Verfahren ist R ein Polynom und wächst für große z. "
                   "Das Gebiet ist nur eine Insel, auf der reellen Achse bis minus 2, "
                   "bei RK4 bis etwa minus 2,8.",
    "t2_implizit": "Bei impliziten Verfahren ist R ein Bruch und bleibt in der ganzen "
                   "linken Halbebene höchstens 1. Solche Verfahren heißen A-stabil.",
    "t2_kreuze": "Die grauen Kreuze bei minus 2,5 und minus 5 testen wir gleich in "
                 "Aufgabe 3.",
    "t3_pr": "Aufgabe 3: die Prothero-Robinson-Gleichung. Mit Startwert 1 ist die "
             "Lösung immer Kosinus t. Abweichungen klingen ab, Lambda bestimmt nur das "
             "Tempo.",
    "t3_fehler": "Der Fehler am Ende sammelt die lokalen Fehler Tau aller Schritte. R "
                 "steht für die Stabilität, Tau für die Genauigkeit. Ist R höchstens 1,"
                 " bleibt der Euler-Fehler unter T mal h halbe.",
    "t3_v1": "Versuch 1: z gleich minus 2,5. Für Euler ist der Betrag von R 1,5, für "
             "RK4 etwa 0,65. Euler wächst als Gerade bis über 100.000, RK4 bleibt bei "
             "wenigen Hundertsteln.",
    "t3_dusche": "Warum schaukelt Euler? Wie bei einer Dusche, die schnell reagiert: "
                 "Ist es zu heiß, drehst du zu weit Richtung kalt, dann zu weit zurück,"
                 " und alles schaukelt sich auf. Genau das macht R gleich minus 1,5. "
                 "Ein implizites Verfahren schaut, wo das Wasser nach dem Drehen "
                 "landet.",
    "t3_v2": "Versuch 2: z gleich minus 5, außerhalb aller expliziten Gebiete. Euler, "
             "Heun und RK4 explodieren, die impliziten Verfahren bleiben stabil und "
             "genau.",
    "t3_v3": "Versuch 3: Euler mit h gleich 0,01 bis Lambda minus 200. Solange z im "
             "Stabilitätsgebiet liegt, bleibt der Fehler weit unter der Schranke.",
    "t3_kern": "Das ist der Kern: Steif heißt, die Stabilität begrenzt die "
               "Schrittweite, nicht die Genauigkeit.",
    "t4_system": "Aufgabe 4: der Van-der-Pol-Oszillator als System, dazu seine Jacobi-"
                 "Matrix, also die Ableitung von f nach y.",
    "t4_lokal": "Kleine Abweichungen gehorchen ungefähr w Strich gleich J mal w. Die "
                "Eigenwerte von J spielen also lokal die Rolle von Lambda.",
    "t4_quotient": "Der Steifheitsquotient teilt den größten Eigenwertbetrag durch den "
                   "kleinsten.",
    "t4_mu1": "Bei Mü gleich 1 schwingt es weich, der große Eigenwert bleibt unter 3. "
              "Der Quotient springt nur kurz hoch, wenn der kleine Eigenwert durch null"
              " läuft. Keine Steifheit.",
    "t4_mu100": "Bei Mü gleich 100 wechseln langsame Äste und kurze Sprünge. Auf den "
                "langsamen Ästen liegt der große Eigenwert bei rund 300, obwohl sich x "
                "kaum ändert: steif.",
    "t4_tabelle": "Der größte Quotient ist in beiden Fällen riesig, weil der kleine "
                  "Eigenwert durch null läuft. Das allein sagt nichts.",
    "t4_rechnung": "Wie klein muss h für RK4 sein? Bei Mü gleich 1 etwa 0,94. Bei Mü "
                   "gleich 100 nur 0,0093, also über 5000 Schritte für die Länge 50, "
                   "als Zweierpotenz 8192.",
    "t4_balken": "Gemessen braucht Gauß im langsamen Abschnitt 64 Schritte, RK4 8192. "
                 "Im Sprung brauchen beide 128: Dort begrenzt die Genauigkeit h, und "
                 "der billigere explizite Schritt gewinnt.",
    "t5": "Kurz gesagt: Stabilität hängt nur von z gleich h Lambda ab. Steif ist ein "
          "Problem, wenn die Stabilität und nicht die Genauigkeit die Schrittweite "
          "begrenzt. Und ein großer Quotient warnt nur, wenn ein großer Eigenwert "
          "dahintersteckt.",
}

# Farben aus Tutorial 4/graphguide.md (tab-Farben als Hex-Werte für Manim).
FARBE_SCHRANKE = "#808080"
FARBE_Y = "#1f77b4"
FARBE_RK3 = "#d62728"
FARBE_EULER = "#9467bd"
FARBE_HEUN = "#8c564b"
FARBE_RK4 = "#e377c2"
FARBE_EULER_IMPLIZIT = "#bcbd22"
FARBE_CRANK_NICOLSON = "#17becf"
FARBE_GAUSS = "#000080"
FARBE_LAMBDA1 = "#ff00ff"
FARBE_LAMBDA2 = "#008080"
FARBE_QUOTIENT = "#b8860b"
STIL = {
    "Euler explizit": (FARBE_EULER, False),
    "Heun": (FARBE_HEUN, False),
    "RK4": (FARBE_RK4, False),
    "Euler implizit": (FARBE_EULER_IMPLIZIT, True),
    "Crank-Nicolson": (FARBE_CRANK_NICOLSON, True),
    "Gauß": (FARBE_GAUSS, True),
}

# Farben des Videos selbst, ohne Bedeutung im Sinne der graphguide.
HINTERGRUND = "#FAFAF7"
TEXTFARBE = "#222222"
GRAU_TEXT = "#666666"
GITTER = "#DDDDDD"
KASTEN = "#EAF1F8"

# Task b laden; dabei lädt Task b selbst den Runge-Kutta-Schritt aus Task a.
# Der Dateipfad umgeht die Leerzeichen im Ordnernamen; main() wird nicht gestartet.
spec = importlib.util.spec_from_file_location("task_b", ORDNER / "main.py")
task_b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task_b)
task_a = task_b.task_a


def komma(wert, stellen):
    """Schreibe eine Zahl mit fester Stellenzahl und Dezimalkomma."""
    return f"{wert:.{stellen}f}".replace(".", ",")


def tausender(wert):
    """Schreibe eine Zahl mit zwei Nachkommastellen, Tausenderpunkt und Dezimalkomma."""
    return f"{wert:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def wiss_tex(wert):
    """Schreibe eine Zahl als Mathtext in der Form 1,4 · 10^5."""
    exponent = int(np.floor(np.log10(abs(wert))))
    mantisse = wert / 10.0**exponent
    return komma(mantisse, 1).replace(",", "{,}") + r"\cdot10^{" + str(exponent) + "}"


def formel(tex, groesse=34, farbe=TEXTFARBE):
    """Setze eine Formel mit matplotlib-Mathtext und lade sie als Vektorgrafik."""
    ZWISCHENABLAGE.mkdir(parents=True, exist_ok=True)
    name = hashlib.md5(tex.encode("utf-8")).hexdigest() + ".svg"
    datei = ZWISCHENABLAGE / name
    if not datei.exists():
        fig = plt.figure(figsize=(0.01, 0.01))
        fig.text(0, 0, f"${tex}$", fontsize=40, color="black")
        fig.savefig(datei, format="svg", transparent=True, bbox_inches="tight",
                    pad_inches=0.0)
        plt.close(fig)
    bild = SVGMobject(str(datei), height=None)
    bild.scale(FORMEL_MASSSTAB * groesse)
    bild.set_color(farbe)
    return bild


def text(inhalt, groesse=30, farbe=TEXTFARBE, fett=False):
    """Erzeuge einen Textbaustein in der Schrift des Videos."""
    if fett:
        return Text(inhalt, font=SCHRIFT, font_size=groesse, color=farbe, weight=BOLD)
    return Text(inhalt, font=SCHRIFT, font_size=groesse, color=farbe)


def zeile(*teile, groesse=30, farbe=TEXTFARBE):
    """Setze Text und Formeln nebeneinander; Formeln beginnen mit einem $."""
    bausteine = VGroup()
    for teil in teile:
        if teil.startswith("$"):
            # Satzzeichen hinter dem schließenden $ wandern mit in die Formel.
            ende = teil.index("$", 1)
            bausteine.add(formel(teil[1:ende] + teil[ende + 1:], groesse * 1.15, farbe))
        else:
            bausteine.add(text(teil, groesse, farbe))
    bausteine.arrange(RIGHT, buff=0.14)
    return bausteine


def absatz(*zeilen, abstand=0.28):
    """Stapele Zeilen linksbündig untereinander."""
    return VGroup(*zeilen).arrange(DOWN, aligned_edge=LEFT, buff=abstand)


def einfach_erklaert(*zeilen):
    """Baue den Kasten „Einfach erklärt“ um einige Zeilen."""
    kopf = text("Einfach erklärt", 28, fett=True)
    inhalt = absatz(kopf, *zeilen, abstand=0.22)
    rahmen = SurroundingRectangle(inhalt, color=FARBE_Y, fill_color=KASTEN,
                                  fill_opacity=1, buff=0.3, corner_radius=0.15,
                                  stroke_width=2)
    return VGroup(rahmen, inhalt)


def ueberschrift(szene, inhalt):
    """Zeige die Überschrift eines Abschnitts oben links."""
    titel = text(inhalt, 40, fett=True).to_corner(UL, buff=0.45)
    linie = Line(titel.get_corner(DL), titel.get_corner(DR), color=FARBE_Y,
                 stroke_width=3).shift(0.12 * DOWN)
    gruppe = VGroup(titel, linie)
    szene.play(FadeIn(titel, shift=0.2 * RIGHT), Create(linie), run_time=0.8)
    return gruppe


def tondauer(datei):
    """Gib die Länge einer Tondatei in Sekunden zurück."""
    with av.open(str(datei)) as container:
        return container.duration / av.time_base


def sprich(szene, schluessel):
    """Starte den Sprecher für einen Abschnitt, sobald der vorige fertig ist."""
    datei = SPRECHER_ORDNER / f"{schluessel}.mp3"
    if not datei.exists():
        return
    ausreden(szene, nachlauf=0.25)
    # Direkt an den File-Writer: scene.add_sound verwirft den Ton, wenn die
    # Animation davor aus dem Cache kam (Manim 0.22).
    szene.renderer.file_writer.add_sound(str(datei), szene.time)
    szene.ton_ende = szene.time + tondauer(datei)


def ausreden(szene, nachlauf=0.6):
    """Warte, bis der Sprecher fertig ist, plus eine kurze Pause."""
    rest = getattr(szene, "ton_ende", 0.0) + nachlauf - szene.time
    if rest > 0.05:
        szene.wait(rest)


def leeren(szene):
    """Warte auf den Sprecher und blende dann alles aus, was gerade zu sehen ist."""
    ausreden(szene)
    if szene.mobjects:
        szene.play(*[FadeOut(m) for m in szene.mobjects], run_time=0.6)


def tabelle(zeilen, spalten_breiten, zeilen_hoehe=0.55, groesse=26):
    """Setze eine Tabelle aus Text- und Formelzellen, die erste Zeile ist der Kopf."""
    gruppe = VGroup()
    for z, inhalt in enumerate(zeilen):
        x = 0.0
        zeile_mob = VGroup()
        for s, zelle in enumerate(inhalt):
            if isinstance(zelle, str):
                zelle = zeile(zelle, groesse=groesse,
                              farbe=GRAU_TEXT if z == 0 else TEXTFARBE)
            zelle.move_to([x + spalten_breiten[s] / 2, -z * zeilen_hoehe, 0])
            zeile_mob.add(zelle)
            x += spalten_breiten[s]
        gruppe.add(zeile_mob)
    linie = Line([0, -0.5 * zeilen_hoehe, 0], [sum(spalten_breiten), -0.5 * zeilen_hoehe, 0],
                 color=GRAU_TEXT, stroke_width=1.5)
    gruppe.add(linie)
    return gruppe


def matrix(eintraege, groesse=32, spalten_abstand=0.6, zeilen_abstand=0.25):
    """Setze eine Matrix oder einen Vektor aus Mathtext-Einträgen mit runden Klammern."""
    zellen = [[formel(e, groesse) for e in reihe] for reihe in eintraege]
    raster = VGroup(*[m for reihe in zellen for m in reihe])
    raster.arrange_in_grid(rows=len(eintraege), cols=len(eintraege[0]),
                           buff=(spalten_abstand, zeilen_abstand))
    hoehe = raster.height + 0.25
    links = Arc(radius=hoehe, start_angle=PI - 0.25, angle=0.5, color=TEXTFARBE,
                stroke_width=2.5)
    links.stretch_to_fit_height(hoehe).next_to(raster, LEFT, buff=0.12)
    rechts = links.copy().flip(UP).next_to(raster, RIGHT, buff=0.12)
    return VGroup(links, raster, rechts)


def butcher(c, A, b, groesse=30, grau_oben=False):
    """Setze ein Butcher-Tableau; grau_oben graut die Nullen auf und über der Diagonalen."""
    s = len(b)
    zellen = VGroup()
    for i in range(s + 1):
        for j in range(s + 1):
            if i < s and j == 0:
                eintrag = formel(c[i], groesse)
            elif i < s:
                farbe = GRAU_TEXT if (grau_oben and j - 1 >= i) else TEXTFARBE
                eintrag = formel(A[i][j - 1], groesse, farbe)
            elif j == 0:
                eintrag = Square(0.1, stroke_opacity=0)
            else:
                eintrag = formel(b[j - 1], groesse)
            zellen.add(eintrag)
    zellen.arrange_in_grid(rows=s + 1, cols=s + 1, buff=(0.45, 0.2))
    # Die Striche liegen mittig zwischen der c-Spalte und A sowie zwischen A und b.
    spalte_c = [zellen[i * (s + 1)] for i in range(s)]
    spalte_1 = [zellen[i * (s + 1) + 1] for i in range(s + 1)]
    zeilen_a = [zellen[i] for i in range(s * (s + 1))]
    zeile_b = [zellen[i] for i in range(s * (s + 1), (s + 1) * (s + 1))]
    x_strich = (max(m.get_right()[0] for m in spalte_c)
                + min(m.get_left()[0] for m in spalte_1)) / 2
    y_strich = (min(m.get_bottom()[1] for m in zeilen_a)
                + max(m.get_top()[1] for m in zeile_b)) / 2
    oben = zellen.get_top()[1] + 0.1
    unten = zellen.get_bottom()[1] - 0.1
    senkrecht = Line([x_strich, oben, 0], [x_strich, unten, 0], color=TEXTFARBE, stroke_width=2)
    waagrecht = Line([zellen.get_left()[0] - 0.1, y_strich, 0],
                     [zellen.get_right()[0] + 0.1, y_strich, 0], color=TEXTFARBE, stroke_width=2)
    return VGroup(zellen, senkrecht, waagrecht)


def achsen(x_bereich, y_bereich, breite, hoehe):
    """Erzeuge ein Achsenkreuz ohne Zahlen; Beschriftungen setzt beschrifte()."""
    # Manim legt die x-Achse auf y = 0. Damit sie unten liegt, beginnt der y-Bereich
    # intern bei 0, und ort() rechnet den Versatz wieder heraus.
    unten, oben, schritt = y_bereich
    ax = Axes(x_range=x_bereich, y_range=[0, oben - unten, schritt], x_length=breite,
              y_length=hoehe, tips=False,
              axis_config={"color": TEXTFARBE, "stroke_width": 2, "include_ticks": True,
                           "tick_size": 0.05})
    ax.y_versatz = unten
    return ax


def ort(ax, x, y):
    """Rechne einen Datenpunkt (x, y) in einen Punkt im Bild um."""
    return ax.c2p(x, y - ax.y_versatz)


def beschrifte(ax, x_marken, y_marken, x_name=None, y_name=None, groesse=20):
    """Schreibe Zahlen an die Achsen; Marken sind Paare (Wert, Text oder $Formel$)."""
    gruppe = VGroup()
    for wert, inhalt in x_marken:
        marke = zeile(inhalt, groesse=groesse).next_to(ax.c2p(wert, ax.y_range[0]), DOWN, 0.15)
        gruppe.add(marke)
    for wert, inhalt in y_marken:
        marke = zeile(inhalt, groesse=groesse).next_to(ort(ax, ax.x_range[0], wert), LEFT, 0.15)
        gruppe.add(marke)
    if x_name is not None:
        gruppe.add(zeile(x_name, groesse=groesse + 2).next_to(ax.x_axis, DOWN, 0.5))
    if y_name is not None:
        name = zeile(y_name, groesse=groesse + 2).rotate(PI / 2)
        gruppe.add(name.next_to(ax.y_axis, LEFT, 0.75))
    return gruppe


def kurve(ax, xs, ys, farbe, gestrichelt=False, breite=3.0):
    """Zeichne eine Messkurve als Polygonzug in die Achsen."""
    punkte = [ort(ax, x, y) for x, y in zip(xs, ys)]
    linie = VMobject(color=farbe, stroke_width=breite)
    linie.set_points_as_corners(punkte)
    if gestrichelt:
        return DashedVMobject(linie, num_dashes=max(10, len(punkte) // 3), dashed_ratio=0.55)
    return linie


def log10_sicher(werte, untergrenze):
    """Bilde log10 und schneide Nullen und sehr kleine Werte an der Untergrenze ab."""
    werte = np.maximum(np.abs(np.asarray(werte, dtype=float)), 10.0**untergrenze)
    return np.log10(werte)


def stabilitaetsfunktion_gitter(name, Z):
    """Werte R(z) = 1 + z b^T (I - zA)^(-1) 1 für ein ganzes Gitter auf einmal aus."""
    # Das ist genau der eine Schritt mit h = 1 für y' = z y aus Task b, nur ohne Newton.
    A, b, c = task_b.tableau(name)
    s = len(b)
    z = Z.ravel()
    M = np.eye(s)[None, :, :] - z[:, None, None] * A[None, :, :]
    k = np.linalg.solve(M, np.ones((len(z), s, 1), dtype=complex))
    R = 1 + z * (k[:, :, 0] @ b)
    return R.reshape(Z.shape)


def stabilitaets_ebene(namen, breite=5.6):
    """Zeichne die z-Ebene mit den Stabilitätsgebieten der genannten Verfahren."""
    ebene = NumberPlane(x_range=[-5, 3, 1], y_range=[-4, 4, 1], x_length=breite,
                        y_length=breite,
                        background_line_style={"stroke_color": GITTER, "stroke_width": 1},
                        axis_config={"color": TEXTFARBE, "stroke_width": 2})
    re = np.linspace(-5, 3, 400)
    im = np.linspace(-4, 4, 400)
    RE, IM = np.meshgrid(re, im)
    flaechen = Group()
    raender = VGroup()
    for name in namen:
        farbe, implizit = STIL[name]
        betrag = np.abs(stabilitaetsfunktion_gitter(name, RE + 1j * IM))
        rgb = (np.array(color_to_rgb(farbe)) * 255).astype(np.uint8)
        bild = np.zeros((len(im), len(re), 4), dtype=np.uint8)
        bild[:, :, :3] = rgb
        # Zeile 0 des Bildes ist oben, also Im z = 4.
        # Die impliziten Gebiete überlappen fast vollständig, deshalb blasser.
        deckkraft = 30 if implizit else 55
        bild[:, :, 3] = np.where(betrag[::-1, :] <= 1, deckkraft, 0)
        flaeche = ImageMobject(bild)
        flaeche.stretch_to_fit_width(breite).stretch_to_fit_height(breite)
        flaeche.move_to(ebene.c2p(-1, 0))
        flaechen.add(flaeche)
        linien = contourpy.contour_generator(re, im, betrag).lines(1.0)
        rand_verfahren = VGroup()
        for punkte in linien:
            rand = VMobject(color=farbe, stroke_width=3)
            rand.set_points_as_corners([ebene.c2p(x, y) for x, y in punkte])
            if implizit:
                rand = DashedVMobject(rand, num_dashes=max(8, len(punkte) // 6))
            rand_verfahren.add(rand)
        raender.add(rand_verfahren)
    zahlen = VGroup()
    for x in [-4, -2, 2]:
        zahlen.add(text(f"{x}".replace("-", "−"), 18).next_to(ebene.c2p(x, 0), DOWN, 0.08))
    for y in [-2, 2]:
        zahlen.add(text(f"{y}i".replace("-", "−"), 18).next_to(ebene.c2p(0, y), RIGHT, 0.08))
    namen_achsen = VGroup(
        formel(r"\mathrm{Re}\,z", 22).next_to(ebene.c2p(3, 0), UP, 0.1).shift(0.35 * LEFT),
        formel(r"\mathrm{Im}\,z", 22).next_to(ebene.c2p(0, 4), RIGHT, 0.1).shift(0.2 * DOWN))
    return ebene, flaechen, raender, VGroup(zahlen, namen_achsen)


def legende(namen, groesse=22):
    """Zeige für jedes Verfahren ein kurzes Linienstück in seiner Farbe und Linienart."""
    eintraege = VGroup()
    for name in namen:
        farbe, implizit = STIL[name]
        strich = Line(ORIGIN, 0.6 * RIGHT, color=farbe, stroke_width=4)
        if implizit:
            strich = DashedLine(ORIGIN, 0.6 * RIGHT, color=farbe, stroke_width=4,
                                dash_length=0.1)
        eintraege.add(VGroup(strich, text(name, groesse)).arrange(RIGHT, buff=0.15))
    return eintraege.arrange(DOWN, aligned_edge=LEFT, buff=0.15)


def teil_titel(szene):
    """Titelbild mit Fahrplan."""
    titel = text("Wann ist ein Problem steif?", 60, fett=True)
    unterzeile = text("Tutorium Numerische Mathematik · Tutorial 4, Task b (Aufgaben 3 und 4)",
                      26, GRAU_TEXT)
    kopf = VGroup(titel, unterzeile).arrange(DOWN, buff=0.3).to_edge(UP, buff=0.9)
    sprich(szene, "t0")
    szene.play(Write(titel), run_time=1.5)
    szene.play(FadeIn(unterzeile, shift=0.2 * UP))
    plan = absatz(
        text("1   Was wir aus Task a brauchen: Anfangswertproblem und Runge-Kutta", 28),
        text("2   Stabilität: Testgleichung, R(z) und Stabilitätsgebiet", 28),
        text("3   Aufgabe 3: die Prothero-Robinson-Gleichung", 28),
        text("4   Aufgabe 4: der Van-der-Pol-Oszillator", 28),
        text("5   Kurz gesagt", 28),
        abstand=0.32).next_to(kopf, DOWN, buff=0.9)
    szene.play(LaggedStart(*[FadeIn(z, shift=0.2 * RIGHT) for z in plan], lag_ratio=0.3),
               run_time=2.5)
    szene.wait(4)
    leeren(szene)


def teil_grundlagen(szene):
    """Teil 1: Anfangswertproblem, Euler gegen Runge-Kutta, System, Butcher-Tableau."""
    sprich(szene, "t1_awp")
    kopf = ueberschrift(szene, "1 · Was wir aus Task a brauchen")

    # Anfangswertproblem mit dem Beispiel aus A-2.
    erklaerung = absatz(
        text("Ein Anfangswertproblem besteht aus", 28),
        text("einer Änderungsregel und einem Startwert:", 28),
        formel(r"y\,'(t)=f\,(t,y(t)),\qquad y(0)=y_0", 36),
        text("Beispiel aus Aufgabe A-2:", 28, GRAU_TEXT),
        formel(r"y\,'=t^2\sin y,\qquad y(0)=2", 36),
        abstand=0.3).to_corner(UL, buff=0.5).shift(1.1 * DOWN)
    szene.play(FadeIn(erklaerung[:3], shift=0.2 * DOWN), run_time=1.2)
    szene.wait(2.5)
    szene.play(FadeIn(erklaerung[3:], shift=0.2 * DOWN))

    ax = achsen([0, 2, 0.5], [1.8, 3.4, 0.4], 5.0, 3.6).to_edge(RIGHT, buff=0.5).shift(0.5 * DOWN)
    marken = beschrifte(ax, [(0, "0"), (1, "1"), (2, "2")],
                        [(2.0, "2"), (2.6, "2,6"), (3.2, "3,2")], "Zeit t", "$y$")
    t_fein = np.linspace(0, 2, 200)
    exakt = kurve(ax, t_fein, task_a.y_exakt_a2(t_fein), FARBE_SCHRANKE, gestrichelt=True)
    szene.play(Create(ax), FadeIn(marken), run_time=1)
    szene.play(Create(exakt), run_time=1.5)
    exakt_name = text("exakte Lösung", 20, FARBE_SCHRANKE).next_to(ort(ax, 1.25, 3.25), UP, 0.05)
    szene.play(FadeIn(exakt_name))

    # Euler mit vier Schritten: an jedem Punkt die Steigung nehmen und geradeaus gehen.
    t_euler, y_euler = task_a.loese_awp(task_a.f_a2, 2.0, 2.0, 4, [[0.0]], [1.0], [0.0])
    sprich(szene, "t1_euler")
    euler_text = absatz(
        zeile("$h=0{,}5$", "Euler: einmal die Steigung ansehen,", groesse=24),
        text("dann geradeaus bis zum nächsten Schritt.", 24),
        abstand=0.12).next_to(erklaerung, DOWN, buff=0.5, aligned_edge=LEFT)
    euler_text[0][1].set_color(FARBE_EULER)
    szene.play(FadeIn(euler_text))
    euler_punkte = VGroup(Dot(ort(ax, 0, 2.0), radius=0.07, color=FARBE_EULER))
    szene.play(FadeIn(euler_punkte[0]))
    for j in range(4):
        stueck = Line(ort(ax, t_euler[j], y_euler[j]), ort(ax, t_euler[j + 1], y_euler[j + 1]),
                      color=FARBE_EULER, stroke_width=3)
        punkt = Dot(ort(ax, t_euler[j + 1], y_euler[j + 1]), radius=0.07, color=FARBE_EULER)
        szene.play(Create(stueck), FadeIn(punkt), run_time=0.7)
        euler_punkte.add(stueck, punkt)
    szene.wait(1.5)

    # Dasselbe mit dem RK3-Verfahren aus A-3 (Simpson-Regel).
    A3, b3, c3 = task_a.a3_simpson_tableau()
    A3 = [[float(a) for a in reihe] for reihe in A3]
    b3 = [float(x) for x in b3]
    c3 = [float(x) for x in c3]
    t_rk3, y_rk3 = task_a.loese_awp(task_a.f_a2, 2.0, 2.0, 4, A3, b3, c3)
    sprich(szene, "t1_rk3")
    rk_text = absatz(
        text("Runge-Kutta (RK3 aus A-3): die Steigung an", 24, FARBE_RK3),
        text("mehreren Stellen ansehen und geschickt mitteln.", 24),
        abstand=0.12).next_to(euler_text, DOWN, buff=0.35, aligned_edge=LEFT)
    rk_punkte = VGroup(*[Square(0.13, color=FARBE_RK3, fill_opacity=1).rotate(PI / 4)
                         .move_to(ort(ax, t, y)) for t, y in zip(t_rk3, y_rk3)])
    rk_linie = kurve(ax, t_rk3, y_rk3, FARBE_RK3)
    szene.play(FadeIn(rk_text))
    szene.play(Create(rk_linie), LaggedStart(*[FadeIn(p) for p in rk_punkte], lag_ratio=0.3),
               run_time=2)
    fehler_euler = abs(y_euler[-1] - task_a.y_exakt_a2(2.0))
    fehler_rk3 = abs(y_rk3[-1] - task_a.y_exakt_a2(2.0))
    vergleich = zeile(f"Fehler bei t = 2:   Euler {komma(fehler_euler, 2)},",
                      f"RK3 {komma(fehler_rk3, 3)}", groesse=22)
    vergleich.next_to(ax, DOWN, buff=1.0)
    szene.play(FadeIn(vergleich))
    szene.wait(4)
    leeren(szene)

    # Höhere Ableitungen werden zu einem System erster Ordnung (Idee aus A-1).
    sprich(szene, "t1_system")
    kopf = ueberschrift(szene, "1 · Aus zweiter Ordnung wird ein System")
    satz = absatz(
        text("Löser verstehen nur erste Ableitungen. Der Trick aus A-1:", 28),
        text("Jede Ableitung bekommt einen eigenen Namen.", 28),
        abstand=0.2).next_to(kopf, DOWN, buff=0.6, aligned_edge=LEFT)
    szene.play(FadeIn(satz))
    vdp = formel(r"x\,''-\mu\,(1-x^2)\,x\,'+x=0", 40).next_to(satz, DOWN, buff=0.5)
    vdp.set_x(0)
    vdp_name = text("Van-der-Pol-Oszillator (Aufgabe 4)", 24, GRAU_TEXT).next_to(vdp, DOWN, 0.25)
    szene.play(Write(vdp), FadeIn(vdp_name), run_time=1.5)
    szene.wait(1.5)
    neu = formel(r"v=x\,'", 40).next_to(vdp_name, DOWN, buff=0.35)
    szene.play(FadeIn(neu, shift=0.2 * DOWN))
    links = matrix([["x"], ["v"]], 38)
    strich = formel("'", 40).next_to(links, RIGHT, 0.05).align_to(links, UP)
    gleich = formel("=", 40)
    rechts = matrix([["v"], [r"\mu\,(1-x^2)\,v-x"]], 38)
    system = VGroup(VGroup(links, strich), gleich, rechts).arrange(RIGHT, buff=0.3)
    VGroup(neu.generate_target(), system).arrange(RIGHT, buff=1.2).next_to(
        vdp_name, DOWN, buff=0.45)
    neu.move_to(neu.target)
    szene.play(FadeIn(system, shift=0.2 * DOWN), run_time=1.2)
    kurz = zeile("Kurz:", "$y\\,'=f_\\mu(y)$", "mit", "$y=(x,\\,v)$", groesse=28)
    kurz.next_to(system, DOWN, buff=0.35)
    szene.play(FadeIn(kurz))
    szene.wait(4)
    leeren(szene)

    # Ein Runge-Kutta-Schritt und das Butcher-Tableau.
    sprich(szene, "t1_schritt")
    kopf = ueberschrift(szene, "1 · Ein Runge-Kutta-Schritt")
    schritt = formel(r"k_i=f\left(t_j+c_ih,\;y_j+h\sum_{n=1}^{s}a_{in}k_n\right),\qquad"
                     r"y_{j+1}=y_j+h\sum_{i=1}^{s}b_ik_i", 34)
    schritt.next_to(kopf, DOWN, buff=0.55).set_x(0)
    deutung = absatz(
        zeile("Die Stufen", "$k_i$", "sind Steigungen an Zwischenstellen.", groesse=24),
        zeile("Die Zahlen", r"$a_{in},\,b_i,\,c_i$", "stehen im Butcher-Tableau.", groesse=24),
        abstand=0.12)
    deutung.next_to(schritt, DOWN, buff=0.35).set_x(0)
    szene.play(Write(schritt), run_time=2)
    szene.play(FadeIn(deutung))
    szene.wait(3)

    w = r"\frac{\sqrt{3}}{6}"
    rk4 = butcher(["0", r"\frac{1}{2}", r"\frac{1}{2}", "1"],
                  [["0", "0", "0", "0"], [r"\frac{1}{2}", "0", "0", "0"],
                   ["0", r"\frac{1}{2}", "0", "0"], ["0", "0", "1", "0"]],
                  [r"\frac{1}{6}", r"\frac{1}{3}", r"\frac{1}{3}", r"\frac{1}{6}"],
                  28, grau_oben=True)
    gauss = butcher([r"\frac{1}{2}-" + w, r"\frac{1}{2}+" + w],
                    [[r"\frac{1}{4}", r"\frac{1}{4}-" + w], [r"\frac{1}{4}+" + w, r"\frac{1}{4}"]],
                    [r"\frac{1}{2}", r"\frac{1}{2}"], 28)
    rk4_name = text("RK4: explizit", 26, FARBE_RK4, fett=True)
    gauss_name = text("Gauß-Legendre: implizit", 26, FARBE_GAUSS, fett=True)
    links = VGroup(rk4_name, rk4).arrange(DOWN, buff=0.3)
    rechts = VGroup(gauss_name, gauss).arrange(DOWN, buff=0.3)
    beide = VGroup(links, rechts).arrange(RIGHT, buff=1.6, aligned_edge=UP)
    beide.next_to(deutung, DOWN, buff=0.4)
    szene.play(FadeIn(links, shift=0.2 * UP))
    szene.play(FadeIn(rechts, shift=0.2 * UP))
    szene.wait(2)
    sprich(szene, "t1_tableau")
    szene.play(FadeOut(schritt), FadeOut(deutung),
               beide.animate.next_to(kopf, DOWN, buff=0.5).set_x(0))

    # Auf und über der Diagonalen: bei RK4 nur Nullen, bei Gauß nicht.
    zellen_rk4 = rk4[0]
    oben_rk4 = VGroup(*[zellen_rk4[i * 5 + j + 1] for i in range(4) for j in range(4) if j >= i])
    zellen_g = gauss[0]
    oben_g = VGroup(*[zellen_g[i * 3 + j + 1] for i in range(2) for j in range(2) if j >= i])
    szene.play(*[Indicate(m, color=FARBE_RK4) for m in oben_rk4],
               *[Indicate(m, color=FARBE_GAUSS) for m in oben_g], run_time=1.5)
    regel = absatz(
        zeile("Explizit:", "auf und über der Diagonalen nur Nullen, jede Stufe braucht",
              groesse=24),
        text("nur frühere Stufen. Task b nimmt diesen Schritt direkt aus Task a.", 24),
        zeile("Implizit:", "die Stufen hängen voneinander ab. Pro Schritt ist ein",
              groesse=24),
        text("Gleichungssystem zu lösen, das übernimmt das Newton-Verfahren.", 24),
        abstand=0.14).next_to(beide, DOWN, buff=0.35).set_x(0)
    regel[0][0].set_color(FARBE_RK4)
    regel[2][0].set_color(FARBE_GAUSS)
    szene.play(FadeIn(regel[:2]))
    szene.wait(3)
    szene.play(FadeIn(regel[2:]))
    szene.wait(5)
    leeren(szene)

    # Die sechs Verfahren aus Task b mit ihren Farben.
    sprich(szene, "t1_verfahren")
    kopf = ueberschrift(szene, "1 · Die sechs Verfahren in Task b")
    explizit = VGroup(text("explizit, durchgezogen", 26, GRAU_TEXT),
                      legende(["Euler explizit", "Heun", "RK4"], 28)).arrange(
        DOWN, aligned_edge=LEFT, buff=0.3)
    implizit = VGroup(text("implizit, gestrichelt", 26, GRAU_TEXT),
                      legende(["Euler implizit", "Crank-Nicolson", "Gauß"], 28)).arrange(
        DOWN, aligned_edge=LEFT, buff=0.3)
    spalten = VGroup(explizit, implizit).arrange(RIGHT, buff=2.0, aligned_edge=UP)
    spalten.scale(1.3).move_to(0.3 * UP)
    szene.play(FadeIn(explizit, shift=0.2 * RIGHT))
    szene.play(FadeIn(implizit, shift=0.2 * RIGHT))
    hinweis = text("Diese Farben gelten im ganzen Video und in allen Diagrammen von Tutorial 4.",
                   24, GRAU_TEXT).to_edge(DOWN, buff=1.0)
    szene.play(FadeIn(hinweis))
    szene.wait(4)
    leeren(szene)


def teil_stabilitaet(szene):
    """Teil 2: Testgleichung, Stabilitätsfunktion, Stabilitätsgebiete."""
    sprich(szene, "t2_test")
    kopf = ueberschrift(szene, "2 · Die Testgleichung")
    test = formel(r"y\,'=\lambda\,y,\qquad \lambda<0,\qquad y(t)=e^{\lambda t}\,y_0", 40)
    test.next_to(kopf, DOWN, buff=0.6).set_x(0)
    satz1 = text("Die exakte Lösung klingt ab. Was macht ein Verfahren daraus?", 28)
    satz1.next_to(test, DOWN, buff=0.35)
    szene.play(Write(test), run_time=1.5)
    szene.play(FadeIn(satz1))
    szene.wait(2)
    sprich(szene, "t2_euler")
    euler = formel(r"\mathrm{Euler:}\quad y_{j+1}=y_j+h\lambda\,y_j=(1+h\lambda)\,y_j", 38)
    euler.next_to(satz1, DOWN, buff=0.55)
    szene.play(FadeIn(euler, shift=0.2 * DOWN))
    szene.wait(2.5)
    sprich(szene, "t2_R")
    allgemein = formel(r"y_{j+1}=R(z)\,y_j,\qquad z=h\lambda", 46)
    allgemein.next_to(euler, DOWN, buff=0.55)
    rahmen = SurroundingRectangle(allgemein, color=FARBE_Y, buff=0.2, corner_radius=0.1)
    szene.play(Write(allgemein), Create(rahmen), run_time=1.5)
    erkl = absatz(
        zeile("Jedes Verfahren macht jeden Schritt zu einer Multiplikation mit", "$R(z)$.",
              groesse=26),
        zeile("$R$", "heißt Stabilitätsfunktion. Sie hängt nur vom Produkt", "$z=h\\lambda$",
              "ab.", groesse=26),
        abstand=0.15).next_to(rahmen, DOWN, buff=0.4).set_x(0)
    szene.play(FadeIn(erkl))
    szene.wait(5)
    leeren(szene)

    # Einfach erklärt: Ein Fehler wird pro Schritt mit |R| multipliziert.
    sprich(szene, "t2_fehler")
    kopf = ueberschrift(szene, "2 · Was |R(z)| mit einem Fehler macht")
    kasten = einfach_erklaert(
        text("Ein alter Fehler von 0,01 wird", 24),
        text("in jedem Schritt mit |R| malgenommen.", 24),
        zeile("$|R|=0{,}5$:", "der Fehler stirbt aus.", groesse=24),
        zeile("$|R|=1{,}5$:", "nach 10 Schritten 0,58,", groesse=24),
        text("nach 40 Schritten über 100.000.", 24),
        text("Das Verfahren ist dann instabil.", 24),
    ).to_corner(UL, buff=0.5).shift(1.0 * DOWN)
    szene.play(FadeIn(kasten, shift=0.2 * RIGHT))

    ax = achsen([0, 40, 10], [-8, 6, 2], 6.2, 4.6).to_edge(RIGHT, buff=0.5).shift(0.6 * DOWN)
    marken = beschrifte(ax, [(0, "0"), (10, "10"), (20, "20"), (30, "30"), (40, "40")],
                        [(k, f"$10^{{{k}}}$") for k in [-8, -4, 0, 4]], "Schritt j", "Fehler")
    szene.play(Create(ax), FadeIn(marken))
    schritt = ValueTracker(0)
    wachsend = always_redraw(lambda: kurve(
        ax, np.arange(0, schritt.get_value() + 1),
        np.log10(0.01 * 1.5 ** np.arange(0, schritt.get_value() + 1)), FARBE_EULER, breite=4))
    fallend = always_redraw(lambda: kurve(
        ax, np.arange(0, schritt.get_value() + 1),
        log10_sicher(0.01 * 0.5 ** np.arange(0, schritt.get_value() + 1), -8), FARBE_Y,
        breite=4))
    zaehler = always_redraw(lambda: zeile(
        f"j = {int(schritt.get_value())}:   Fehler bei |R| = 1,5:",
        tausender(0.01 * 1.5 ** int(schritt.get_value())),
        groesse=22).next_to(ax, UP, buff=0.2))
    szene.add(wachsend, fallend, zaehler)
    szene.play(schritt.animate.set_value(40), run_time=6, rate_func=linear)
    for m in [wachsend, fallend, zaehler]:
        m.clear_updaters()
    name_w = zeile("$|R|=1{,}5$", groesse=22, farbe=FARBE_EULER).next_to(
        ort(ax, 40, np.log10(0.01 * 1.5**40)), LEFT, 0.1).shift(0.3 * DOWN)
    name_f = zeile("$|R|=0{,}5$", groesse=22, farbe=FARBE_Y).next_to(ort(ax, 16, -6.8), RIGHT, 0.1)
    szene.play(FadeIn(name_w), FadeIn(name_f))
    gerade = absatz(text("Auf der log-Achse wird Wachstum", 22, GRAU_TEXT),
                    text("um einen festen Faktor zur Geraden.", 22, GRAU_TEXT), abstand=0.1)
    gerade.next_to(kasten, DOWN, buff=0.5, aligned_edge=LEFT)
    szene.play(FadeIn(gerade))
    szene.wait(2)
    leeren(szene)

    # Stabilitätsfunktionen und Stabilitätsgebiete.
    sprich(szene, "t2_formeln")
    kopf = ueberschrift(szene, "2 · Das Stabilitätsgebiet")
    formeln = formel(r"R_\mathrm{Euler}(z)=1+z,\qquad R_\mathrm{impl.\,Euler}(z)=\frac{1}{1-z},"
                     r"\qquad R_\mathrm{CN}(z)=\frac{1+z/2}{1-z/2}", 34)
    formeln.next_to(kopf, DOWN, buff=0.5).set_x(0)
    gebiet = zeile("Stabilitätsgebiet: alle", "$z$", "mit", "$|R(z)|\\leq 1$.",
                   "Dort werden alte Fehler nicht verstärkt.", groesse=26)
    gebiet.next_to(formeln, DOWN, buff=0.35)
    szene.play(Write(formeln), run_time=2)
    szene.play(FadeIn(gebiet))
    szene.wait(4)
    sprich(szene, "t2_explizit")
    szene.play(FadeOut(formeln), FadeOut(gebiet))

    explizite = ["Euler explizit", "Heun", "RK4"]
    implizite = ["Euler implizit", "Crank-Nicolson", "Gauß"]
    ebene_e, flaechen_e, raender_e, zahlen_e = stabilitaets_ebene(explizite, 4.6)
    ebene_i, flaechen_i, raender_i, zahlen_i = stabilitaets_ebene(implizite, 4.6)
    links = Group(ebene_e, flaechen_e, raender_e, zahlen_e)
    rechts = Group(ebene_i, flaechen_i, raender_i, zahlen_i)
    Group(links, rechts).arrange(RIGHT, buff=0.6).to_edge(LEFT, buff=0.5).shift(0.45 * DOWN)
    titel_e = text("explizit", 26, fett=True).next_to(ebene_e, UP, 0.12)
    titel_i = text("implizit", 26, fett=True).next_to(ebene_i, UP, 0.12)
    leg_e = legende(explizite, 20)
    leg_i = legende(implizite, 20)
    VGroup(leg_e, leg_i).arrange(DOWN, aligned_edge=LEFT, buff=0.35).next_to(
        ebene_i, RIGHT, buff=0.35).align_to(ebene_i, UP)
    szene.play(Create(ebene_e), Create(ebene_i), FadeIn(zahlen_e), FadeIn(zahlen_i),
               FadeIn(titel_e), FadeIn(titel_i), run_time=1.2)
    for k in range(3):
        szene.play(FadeIn(flaechen_e[k]), Create(raender_e[k]), FadeIn(leg_e[k]), run_time=1.0)
    szene.wait(1)
    grenzen = []
    for name in explizite:
        A, b, c = task_b.tableau(name)
        grenzen.append(task_b.a3_reelle_grenze(A, b, c))
    satz_e = absatz(
        zeile("Explizit:", "$R$", "ist ein Polynom und wächst für großes", "$|z|$.",
              groesse=22),
        zeile("Nur eine kleine Insel. Rand auf der reellen Achse:",
              "$" + komma(grenzen[0], 0) + r",\;" + komma(grenzen[1], 0) + r",\;"
              + komma(grenzen[2], 2).replace(",", "{,}") + "$", groesse=22),
        abstand=0.1).to_edge(DOWN, buff=0.25).to_edge(LEFT, buff=0.5)
    satz_e[0][0].set_color(FARBE_RK4)
    szene.play(FadeIn(satz_e))
    szene.wait(4)
    sprich(szene, "t2_implizit")
    for k in range(3):
        szene.play(FadeIn(flaechen_i[k]), FadeIn(leg_i[k]), run_time=0.8)
    szene.play(Create(raender_i), run_time=1.2)
    satz_i = absatz(
        zeile("Implizit:", "$R$", "ist ein Bruch und bleibt in der ganzen linken Halbebene",
              "$\\leq 1$.", groesse=22),
        text("Solche Verfahren heißen A-stabil.", 22),
        abstand=0.1).to_edge(DOWN, buff=0.25).to_edge(LEFT, buff=0.5)
    satz_i[0][0].set_color(FARBE_GAUSS)
    szene.play(FadeOut(satz_e), FadeIn(satz_i))
    szene.wait(3)

    # Die beiden Punkte, die Aufgabe 3 gleich benutzt.
    sprich(szene, "t2_kreuze")
    kreuze = VGroup()
    for ebene in [ebene_e, ebene_i]:
        for z in [-2.5, -5.0]:
            kreuze.add(Cross(Square(0.16).move_to(ebene.c2p(z, 0)), stroke_color=FARBE_SCHRANKE,
                             stroke_width=5))
    kreuz_text = absatz(text("Graue Kreuze:", 22, FARBE_SCHRANKE),
                        zeile("$z=-2{,}5$", "und", "$z=-5$", groesse=22),
                        text("aus Aufgabe 3", 22), abstand=0.1)
    kreuz_text.next_to(VGroup(leg_e, leg_i), DOWN, buff=0.5, aligned_edge=LEFT)
    szene.play(FadeIn(kreuze), FadeIn(kreuz_text))
    szene.wait(5)
    leeren(szene)


def teil_prothero_robinson(szene):
    """Teil 3: Aufgabe 3 mit den drei Versuchen an der Prothero-Robinson-Gleichung."""
    sprich(szene, "t3_pr")
    kopf = ueberschrift(szene, "3 · Aufgabe 3: Prothero-Robinson")
    gleichung = formel(r"y\,'=\lambda\,(y-\cos t)-\sin t,\qquad y(0)=1,\qquad y(t)=\cos t", 38)
    gleichung.next_to(kopf, DOWN, buff=0.5).set_x(0)
    szene.play(Write(gleichung), run_time=2)
    satz = absatz(
        zeile("Für", "$y_0=1$", "ist die Lösung immer", "$\\cos t$,", "egal welches",
              "$\\lambda$.", groesse=26),
        zeile("Startet man woanders, klingt die Abweichung wie", "$e^{\\lambda t}$",
              "ab.", "$\\lambda$", "bestimmt nur das Tempo.", groesse=26),
        abstand=0.15).next_to(gleichung, DOWN, buff=0.35).set_x(0)
    szene.play(FadeIn(satz))

    ax = achsen([0, 6, 1], [-1.5, 2.5, 0.5], 8.5, 3.2).to_edge(DOWN, buff=0.85)
    marken = beschrifte(ax, [(0, "0"), (2, "2"), (4, "4"), (6, "6")],
                        [(-1, "−1"), (0, "0"), (1, "1"), (2, "2")], "Zeit t", "$y$")
    t = np.linspace(0, 6, 300)
    cosinus = kurve(ax, t, np.cos(t), FARBE_Y, breite=4)
    szene.play(Create(ax), FadeIn(marken), Create(cosinus), run_time=1.5)
    lam = ValueTracker(-1.0)
    starts = [2.2, 1.6, 0.4, -0.4]
    # Exakte Lösung für einen anderen Startwert: y(t) = cos t + (y0 - 1) e^(lambda t).
    schar = always_redraw(lambda: VGroup(*[
        kurve(ax, t, np.cos(t) + (y0 - 1) * np.exp(lam.get_value() * t), FARBE_SCHRANKE,
              breite=2) for y0 in starts]))
    lam_text = always_redraw(lambda: zeile(
        "$\\lambda=$", komma(lam.get_value(), 1).replace("-", "−"), groesse=26)
        .move_to(ort(ax, 5.3, 2.1)))
    szene.play(FadeIn(schar), FadeIn(lam_text))
    szene.wait(1)
    szene.play(lam.animate.set_value(-10.0), run_time=4)
    szene.wait(2)
    schar.clear_updaters()
    lam_text.clear_updaters()
    leeren(szene)

    # Fehler = Stabilität mal Genauigkeit.
    sprich(szene, "t3_fehler")
    kopf = ueberschrift(szene, "3 · Woraus der Fehler besteht")
    fehler = formel(r"e_N=\sum_{j=0}^{N-1}R(h\lambda)^{N-1-j}\,\tau_j", 50)
    fehler.next_to(kopf, DOWN, buff=0.7).set_x(0)
    szene.play(Write(fehler), run_time=1.5)
    # Die Grenzen der Teile ergeben sich aus den Breiten der linken Teilformeln.
    links = fehler.get_left()[0]
    x_r = links + formel(r"e_N=\sum_{j=0}^{N-1}", 50).width + 0.05
    x_tau = links + formel(r"e_N=\sum_{j=0}^{N-1}R(h\lambda)^{N-1-j}\,", 50).width
    hoehe = fehler.height * 0.75
    teil_r = Rectangle(width=x_tau - x_r, height=hoehe, color=FARBE_EULER).move_to(
        [(x_r + x_tau) / 2, fehler.get_y(), 0])
    teil_tau = Rectangle(width=fehler.get_right()[0] - x_tau + 0.1, height=hoehe,
                         color=FARBE_Y).move_to([(x_tau + fehler.get_right()[0]) / 2 + 0.03,
                                                 fehler.get_y(), 0])
    name_r = text("Stabilität", 24, FARBE_EULER).next_to(teil_r, DOWN, 0.15)
    name_tau = text("Genauigkeit", 24, FARBE_Y).next_to(teil_tau, DOWN, 0.15).shift(0.4 * RIGHT)
    szene.play(Create(teil_r), FadeIn(name_r))
    szene.play(Create(teil_tau), FadeIn(name_tau))
    erkl = absatz(
        zeile("$\\tau_j$", "ist der lokale Fehler eines einzelnen Schritts.", groesse=26),
        zeile("$R^{N-1-j}$", "sagt, was die späteren Schritte aus ihm machen.", groesse=26),
        zeile("Euler explizit:", "$|\\tau_j|\\leq h^2/2$", "ganz ohne", "$\\lambda$.",
              "Mit", "$|R|\\leq1$", "folgt", "$|e_N|\\leq T\\,h/2$.", groesse=26),
        zeile("Mit dieser Formel wählen wir drei Versuche vorab, das Programm prüft sie.",
              groesse=26),
        abstand=0.25).next_to(fehler, DOWN, buff=1.0).set_x(0)
    for z in erkl:
        szene.play(FadeIn(z, shift=0.1 * DOWN), run_time=0.8)
        szene.wait(2)
    szene.wait(0.5)
    leeren(szene)

    # Versuch 1: Instabilität bei z = -2,5.
    sprich(szene, "t3_v1")
    kopf = ueberschrift(szene, "3 · Versuch 1: Instabilität")
    ts_e, f_e, z_e, R_e = task_b.a3_versuch("Euler explizit", task_b.LAMBDA_INSTABIL,
                                            task_b.H_INSTABIL)
    ts_r, f_r, z_r, R_r = task_b.a3_versuch("RK4", task_b.LAMBDA_INSTABIL, task_b.H_INSTABIL)
    daten = absatz(
        zeile("$\\lambda=-10,\\quad h=0{,}25,\\quad z=h\\lambda=-2{,}5$", groesse=26),
        zeile("Euler explizit:", f"$|R(z)|={komma(R_e, 2)}$".replace(",", "{,}"),
              "→ instabil", groesse=24),
        zeile("RK4:", f"$|R(z)|\\approx{komma(R_r, 2)}$".replace(",", "{,}"), "→ stabil",
              groesse=24),
        abstand=0.25).next_to(kopf, DOWN, buff=0.5, aligned_edge=LEFT)
    daten[1][0].set_color(FARBE_EULER)
    daten[2][0].set_color(FARBE_RK4)
    szene.play(FadeIn(daten))
    ax = achsen([0, 10, 2], [-6, 6, 2], 6.0, 4.4).to_edge(RIGHT, buff=0.5).shift(0.6 * DOWN)
    marken = beschrifte(ax, [(x, str(x)) for x in [0, 2, 4, 6, 8, 10]],
                        [(k, f"$10^{{{k}}}$") for k in [-6, -3, 0, 3, 6]], "Zeit t",
                        "Fehler")
    szene.play(Create(ax), FadeIn(marken))
    # Gerade mit Faktor |R| = 1,5 pro Schritt, am ersten Euler-Fehler angesetzt.
    j = np.arange(1, len(ts_e))
    faktor = kurve(ax, ts_e[1:], np.log10(f_e[1] * R_e ** (j - 1)), FARBE_SCHRANKE,
                   gestrichelt=True, breite=2.5)
    kurve_e = kurve(ax, ts_e[1:], log10_sicher(f_e[1:], -6), FARBE_EULER, breite=4)
    kurve_r = kurve(ax, ts_r[1:], log10_sicher(f_r[1:], -6), FARBE_RK4, breite=4)
    szene.play(Create(kurve_e), Create(kurve_r), run_time=4, rate_func=linear)
    szene.play(Create(faktor), run_time=1.2)
    faktor_name = text("Faktor 1,5 pro Schritt", 20, FARBE_SCHRANKE).move_to(ort(ax, 3.3, 3.0))
    ende_e = zeile(f"${wiss_tex(np.max(f_e))}$", groesse=22, farbe=FARBE_EULER).next_to(
        ort(ax, 10, np.log10(np.max(f_e))), UP, 0.1).shift(0.5 * LEFT)
    ende_r = zeile("max.", f"${komma(np.max(f_r), 3)}$".replace(",", "{,}"), groesse=22,
                   farbe=FARBE_RK4).next_to(ort(ax, 10, np.log10(np.max(f_r))), UP, 0.1).shift(
        0.7 * LEFT)
    szene.play(FadeIn(faktor_name), FadeIn(ende_e), FadeIn(ende_r))
    fazit = absatz(
        text("Euler wächst auf der log-Achse", 24),
        text("als Gerade: Faktor 1,5 pro Schritt.", 24),
        text("RK4 rechnet mit demselben h", 24),
        text("ruhig und genau.", 24),
        abstand=0.12).next_to(daten, DOWN, buff=0.6, aligned_edge=LEFT)
    szene.play(FadeIn(fazit))
    szene.wait(5)
    leeren(szene)

    # Einfach erklärt: die Dusche, mit den Werten R^j für z = -2,5.
    sprich(szene, "t3_dusche")
    kopf = ueberschrift(szene, "3 · Warum explizites Euler hier schaukelt")
    kasten = einfach_erklaert(
        text("Eine Dusche reagiert sehr schnell auf den Regler.", 22),
        text("Ist es zu heiß, drehst du kräftig Richtung kalt.", 22),
        text("Drehst du zu weit, wird es kälter, als es vorher heiß war.", 22),
        text("Dann drehst du zurück, und alles schaukelt sich auf.", 22),
        zeile("Genau so ist", "$R=1+z=-1{,}5$:", "negativ und betragsmäßig über 1.",
              groesse=22),
        text("Ein implizites Verfahren schaut, wo das Wasser nach dem Drehen landet.", 22),
        text("(Der Vergleich hinkt nur darin, dass ein Mensch irgendwann vorsichtiger dreht.)",
             20, GRAU_TEXT),
    ).next_to(kopf, DOWN, buff=0.3, aligned_edge=LEFT)
    szene.play(FadeIn(kasten, shift=0.2 * RIGHT))
    ax = achsen([0, 8, 1], [-12, 12, 4], 6.5, 1.6).to_edge(DOWN, buff=0.3).shift(1.5 * RIGHT)
    marken = beschrifte(ax, [(0, "0"), (4, "4"), (8, "8")], [(-8, "−8"), (0, "0"), (8, "8")],
                        None, None)
    szene.play(Create(ax), FadeIn(marken))
    schritte = np.arange(0, 9)
    werte_e = (1 + z_e) ** schritte
    werte_i = (1 / (1 - z_e)) ** schritte
    punkte_e = VGroup(*[Dot(ort(ax, s, min(max(w, -12), 12)), radius=0.07, color=FARBE_EULER)
                        for s, w in zip(schritte, werte_e)])
    punkte_i = VGroup(*[Dot(ort(ax, s, w), radius=0.07, color=FARBE_EULER_IMPLIZIT)
                        for s, w in zip(schritte, werte_i)])
    linie_e = kurve(ax, schritte[:7], werte_e[:7], FARBE_EULER, breite=2.5)
    linie_i = kurve(ax, schritte, werte_i, FARBE_EULER_IMPLIZIT, gestrichelt=True, breite=2.5)
    name_e = zeile("Euler explizit:", "$(-1{,}5)^j$", groesse=20, farbe=FARBE_EULER)
    name_i = zeile("Euler implizit:", "$(1/3{,}5)^j$", groesse=20, farbe=FARBE_EULER_IMPLIZIT)
    VGroup(name_e, name_i).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(ax, LEFT, 0.4)
    szene.play(Create(linie_e), LaggedStart(*[FadeIn(p) for p in punkte_e[:7]], lag_ratio=0.3),
               FadeIn(name_e), run_time=2.5)
    szene.play(Create(linie_i), LaggedStart(*[FadeIn(p) for p in punkte_i], lag_ratio=0.2),
               FadeIn(name_i), run_time=2)
    szene.wait(5)
    leeren(szene)

    # Versuch 2: Steifheit bei z = -5 mit allen sechs Verfahren.
    sprich(szene, "t3_v2")
    kopf = ueberschrift(szene, "3 · Versuch 2: Steifheit")
    vorgabe = zeile("$\\lambda=-100,\\quad h=0{,}05,\\quad z=-5$", "· alle sechs Verfahren",
                    groesse=26).next_to(kopf, DOWN, buff=0.4, aligned_edge=LEFT)
    szene.play(FadeIn(vorgabe))
    zeilen = [["Verfahren", "|R(z)|", "Vorhersage", "gemessener max. Fehler"]]
    for name in task_b.VERFAHREN:
        ts, f, z, R = task_b.a3_versuch(name, task_b.LAMBDA_STEIF, task_b.H_STEIF)
        farbe = STIL[name][0]
        vorhersage = "instabil" if R > 1 else "stabil"
        zeilen.append([text(name, 26, farbe, fett=True),
                       formel(komma(R, 2).replace(",", "{,}"), 30),
                       text(vorhersage, 26),
                       formel(wiss_tex(np.max(f)), 30)])
    tab = tabelle(zeilen, [3.4, 2.0, 2.4, 4.2], zeilen_hoehe=0.62)
    tab.next_to(vorgabe, DOWN, buff=0.45).set_x(0)
    szene.play(FadeIn(tab[0]), Create(tab[-1]))
    for k in range(1, 7):
        szene.play(FadeIn(tab[k], shift=0.1 * DOWN), run_time=0.6)
        szene.wait(0.3)
    oben = SurroundingRectangle(VGroup(tab[1], tab[3]), color=FARBE_EULER, buff=0.08,
                                corner_radius=0.08)
    unten = SurroundingRectangle(VGroup(tab[4], tab[6]), color=FARBE_GAUSS, buff=0.08,
                                 corner_radius=0.08)
    szene.play(Create(oben))
    szene.wait(0.5)
    szene.play(Create(unten))
    schluss = absatz(
        zeile("Jede Vorhersage aus", "$|R(z)|$", "trifft ein.", groesse=24),
        zeile("Nur die impliziten Verfahren enthalten", "$z=-5$", "in ihrem Stabilitätsgebiet.",
              groesse=24),
        abstand=0.12).to_edge(DOWN, buff=0.35)
    szene.play(FadeIn(schluss))
    szene.wait(2)
    leeren(szene)

    # Versuch 3: Genauigkeit, explizites Euler mit h = 0,01 bis zur Stabilitätsgrenze.
    sprich(szene, "t3_v3")
    kopf = ueberschrift(szene, "3 · Versuch 3: Genauigkeit")
    vorgabe = zeile("Euler explizit,", "$h=0{,}01$,", "$\\lambda$", "von", "$-1$", "bis",
                    "$-200$,", "also", "$z$", "von", "$-0{,}01$", "bis", "$-2$",
                    groesse=24).next_to(kopf, DOWN, buff=0.4, aligned_edge=LEFT)
    szene.play(FadeIn(vorgabe))
    betraege = []
    max_fehler = []
    for lam in task_b.LAMBDA_GENAU:
        ts, f, z, R = task_b.a3_versuch("Euler explizit", lam, task_b.H_GENAU)
        betraege.append(abs(lam))
        max_fehler.append(np.max(f))
    schranke = task_b.T_PR * task_b.H_GENAU / 2
    ax = achsen([0, 2.5, 1], [-5, -1, 1], 6.0, 3.3).to_edge(RIGHT, buff=0.6)
    ax.next_to(vorgabe, DOWN, buff=0.6).to_edge(RIGHT, buff=0.6)
    marken = beschrifte(ax, [(0, "1"), (1, "10"), (2, "100")],
                        [(k, f"$10^{{{k}}}$") for k in [-5, -4, -3, -2, -1]],
                        "$|\\lambda|$", "max. Fehler")
    szene.play(Create(ax), FadeIn(marken))
    linie_schranke = DashedLine(ort(ax, 0, np.log10(schranke)), ort(ax, 2.5, np.log10(schranke)),
                                color=FARBE_SCHRANKE, stroke_width=3)
    name_schranke = zeile("Schranke", "$T\\,h/2=0{,}05$", groesse=22,
                          farbe=FARBE_SCHRANKE).next_to(linie_schranke, UP, 0.1).align_to(
        linie_schranke, RIGHT)
    szene.play(Create(linie_schranke), FadeIn(name_schranke))
    x = np.log10(betraege)
    y = np.log10(max_fehler)
    messung = kurve(ax, x, y, FARBE_EULER, breite=3)
    punkte = VGroup(*[Triangle(color=FARBE_EULER, fill_opacity=1).scale(0.09).rotate(PI)
                      .move_to(ort(ax, a, b)) for a, b in zip(x, y)])
    szene.play(Create(messung), LaggedStart(*[FadeIn(p) for p in punkte], lag_ratio=0.2),
               run_time=2)
    erkl = absatz(
        text("Solange z im Stabilitätsgebiet liegt,", 24),
        text("bleibt der Fehler unter der Schranke.", 24),
        zeile("Höchstens", f"${wiss_tex(max(max_fehler))}$", groesse=24),
        text("Er sinkt sogar mit |λ|, weil ein großes", 24),
        text("|λ| alte Fehler stärker dämpft.", 24),
        abstand=0.12).to_edge(LEFT, buff=0.5).match_y(ax)
    szene.play(FadeIn(erkl))
    szene.wait(5)
    sprich(szene, "t3_kern")
    kernsatz = text("Steif heißt: Die Stabilität begrenzt die Schrittweite, nicht die Genauigkeit.",
                    26, fett=True)
    rahmen = SurroundingRectangle(kernsatz, color=FARBE_Y, fill_color=KASTEN, fill_opacity=1,
                                  buff=0.25, corner_radius=0.12)
    VGroup(rahmen, kernsatz).to_edge(DOWN, buff=0.2)
    szene.play(FadeIn(rahmen), Write(kernsatz), run_time=1.5)
    szene.wait(5)
    leeren(szene)


def vdp_daten(mu, T):
    """Rechne die Gauß-Referenz für Van der Pol und die Eigenwerte entlang der Lösung."""
    f, J = task_b.van_der_pol(mu)
    A, b, c = task_b.tableau("Gauß")
    N = round(T / task_b.H_REFERENZ)
    ts, Y = task_b.loese(f, J, A, b, c, np.array([2.0, 0.0]), T, N)
    Lambda = task_b.eigenwerte(J, ts, Y)
    return ts, Y[:, 0], np.abs(Lambda[:, 0]), np.abs(Lambda[:, 1])


def dichte_kurven(ts, x, l1, l2, punkte=1500):
    """Dünne die Kurven aus; Spitzen von Quotient und Tiefen von |lambda_2| bleiben erhalten."""
    grenzen = np.linspace(0, len(ts) - 1, punkte + 1).astype(int)
    t_d, x_d, l1_d, l2_d, q_d = [], [], [], [], []
    for k in range(punkte):
        von = grenzen[k]
        bis = max(grenzen[k + 1], von + 1)
        t_d.append(ts[von])
        x_d.append(x[von])
        l1_d.append(np.max(l1[von:bis]))
        l2_d.append(np.min(l2[von:bis]))
        q_d.append(np.max(l1[von:bis] / l2[von:bis]))
    return np.array(t_d), np.array(x_d), np.array(l1_d), np.array(l2_d), np.array(q_d)


def vdp_bild(mu, T, ts, x, l1, l2, q):
    """Baue die drei Panels x(t), Eigenwerte und Quotient untereinander."""
    breite = 6.6
    ax_x = achsen([0, T, T / 4], [-2.5, 2.5, 2.5], breite, 1.5)
    ax_l = achsen([0, T, T / 4], [-4, 3, 1], breite, 1.5)
    ax_q = achsen([0, T, T / 4], [0, 7, 1], breite, 1.5)
    VGroup(ax_x, ax_l, ax_q).arrange(DOWN, buff=0.45)
    zeit = [(k * T / 4, komma(k * T / 4, 0)) for k in range(5)]
    m_x = beschrifte(ax_x, [], [(-2, "−2"), (0, "0"), (2, "2")], None, None, 18)
    m_l = beschrifte(ax_l, [], [(-4, "$10^{-4}$"), (0, "$10^{0}$"), (2, "$10^{2}$")],
                     None, None, 18)
    m_q = beschrifte(ax_q, zeit, [(0, "$10^{0}$"), (3, "$10^{3}$"), (6, "$10^{6}$")],
                     "Zeit t", None, 18)
    namen = VGroup(
        zeile("$x(t)$", groesse=22, farbe=FARBE_Y).next_to(ax_x, RIGHT, 0.2),
        VGroup(zeile("$|\\lambda_1|$", groesse=22, farbe=FARBE_LAMBDA1),
               zeile("$|\\lambda_2|$", groesse=22, farbe=FARBE_LAMBDA2)).arrange(
            DOWN, buff=0.15).next_to(ax_l, RIGHT, 0.2),
        zeile("$|\\lambda_1|/|\\lambda_2|$", groesse=22, farbe=FARBE_QUOTIENT).next_to(
            ax_q, RIGHT, 0.2))
    k_x = kurve(ax_x, ts, x, FARBE_Y, breite=3)
    k_l1 = kurve(ax_l, ts, log10_sicher(l1, -4), FARBE_LAMBDA1, breite=3)
    k_l2 = kurve(ax_l, ts, log10_sicher(l2, -4), FARBE_LAMBDA2, gestrichelt=True, breite=2.5)
    k_q = kurve(ax_q, ts, np.clip(np.log10(q), 0, 7), FARBE_QUOTIENT, breite=2.5)
    rahmen = VGroup(ax_x, ax_l, ax_q, m_x, m_l, m_q, namen)
    return rahmen, VGroup(k_x, k_l1, k_l2, k_q)


def teil_van_der_pol(szene):
    """Teil 4: Aufgabe 4, Eigenwerte der Jacobi-Matrix, Steifheitsquotient, Schrittzahlen."""
    sprich(szene, "t4_system")
    kopf = ueberschrift(szene, "4 · Aufgabe 4: Van der Pol")
    f_vek = matrix([["v"], [r"\mu\,(1-x^2)\,v-x"]], 32)
    J_mat = matrix([["0", "1"], [r"-2\mu xv-1", r"\mu\,(1-x^2)"]], 32)
    system = VGroup(formel(r"f_\mu(y)=", 34), f_vek, formel(r",\qquad J_{f_\mu}(y)=", 34),
                    J_mat).arrange(RIGHT, buff=0.15)
    system.next_to(kopf, DOWN, buff=0.5).set_x(0)
    szene.play(FadeIn(system), run_time=1.5)
    jacobi = text("Die Jacobi-Matrix J ist die Ableitung von f nach y.", 24, GRAU_TEXT)
    jacobi.next_to(system, DOWN, buff=0.3)
    szene.play(FadeIn(jacobi))
    szene.wait(2)
    sprich(szene, "t4_lokal")
    lokal = formel(r"w\,'\approx J_{f_\mu}\,w", 44).next_to(jacobi, DOWN, buff=0.5)
    erkl = absatz(
        zeile("Kleine Abweichungen", "$w$", "von der Lösung gehorchen ungefähr dieser Gleichung.",
              groesse=24),
        zeile("Die Eigenwerte", "$\\lambda_1,\\lambda_2$", "von", "$J$",
              "spielen also die Rolle von", "$\\lambda$,", groesse=24),
        text("aber nur an der Stelle, an der die Lösung gerade ist.", 24),
        abstand=0.12).next_to(lokal, DOWN, buff=0.35).set_x(0)
    szene.play(Write(lokal))
    szene.play(FadeIn(erkl))
    szene.wait(4)
    sprich(szene, "t4_quotient")
    quotient = zeile("Steifheitsquotient:", "$|\\lambda_1|\\,/\\,|\\lambda_2|$", "mit",
                     "$|\\lambda_1|\\geq|\\lambda_2|$", groesse=26)
    quotient[1].set_color(FARBE_QUOTIENT)
    q_erkl = text("Er vergleicht die schnellste mit der langsamsten Zeitskala.", 24, GRAU_TEXT)
    VGroup(quotient, q_erkl).arrange(DOWN, buff=0.15).next_to(erkl, DOWN, buff=0.4)
    szene.play(FadeIn(quotient), FadeIn(q_erkl))
    szene.wait(4)
    leeren(szene)

    # mu = 1 und mu = 100 im Vergleich, jeweils etwas mehr als eine Periode.
    werte = {}
    for mu, T in [(1.0, 8.0), (100.0, 180.0)]:
        ts, x, l1, l2 = vdp_daten(mu, T)
        quot = l1 / l2
        werte[mu] = (np.max(l1), np.median(quot), np.max(quot))
        werte[(mu, "kurven")] = dichte_kurven(ts, x, l1, l2)

    for mu, T in [(1.0, 8.0), (100.0, 180.0)]:
        kopf = ueberschrift(szene, f"4 · Van der Pol mit μ = {int(mu)}")
        t_d, x_d, l1_d, l2_d, q_d = werte[(mu, "kurven")]
        sprich(szene, f"t4_mu{int(mu)}")
        rahmen, kurven = vdp_bild(mu, T, t_d, x_d, l1_d, l2_d, q_d)
        # Rahmen und Kurven gemeinsam verschieben, sonst passen sie nicht mehr zusammen.
        VGroup(rahmen, kurven).to_edge(LEFT, buff=1.0).shift(0.45 * DOWN)
        szene.play(FadeIn(rahmen), run_time=1)
        szene.play(*[Create(k) for k in kurven], run_time=4, rate_func=linear)
        l1_max, median, q_max = werte[mu]
        if mu == 1.0:
            notiz = absatz(
                text("Weiche Schwingung.", 20, fett=True),
                zeile("$|\\lambda_1|$", f"bleibt unter {komma(l1_max, 1)}.", groesse=20),
                text("Der Quotient springt nur", 20),
                text("kurz hoch, wenn |λ₂| fast", 20),
                text("durch null läuft.", 20),
                zeile("Spitze", f"${wiss_tex(q_max)}$,", groesse=20),
                zeile("Median nur", f"${komma(median, 1)}$".replace(",", "{,}") + ".",
                      groesse=20),
                text("Das ist keine Steifheit.", 20, fett=True),
                abstand=0.14)
        else:
            notiz = absatz(
                text("Lange langsame Äste", 20, fett=True),
                text("und kurze Sprünge.", 20, fett=True),
                zeile("$|\\lambda_1|$", f"erreicht rund {round(l1_max, -1):.0f},", groesse=20),
                text("auch auf den langsamen", 20),
                text("Ästen, wo sich x kaum ändert.", 20),
                zeile("Median des Quotienten", groesse=20),
                zeile(f"${wiss_tex(median)}$", groesse=20),
                text("Hier ist das Problem steif.", 20, fett=True),
                abstand=0.14)
        notiz.to_edge(RIGHT, buff=0.35).shift(0.3 * DOWN)
        szene.play(FadeIn(notiz, shift=0.2 * LEFT))
        szene.wait(7)
        leeren(szene)

    # Der große Quotient allein reicht nicht.
    sprich(szene, "t4_tabelle")
    kopf = ueberschrift(szene, "4 · Wann ist der Quotient ein Warnsignal?")
    tab = tabelle([
        ["μ", "größtes |λ₁|", "Median Quotient", "größter Quotient"],
        ["1", komma(werte[1.0][0], 1), komma(werte[1.0][1], 1),
         formel(wiss_tex(werte[1.0][2]), 30)],
        ["100", komma(werte[100.0][0], 1), formel(wiss_tex(werte[100.0][1]), 30),
         formel(wiss_tex(werte[100.0][2]), 30)],
    ], [1.4, 3.0, 3.2, 3.4], zeilen_hoehe=0.7).next_to(kopf, DOWN, buff=0.6).set_x(0)
    szene.play(FadeIn(tab))
    szene.wait(2)
    satz = absatz(
        text("Der größte Quotient ist bei beiden riesig, weil |λ₂| kurz durch null läuft.", 26),
        text("Das sagt nichts über Steifheit.", 26),
        abstand=0.15).next_to(tab, DOWN, buff=0.5).set_x(0)
    szene.play(FadeIn(satz))
    szene.wait(2)
    kernsatz = text("Ein großer Quotient warnt nur, wenn er von einem großen |λ₁| kommt.", 26,
                    fett=True)
    rahmen = SurroundingRectangle(kernsatz, color=FARBE_Y, fill_color=KASTEN, fill_opacity=1,
                                  buff=0.25, corner_radius=0.12)
    VGroup(rahmen, kernsatz).next_to(satz, DOWN, buff=0.5)
    szene.play(FadeIn(rahmen), Write(kernsatz), run_time=1.5)
    szene.wait(2)
    leeren(szene)

    # Mini-Rechnung zur Schrittweite von RK4.
    sprich(szene, "t4_rechnung")
    kopf = ueberschrift(szene, "4 · Wie klein muss h für RK4 sein?")
    A, b, c = task_b.tableau("RK4")
    grenze = abs(task_b.a3_reelle_grenze(A, b, c))
    h_1 = grenze / werte[1.0][0]
    h_100 = grenze / werte[100.0][0]
    schritte = 50.0 / h_100
    g = komma(grenze, 2).replace(",", "{,}")
    l1_mu1 = komma(werte[1.0][0], 2).replace(",", "{,}")
    l1_mu100 = komma(werte[100.0][0], 1).replace(",", "{,}")
    h_mu1 = komma(h_1, 2).replace(",", "{,}")
    h_mu100 = komma(h_100, 4).replace(",", "{,}")
    kasten = einfach_erklaert(
        zeile("RK4 ist auf der negativen reellen Achse bis etwa", f"$-{g}$", "stabil.",
              groesse=24),
        zeile(r"$\mu=1$:", rf"$h\leq {g}/{l1_mu1}\approx{h_mu1}$",
              "– kaum eine Einschränkung.", groesse=24),
        zeile(r"$\mu=100$:", rf"$h\leq {g}/{l1_mu100}\approx{h_mu100}$", groesse=24),
        text("Für einen langsamen Abschnitt der Länge 50 sind das mindestens", 24),
        zeile(f"rund {int(round(schritte, -2)):,}".replace(",", ".") + " Schritte,",
              "als Zweierpotenz", "$N=8192$.", groesse=24),
        text("Und das, obwohl sich x dort nur langsam ändert.", 24),
    ).next_to(kopf, DOWN, buff=0.6).set_x(0)
    szene.play(FadeIn(kasten[0]), FadeIn(kasten[1][0]))
    for z in kasten[1][1:]:
        szene.play(FadeIn(z, shift=0.1 * DOWN), run_time=0.8)
        szene.wait(1.7)
    szene.wait(1)
    leeren(szene)

    # Gemessene Schrittzahlen für mu = 100.
    sprich(szene, "t4_balken")
    kopf = ueberschrift(szene, "4 · Gemessen: kleinstes N mit Fehler unter 10⁻³")
    abschnitte = VGroup()
    for name, ergebnis in [("(i) langsamer Abschnitt, T = 50", ABSCHNITT_I),
                           ("(ii) Sprung, T = 0,4", ABSCHNITT_II)]:
        titel = text(name, 26, fett=True)
        balken = VGroup()
        for verfahren, n in [("RK4", ergebnis["RK4 genau"]), ("Gauß", ergebnis["Gauß genau"])]:
            farbe = STIL[verfahren][0]
            # Jeder Abschnitt hat seinen eigenen Maßstab: der längste Balken ist 3,6 breit.
            laenge = 3.6 * n / max(ergebnis["RK4 genau"], ergebnis["Gauß genau"])
            rechteck = Rectangle(width=max(laenge, 0.04), height=0.45, color=farbe,
                                 fill_color=farbe, fill_opacity=0.85, stroke_width=0)
            beschriftung = text(verfahren, 24, farbe, fett=True)
            zahl = text(f"N = {n}", 24)
            balken.add(VGroup(beschriftung, rechteck, zahl).arrange(RIGHT, buff=0.25))
        balken.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        # Die Balken beginnen alle an derselben Stelle rechts neben dem längsten Namen.
        x_start = max(eintrag[0].get_right()[0] for eintrag in balken) + 0.25
        for eintrag in balken:
            VGroup(eintrag[1], eintrag[2]).shift((x_start - eintrag[1].get_left()[0]) * RIGHT)
        abschnitte.add(VGroup(titel, balken).arrange(DOWN, aligned_edge=LEFT, buff=0.3))
    abschnitte.arrange(DOWN, buff=0.45, aligned_edge=LEFT).next_to(kopf, DOWN, buff=0.45)
    abschnitte.to_edge(LEFT, buff=1.0)
    for teil in abschnitte:
        szene.play(FadeIn(teil[0]))
        for eintrag in teil[1]:
            szene.play(GrowFromEdge(eintrag[1], LEFT), FadeIn(eintrag[0]), FadeIn(eintrag[2]),
                       run_time=1)
        szene.wait(0.5)
    faktor = ABSCHNITT_I["RK4 genau"] // ABSCHNITT_I["Gauß genau"]
    erkl_i = absatz(
        text(f"Gauß braucht {faktor}-mal weniger Schritte.", 22, fett=True),
        text("Nur RK4 wird von der Stabilität", 22),
        text(f"ausgebremst: stabil erst ab N = {ABSCHNITT_I['RK4 stabil']},", 22),
        text("bei der Hälfte läuft es über.", 22),
        abstand=0.12)
    erkl_ii = absatz(
        text("Beide brauchen gleich viele Schritte.", 22, fett=True),
        text("Im Sprung ändert sich x selbst schnell.", 22),
        text("Die Genauigkeit begrenzt h, das Problem", 22),
        text("ist hier nicht steif. Der billigere", 22),
        text("explizite Schritt gewinnt.", 22),
        abstand=0.12)
    for erkl, teil in [(erkl_i, abschnitte[0]), (erkl_ii, abschnitte[1])]:
        erkl.align_to(teil, UP).to_edge(RIGHT, buff=0.4)
        szene.play(FadeIn(erkl, shift=0.2 * LEFT))
        szene.wait(3.5)
    szene.wait(0.5)
    leeren(szene)


def teil_fazit(szene):
    """Teil 5: die drei Sätze, die man behalten soll."""
    sprich(szene, "t5")
    kopf = ueberschrift(szene, "5 · Kurz gesagt")
    punkte = VGroup(
        absatz(zeile("Ob ein Verfahren stabil rechnet, hängt nur von", r"$z=h\lambda$", "ab.",
                     groesse=28),
               zeile("Liegt", "$z$", "außerhalb des Stabilitätsgebiets, wächst der Fehler",
                     groesse=28),
               zeile("mit jedem Schritt um den Faktor", "$|R(z)|$.", groesse=28), abstand=0.15),
        absatz(text("Steif ist ein Problem, wenn die Stabilität und nicht die Genauigkeit", 28),
               text("die Schrittweite begrenzt. Dann gewinnen A-stabile implizite", 28),
               text("Verfahren wie Gauß deutlich.", 28), abstand=0.15),
        absatz(text("Ein großer Steifheitsquotient ist nur ein Warnsignal, wenn er von", 28),
               zeile("einem großen", r"$|\lambda_\mathrm{max}|$",
                     "kommt, nicht von einem kleinen", r"$|\lambda_\mathrm{min}|$.",
                     groesse=28), abstand=0.15),
    ).arrange(DOWN, aligned_edge=LEFT, buff=0.55).next_to(kopf, DOWN, buff=0.8)
    punkte.to_edge(LEFT, buff=1.2)
    for punkt in punkte:
        marke = Dot(radius=0.07, color=FARBE_Y).next_to(punkt[0], LEFT, buff=0.3)
        szene.play(FadeIn(marke), FadeIn(punkt, shift=0.15 * RIGHT), run_time=1)
        szene.wait(5)
    szene.wait(0.5)
    leeren(szene)


class Erklaervideo(Scene):
    """Das ganze Video in einem Stück."""

    def construct(self):
        self.camera.background_color = HINTERGRUND
        teil_titel(self)
        teil_grundlagen(self)
        teil_stabilitaet(self)
        teil_prothero_robinson(self)
        teil_van_der_pol(self)
        teil_fazit(self)


# Einzelne Teile zum schnellen Prüfen: manim -ql erklaervideo.py Teil3
class Teil1(Scene):
    def construct(self):
        self.camera.background_color = HINTERGRUND
        teil_grundlagen(self)


class Teil2(Scene):
    def construct(self):
        self.camera.background_color = HINTERGRUND
        teil_stabilitaet(self)


class Teil3(Scene):
    def construct(self):
        self.camera.background_color = HINTERGRUND
        teil_prothero_robinson(self)


class Teil4(Scene):
    def construct(self):
        self.camera.background_color = HINTERGRUND
        teil_van_der_pol(self)


class Teil5(Scene):
    def construct(self):
        self.camera.background_color = HINTERGRUND
        teil_titel(self)
        teil_fazit(self)


def main():
    vorschau = "--vorschau" in sys.argv
    qualitaet = ["-ql"] if vorschau else ["-r", "1920,1080", "--fps", "30"]
    medien = ZWISCHENABLAGE / "medien"
    subprocess.run([sys.executable, "-m", "manim", *qualitaet, "--media_dir", str(medien),
                    str(Path(__file__).resolve()), "Erklaervideo"], check=True)
    ordner = "480p15" if vorschau else "1080p30"
    quelle = medien / "videos" / "erklaervideo" / ordner / "Erklaervideo.mp4"
    ziel = ORDNER / ("erklaervideo_vorschau.mp4" if vorschau else "erklaervideo.mp4")
    shutil.copyfile(quelle, ziel)
    print(f"Video gespeichert: {ziel}")


if __name__ == "__main__":
    main()
