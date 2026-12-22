"""Gehäuse für ein kompaktes LCD2004 (Platine 77 x 47) + I2C-Modul + Waveshare ESP32-C6-Zero im Stil von tramli.

Zwei Teile:
  Frontteil  Profil mit flachen 38°-Fasen (35 hohe Front); Deck- und Seitenwände reichen bis hinten (Z 31).
             Auflagen mit Zentrierstiften Ø3.6 in den LCD-Löchern (Ø4 auf 70 x 40), Schraubdom unten.
  Rückteil   ein Teil aus Rückplatte, schräger Bodenwand und Keil (Standfläche 15°).
             Oben mit einer Zunge in die Deckwand eingehängt, nach unten geklappt und
             unten mit einer Senkschraube M2 x 8 bündig in der Standfläche gesichert. Klemmrippen drücken
             die LCD-Platine gegen die Auflagen. Im Keil sitzt der ESP in einer
             Schnapphalterung, die USB-C-Buchse zeigt seitlich durch eine Langloch-Öffnung.

Alle Masse stehen als Bemassung in den Skizzen (Raster 0.5 mm, funktionale
Ausnahmen kommentiert). Koordinaten: X = Breite, Y = Höhe entlang der Front,
Z = Tiefe (Front bei Z = 0). Von vorne gesehen liegt +X links.
Skizzen der ESP-Halterung liegen im Tischsystem: Ursprung C = Standlinie bei Z 31,
w senkrecht zur Standfläche, u entlang der Standfläche.
Aufruf: python gehaeuse.py [AUSGABEORDNER]
"""
import math
import sys

import solidcraft as sc

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
T = math.radians(15)                      # Neigung auf dem Tisch
S, CO = math.sin(T), math.cos(T)
CY = -26.5 + 17.5 * math.tan(T)             # Standlinie bei Z 31 (folgt aus den Skizzen)
W = (0, CO, -S)                           # senkrecht zur Standfläche
U = (0, S, CO)                            # entlang der Standfläche nach hinten


def P(base, *terms):
    v = list(base)
    for k, vec in terms:
        v = [a + k * b for a, b in zip(v, vec)]
    return [round(a, 9) for a in v]


def ortho(c, pts):
    """Geschlossener rechtwinkliger Zug, jede Kante über ihre Lage zum Ursprung bemasst."""
    l = c("sketch.line", points=pts, closed=True, infer=True)["created"]["curves"]
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        if p[0] == q[0]:
            c("sketch.dimension", entities=["origin", f"{l[i]}.start"], type="horizontal", value=abs(p[0]))
        else:
            c("sketch.dimension", entities=["origin", f"{l[i]}.start"], type="vertical", value=abs(p[1]))
    return l


def done(c, name):
    s = c("sketch.solve")
    assert s["dof"] == 0, f"{name}: {s['dof']} Freiheitsgrade offen"
    c("sketch.finish")


def rect(c, x0, y0, x1, y1):
    """Rechteck über zwei Ecken, Lage und Grösse bemasst."""
    l = c("sketch.line", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed=True, infer=True)["created"]["curves"]
    c("sketch.dimension", entities=["origin", f"{l[0]}.start"], type="horizontal", value=abs(x0))
    c("sketch.dimension", entities=["origin", f"{l[0]}.start"], type="vertical", value=abs(y0))
    c("sketch.dimension", entities=[l[0]], value=abs(x1 - x0))
    c("sketch.dimension", entities=[l[1]], value=abs(y1 - y0))
    return l


with sc.headless() as d:
    def c(cid, **p):
        return d._command(cid, p, {})

    # ======================= FRONTTEIL =======================
    c("sketch.create", plane="YZ", name="Front-Profil")
    # Unterseite = Standebene bis an die Fase: Lasche und Senkschraube liegen bündig darin
    c("sketch.line", points=[[17.5, 0], [26.5, 7], [26.5, 31], [-21.8, 31], [-28, 8], [-17.5, 0]], closed=True, infer=True)
    c("sketch.constraint.symmetry", a="l1.start", b="l5.end", line="y")
    c("sketch.constraint.collinear", a="l6", b="x")
    c("sketch.dimension", entities=["l6"], value=35)                         # LCD-Glas 32.6 + Luft
    c("sketch.dimension", entities=["origin", "l1.end"], type="horizontal", value=26.5)
    c("sketch.dimension", entities=["origin", "l1.end"], type="vertical", value=7)
    c("sketch.dimension", entities=["origin", "l2.end"], type="vertical", value=31)
    # untere Fase spiegelbildlich zur oberen (Hilfslinie bis Y -26.5 / Z 7), läuft bis auf die Standebene
    hm = c("sketch.line", points=["l5.end", [-26.5, 7]], construction=True)["created"]["curves"][0]
    c("sketch.constraint.symmetry", a=f"{hm}.end", b="l1.end", line="y")
    c("sketch.constraint.coincident", a="l4.end", b=hm)
    # Standebene: 15° geneigt, durch Y -26.5 / Z 13.5 (Unterkante der LCD-Platine + Wand)
    dp = c("sketch.point", point=[-26.5, 13.5])["created"]["points"][0]
    c("sketch.constraint.coincident", a=dp, b="l4")
    c("sketch.dimension", entities=["origin", dp], type="horizontal", value=26.5)
    c("sketch.dimension", entities=["origin", dp], type="vertical", value=13.5)
    c("sketch.dimension", entities=["l4", "l2"], type="angle", value=15)
    # Streifen der schrägen Bodenwand (gehört zum Rückteil) – wird nach dem Schalen herausgeschnitten
    s = c("sketch.line", points=["l3.end", [-19, 31], [-23.5, 13.5], dp], infer=True)["created"]
    sa, sb, sc_ = s["curves"]
    c("sketch.constraint.coincident", a=f"{sa}.end", b="l3")
    c("sketch.dimension", entities=["origin", f"{sa}.end"], type="horizontal", value=19)
    c("sketch.dimension", entities=["origin", f"{sb}.end"], type="horizontal", value=23.5)
    # Tasche für die Einhängezunge des Rückteils (Unterseite Deckwand)
    zp = c("sketch.line", points=[[24, 25.5], [25.3, 25.5], [25.3, 27.7], [24, 29]], closed=True, infer=True)["created"]["curves"]
    c("sketch.dimension", entities=["origin", f"{zp[0]}.start"], type="horizontal", value=24)
    c("sketch.dimension", entities=["origin", f"{zp[0]}.start"], type="vertical", value=25.5)
    c("sketch.dimension", entities=[zp[0]], value=1.3)          # funktional: Zunge 31.5 + 0.3
    c("sketch.dimension", entities=[zp[1]], value=2.2)          # funktional: 45°-Dach 0.5 über der Zunge
    c("sketch.dimension", entities=[zp[3]], value=3.5)
    done(c, "Front-Profil")
    pts = [{"point": [0, 5]}, {"point": [-23, 25]}, {"point": [24.6, 27]}]
    c("solid.extrude", sketch="Front-Profil", profiles=pts, distance=83, direction="symmetric", body_name="Frontteil", name="Frontkoerper")
    c("solid.shell", body="Frontteil", faces=[[0, 0, 31]], thickness=2.5, name="Frontschale")
    c("solid.extrude", sketch="Front-Profil", profiles=pts[1:], distance=78, direction="symmetric", operation="cut",
      targets=["Frontteil"], name="Rueckteil-Freiraum")

    c("sketch.create", plane="XY", name="Fenster")
    c("sketch.draw.dimensioned", command="sketch.rectangle.center",
      params={"center": [0, 0], "corner": [31, 12]}, dimensions={"width": 62, "height": 24})
    done(c, "Fenster")
    c("solid.extrude", sketch="Fenster", distance=5, operation="cut", targets=["Frontteil"], name="Sichtfenster")

    # Auflagen Ø6 mit Zentrierstiften Ø3.6 (LCD-Löcher Ø4), Schraubdom unten
    c("sketch.create", plane="XY", offset=12, name="Auflagen")
    r = c("sketch.draw.dimensioned", command="sketch.rectangle.center",
          params={"center": [0, 0], "corner": [35, 20], "construction": True}, dimensions={"width": 70, "height": 40})
    corners = list(r["created"]["points"][:4])
    outer = [c("sketch.circle.center", center=p, diameter=6)["created"]["curves"][0] for p in corners]
    pins = [c("sketch.circle.center", center=p, diameter=3.6)["created"]["curves"][0] for p in corners]
    c("sketch.constraint.equal", curves=outer); c("sketch.constraint.equal", curves=pins)
    c("sketch.dimension", entities=[outer[0]], type="diameter", value=6)     # frei vom LCD-Glas (Höhe 32.6)
    c("sketch.dimension", entities=[pins[0]], type="diameter", value=3.6)    # funktional: Loch Ø4
    # Schraubdom: unten bis an die innere Kante Fase/Standebene (projiziert), oben frei vom LCD-Glas
    ek = c("sketch.project", refs=[{"edge": [0, -25.1, 9.07], "body": "Frontteil"}], construction=True)["created"]["curves"][0]
    bl = c("sketch.line", points=[[-6, -25.1], [6, -25.1], [6, -17], [-6, -17]], closed=True, infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{bl[0]}.start", b=ek)
    c("sketch.constraint.coincident", a=f"{bl[0]}.end", b=ek)
    c("sketch.constraint.symmetry", a=f"{bl[2]}.start", b=f"{bl[2]}.end", line="y")
    c("sketch.dimension", entities=[bl[2]], value=12)
    c("sketch.dimension", entities=["origin", f"{bl[2]}.start"], type="vertical", value=17)
    done(c, "Auflagen")
    for sy, nm, extra in ((1, "Auflagen oben", []), (-1, "Auflagen unten + Schraubdom", [{"point": [0, -20]}])):
        prof = [{"point": [sx * 35 + 2.4, sy * 20]} for sx in (1, -1)] + [{"point": [sx * 35, sy * 20]} for sx in (1, -1)] + extra
        c("solid.extrude", sketch="Auflagen", profiles=prof, direction="negative", to=[0, sy * 21.5, 6.28], extend_to_face=True,
          operation="join", targets=["Frontteil"], name=nm)
    c("solid.extrude", sketch="Auflagen", profiles=[{"point": [sx * 35, sy * 20]} for sx in (1, -1) for sy in (1, -1)],
      distance=1.2, operation="join", targets=["Frontteil"], name="Zentrierstifte")

    # Aussparung für die Lasche des Rückteils
    c("sketch.create", plane="YZ", name="Laschen-Aussparung")
    rect(c, -28.5, 8.9, -23.6, 13.5)                       # -23.6: funktional (Lasche -23.9 + 0.3)
    done(c, "Laschen-Aussparung")
    c("solid.extrude", sketch="Laschen-Aussparung", distance=14.6, direction="symmetric", operation="cut",
      targets=["Frontteil"], name="Aussparung")
    # ======================= RÜCKTEIL =======================
    # ---- Rück-Profil (Skizze x = Y, y = Z) ----
    c("sketch.create", plane="YZ", name="Rueck-Profil")
    # Platte + schräge Bodenwand + Einhängezunge (ein Zug)
    pts=[[-21.8,31],[23.8,31],[23.8,28.5],[25,27.3],[25,26],[21.5,26],[20,28.5],[-19.9,28.5],[-23.9,13.5],[-26.5,13.5]]
    r=c("sketch.line", points=pts, closed=True, infer=True)["created"]; L=r["curves"]
    # L: 0 B1B2 top(z31) 1 B2B3 2 B3B4 3 B4B5 4 B5B6 5 B6B7 6 B7B8 7 B8B9 8 B9B10 9 B10B1(stand)
    c("sketch.dimension", entities=["origin", f"{L[9]}.start"], type="horizontal", value=26.5)
    c("sketch.dimension", entities=["origin", f"{L[9]}.start"], type="vertical", value=13.5)
    c("sketch.dimension", entities=[L[9], L[1]], type="angle", value=15)      # Neigung auf dem Tisch
    c("sketch.dimension", entities=["origin", f"{L[0]}.start"], type="vertical", value=31)
    c("sketch.dimension", entities=["origin", f"{L[0]}.end"], type="horizontal", value=23.8)  # funktional: Deckwand 24 - 0.2
    c("sketch.dimension", entities=["origin", f"{L[2]}.start"], type="vertical", value=28.5)
    c("sketch.dimension", entities=[L[2], L[1]], type="angle", value=45)      # Zungenrücken 45° (druckbar, Einhängen)
    c("sketch.dimension", entities=["origin", f"{L[3]}.start"], type="horizontal", value=25)
    c("sketch.dimension", entities=["origin", f"{L[4]}.start"], type="vertical", value=26)
    c("sketch.dimension", entities=["origin", f"{L[5]}.start"], type="horizontal", value=21.5)
    c("sketch.dimension", entities=["origin", f"{L[6]}.start"], type="horizontal", value=20)
    c("sketch.dimension", entities=["origin", f"{L[5]}.end"], type="vertical", value=28.5)
    c("sketch.constraint.parallel", a=L[7], b=L[9])
    c("sketch.dimension", entities=[L[7], L[9]], value=2.5)                   # Wandstärke
    # Keil: Standfläche verlängert, Rückseite senkrecht dazu, Dach bis an die Oberkante der Platte
    fa, fb, fc = c("sketch.line", points=[f"{L[0]}.start", [-17.9, 45.5], [14.9, 36.7], f"{L[0]}.end"])["created"]["curves"]
    c("sketch.constraint.collinear", a=fa, b=L[9])
    c("sketch.dimension", entities=[fa], value=17.5)                   # ESP + 2.5 Drahtraum + Wand
    c("sketch.constraint.perpendicular", a=fa, b=fb)
    c("sketch.dimension", entities=[fb], value=34)
    # Lasche für die Schraube: liegt in der Standebene, Oberkante = Innenkante der Bodenwand
    rr = c("sketch.line", points=[f"{L[8]}.start", [-23.9, 9.2], [-27.6, 9.2], f"{L[9]}.start"], infer=True)["created"]
    ta, tb, tcc = rr["curves"]
    c("sketch.constraint.vertical", line=ta)
    c("sketch.constraint.collinear", a=tcc, b=L[9])
    c("sketch.dimension", entities=["origin", f"{ta}.end"], type="vertical", value=9.2)           # funktional: Aussparung 8.9 + 0.3
    # Klemmrippen: drücken die LCD-Platine (Rückseite Z 13.6) mit 0.2 Vorspannung an die Auflagen
    ra = c("sketch.line", points=[[23.5, 26], [23.5, 13.4], [18.5, 13.4], [10, 28.5]], infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{ra[0]}.start", b=L[4])
    c("sketch.constraint.coincident", a=f"{ra[2]}.end", b=L[6])
    c("sketch.dimension", entities=["origin", f"{ra[0]}.start"], type="horizontal", value=23.5)
    c("sketch.dimension", entities=["origin", f"{ra[0]}.end"], type="vertical", value=13.4)   # funktional
    c("sketch.dimension", entities=["origin", f"{ra[1]}.end"], type="horizontal", value=18.5)
    c("sketch.dimension", entities=["origin", f"{ra[2]}.end"], type="horizontal", value=10)
    rb = c("sketch.line", points=[[-18.5, 28.5], [-18.5, 13.4], [-23, 13.4], [-23.5, 15]], infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{rb[0]}.start", b=L[6])
    c("sketch.constraint.coincident", a=f"{rb[2]}.end", b=L[7])
    c("sketch.dimension", entities=["origin", f"{rb[0]}.start"], type="horizontal", value=18.5)
    c("sketch.dimension", entities=["origin", f"{rb[0]}.end"], type="vertical", value=13.4)
    c("sketch.dimension", entities=["origin", f"{rb[1]}.end"], type="horizontal", value=23)
    c("sketch.dimension", entities=["origin", f"{rb[2]}.end"], type="vertical", value=15)
    done(c, "Rueck-Profil")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [0, 30]}],
      distance=77.6, direction="symmetric", body_name="Rueckteil", name="Rueckplatte")     # funktional: 78 - 2 x 0.2
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [0, 36]}], start_offset=-16.5, distance=32,
      operation="join", targets=["Rueckteil"], name="Keil")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [-25, 11]}], distance=14, direction="symmetric",
      operation="join", targets=["Rueckteil"], name="Lasche")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [21, 18]}, {"point": [-20.5, 20]}], start_offset=35.5, distance=3,
      operation="join", targets=["Rueckteil"], name="Klemmrippen")
    c("solid.mirror", features=["Klemmrippen"], plane="YZ", name="Klemmrippen gespiegelt")

    # ---- ESP-Halterung: Skizzen im Tischsystem (Ursprung C = Standlinie ∩ Rückseite Z 31) ----
    # w: senkrecht zur Standfläche (nach oben, wenn die Anzeige steht), u: entlang der Standfläche nach hinten
    C0 = [0, CY, 31]
    # ESP-Platine 23.7 x 18.2 x 1.6 (ohne Buchse, Buchse steht 1.8 vor): steht senkrecht, Bauteilseite nach vorne,
    # 2.5 frei hinter und unter der Platine für überstehende Drahtenden (Platine u 10.9..12.5, w 5..23.2, X -10.95..12.75)
    c("sketch.create", plane={"origin": C0, "x_dir": list(W), "y_dir": list(U)}, name="ESP-Tasche")
    tp = c("sketch.line", points=[[2.5, -2.5], [32, -2.5], [32, 8], [25, 15], [2.5, 15]], closed=True, infer=True)["created"]["curves"]
    c("sketch.dimension", entities=["origin", f"{tp[0]}.start"], type="horizontal", value=2.5)    # Bodenwand
    c("sketch.dimension", entities=["origin", f"{tp[0]}.start"], type="vertical", value=2.5)
    c("sketch.dimension", entities=[tp[0]], value=29.5)
    c("sketch.dimension", entities=[tp[1]], value=10.5)
    c("sketch.dimension", entities=[tp[3]], value=22.5)              # Dach 45°, druckbar ohne Brücke
    c("sketch.dimension", entities=[tp[4]], value=17.5)               # bis zur Keilrückwand (u 15)
    done(c, "ESP-Tasche")
    c("solid.extrude", sketch="ESP-Tasche", distance=13, distance2=14, operation="cut", targets=["Rueckteil"], name="Tasche")
    # Schnapphaken auf dem Taschenboden (Skizze x = u, y = X): Federarm mit Anschlag hinter der Platine, Rastnase davor
    c("sketch.create", plane={"origin": P(C0, (2.5, W)), "x_dir": list(U), "y_dir": [1, 0, 0]}, name="Schnapphaken")
    hb = ortho(c, [[7.5, -12.6], [14.7, -12.6], [14.7, -11.4], [7.5, -11.4]])       # Federarm 1.2 dick, 0.45 Luft zur Platine (Druckradius)
    nz = c("sketch.line", points=[f"{hb[3]}.start", [9, -10.2], [10.8, -10.2], [10.8, -11.4]], infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{nz[2]}.end", b=hb[2])
    ba = c("sketch.line", points=[[12.6, -11.4], [12.6, -10.2], [13.6, -10.2], [13.6, -11.4]], infer=True)["created"]["curves"]   # Anschlag hinter der Platine
    c("sketch.constraint.coincident", a=f"{ba[0]}.start", b=hb[2])
    c("sketch.constraint.coincident", a=f"{ba[2]}.end", b=hb[2])
    c("sketch.dimension", entities=["origin", f"{ba[0]}.start"], type="horizontal", value=12.6)   # funktional: Platine 12.5 + 0.1
    c("sketch.dimension", entities=["origin", f"{ba[1]}.start"], type="vertical", value=10.2)
    c("sketch.dimension", entities=["origin", f"{ba[1]}.end"], type="horizontal", value=13.6)
    c("sketch.dimension", entities=["origin", f"{nz[0]}.end"], type="horizontal", value=9)
    c("sketch.dimension", entities=["origin", f"{nz[1]}.start"], type="vertical", value=10.2)
    c("sketch.dimension", entities=["origin", f"{nz[1]}.end"], type="horizontal", value=10.8)  # funktional: Platine 10.9 - 0.1
    done(c, "Schnapphaken")
    c("solid.extrude", sketch="Schnapphaken", profiles=[{"point": [11.5, -12]}], distance=20.7, operation="join", targets=["Rueckteil"], name="Federarm")
    c("solid.extrude", sketch="Schnapphaken", profiles=[{"point": [10, -10.8]}, {"point": [13.1, -10.8]}], start_offset=17.7, distance=3, operation="join", targets=["Rueckteil"], name="Rastnase")
    # Verrundung am Fuss des Federarms (Kerbspannung), R1
    F0 = P(C0, (2.5, W))
    c("solid.fillet", body="Rueckteil", radius=1, edges=[P(F0, (11.5, U), (-12.6, (1, 0, 0))), P(F0, (11.5, U), (-11.4, (1, 0, 0)))], name="Verrundung Federarm")
    # Steg in der Mitte hinter der Platine (Lötpads liegen an den Längsrändern), Unterseite 45° (Skizze x = w, y = u)
    c("sketch.create", plane={"origin": C0, "x_dir": list(W), "y_dir": list(U)}, name="Steg")
    sg = c("sketch.line", points=[[13.6, 12.6], [14.6, 12.6], [14.6, 15], [11.2, 15]], closed=True, infer=True)["created"]["curves"]
    c("sketch.dimension", entities=["origin", f"{sg[0]}.start"], type="horizontal", value=13.6)
    c("sketch.dimension", entities=["origin", f"{sg[0]}.start"], type="vertical", value=12.6)    # funktional: Platine 12.5 + 0.1
    c("sketch.dimension", entities=[sg[0]], value=1)
    c("sketch.dimension", entities=["origin", f"{sg[2]}.start"], type="vertical", value=15)      # Keilrückwand
    c("sketch.dimension", entities=[sg[3], sg[2]], type="angle", value=45)
    done(c, "Steg")
    c("solid.extrude", sketch="Steg", distance=11.5, distance2=10, operation="join", targets=["Rueckteil"], name="Steg")
    # Seitenwand USB: Führungen für das Platinenende + runde Öffnung nach Buchsenkontur (Skizze x = w, y = u)
    c("sketch.create", plane={"origin": P(C0, (13, (1, 0, 0))), "x_dir": list(W), "y_dir": list(U)}, name="USB")
    # Führungsblöcke mit Schlitz 2.0 (Platine 1.6 + 2 x 0.2) und rundem Grund R1 statt scharfer Innenecken:
    # die Platinenkanten liegen auf dem Bogen auf (unten bei w 5.0, oben 0.3 Luft), eine Verrundung der
    # Innenecken durch den Drucker kann die Platine nicht mehr klemmen
    rect(c, 2.5, 9.7, 7, 15)
    rect(c, 21.2, 9.7, 25, 15)
    for mid, p0, p1 in ((6.05, 5.6, 6.5), (22.3, 22.9, 21.7)):
        g = c("sketch.slot.center_to_center", p0=[p0, 11.7], p1=[p1, 11.7], width=2)
        c("sketch.constraint.horizontal", line=g["centre_line"])
        c("sketch.dimension", entities=[g["curves"][1]], type="diameter", value=2)     # funktional: 1.6 + 2 x 0.2
        c("sketch.dimension", entities=[g["centre_line"]], value=abs(p1 - p0))   # funktional
        c("sketch.dimension", entities=["origin", g["middle"]], type="horizontal", value=mid)
        c("sketch.dimension", entities=["origin", g["middle"]], type="vertical", value=11.7)  # funktional: Platinenmitte
    sl = c("sketch.slot.center_to_center", p0=[11.1, 9.3], p1=[17.1, 9.3], width=7)
    c("sketch.constraint.horizontal", line=sl["centre_line"])
    c("sketch.dimension", entities=[sl["curves"][1]], type="diameter", value=7)       # Buchse 3.26 + Steckerkörper (max. 6.5)
    c("sketch.dimension", entities=[sl["centre_line"]], value=6)                     # Länge 13 (Buchse 8.94, Stecker max. 12.35)
    c("sketch.dimension", entities=["origin", sl["middle"]], type="horizontal", value=14.1)   # funktional: Platinenmitte
    c("sketch.dimension", entities=["origin", sl["middle"]], type="vertical", value=9.3)      # funktional: Buchsenmitte (10.9 - 3.26 / 2)
    done(c, "USB")
    c("solid.extrude", sketch="USB", profiles=[{"point": [3.5, 14]}, {"point": [24, 14]}], distance=1, direction="negative",
      operation="join", targets=["Rueckteil"], name="Fuehrungen")
    c("solid.extrude", sketch="USB", profiles=[{"point": [14.1, 9.3]}], distance=3, operation="cut", targets=["Rueckteil"], name="USB-Oeffnung")
    # Senkschraube M2 x 8 (ISO 7046), senkrecht zur Standfläche, Kopf bündig (Skizze x = X, y = -u)
    c("sketch.create", plane={"origin": C0, "x_dir": [1, 0, 0], "y_dir": [0, -S, -CO]}, name="Schraube")
    sp = c("sketch.circle.center", center=[0, 20.5], diameter=1.6)["created"]["curves"][0]
    c("sketch.constraint.coincident", a=f"{sp}.center", b="y")
    c("sketch.dimension", entities=["origin", f"{sp}.center"], type="vertical", value=20.5)
    c("sketch.dimension", entities=[sp], type="diameter", value=1.6)              # Kernloch M2
    done(c, "Schraube")
    c("solid.hole", sketch="Schraube", points=[f"{sp}.center"], diameter=2.4, type="countersink", cs_diameter=4, cs_angle=90,
      targets=["Rueckteil"], name="Senkbohrung")
    c("solid.extrude", sketch="Schraube", distance="6+3.5", operation="cut", targets=["Frontteil"], name="Kernloch")

    # Druckflächen: Frontteil auf der Front, Rückteil auf der Standfläche
    c("body.print_face", body="Frontteil", point=[0, 10, 0])
    c("body.print_face", body="Rueckteil", point=P(C0, (-10, U), (30, (1, 0, 0))))

    c("browser.visibility", visible=False, items=["O", "X", "Y", "Z", "XY", "XZ", "YZ"])              # Ursprung ausgeblendet (wie im Repo-Stand)
    c("inspect.section", plane="YZ", at=0, save="Section 1")       # Schnitt durch die Schraube
    c("inspect.section", clear=True)
    insp = d.inspect_design(measure=False, sketches=True)
    print("timeline issues:", [(x["name"], x["error"], x["warning"]) for x in insp["timeline"] if x["error"] or x["warning"]])
    print("features:", len(insp["timeline"]), [x["name"] for x in insp["timeline"]])
    c("file.save", path=f"{OUT}/abfahrtsanzeige_gehaeuse.sc")
