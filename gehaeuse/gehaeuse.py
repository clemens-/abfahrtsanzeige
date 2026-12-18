"""Gehäuse für LCD2004 + I2C-Modul + Waveshare ESP32-C6-Zero im Stil von tramli (v4).

Zwei Teile:
  Frontteil  Profil mit flachen 35°-Fasen; Deck- und Seitenwände reichen bis hinten (Z 31).
             Auflagen mit Zentrierstiften Ø2.2 in den LCD-Löchern, Schraubdom unten.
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
CY = -33 + 17.5 * math.tan(T)             # Standlinie bei Z 31 (folgt aus den Skizzen)
W = (0, CO, -S)                           # senkrecht zur Standfläche
U = (0, S, CO)                            # entlang der Standfläche nach hinten


def P(base, *terms):
    v = list(base)
    for k, vec in terms:
        v = [a + k * b for a, b in zip(v, vec)]
    return [round(a, 9) for a in v]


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
    c("sketch.line", points=[[23, 0], [33, 7], [33, 31], [-28.3, 31], [-34.5, 8], [-23, 0]], closed=True, infer=True)
    c("sketch.constraint.symmetry", a="l1.start", b="l5.end", line="y")
    c("sketch.constraint.collinear", a="l6", b="x")
    c("sketch.dimension", entities=["l6"], value=46)
    c("sketch.dimension", entities=["origin", "l1.end"], type="horizontal", value=33)
    c("sketch.dimension", entities=["origin", "l1.end"], type="vertical", value=7)
    c("sketch.dimension", entities=["origin", "l2.end"], type="vertical", value=31)
    # untere Fase spiegelbildlich zur oberen (Hilfslinie bis Y -33 / Z 7), läuft bis auf die Standebene
    hm = c("sketch.line", points=["l5.end", [-33, 7]], construction=True)["created"]["curves"][0]
    c("sketch.constraint.symmetry", a=f"{hm}.end", b="l1.end", line="y")
    c("sketch.constraint.coincident", a="l4.end", b=hm)
    # Standebene: 15° geneigt, durch Y -33 / Z 13.5 (Unterkante der LCD-Platine + Wand)
    dp = c("sketch.point", point=[-33, 13.5])["created"]["points"][0]
    c("sketch.constraint.coincident", a=dp, b="l4")
    c("sketch.dimension", entities=["origin", dp], type="horizontal", value=33)
    c("sketch.dimension", entities=["origin", dp], type="vertical", value=13.5)
    c("sketch.dimension", entities=["l4", "l2"], type="angle", value=15)
    # Streifen der schrägen Bodenwand (gehört zum Rückteil) – wird nach dem Schalen herausgeschnitten
    s = c("sketch.line", points=["l3.end", [-25.5, 31], [-30, 13.5], dp], infer=True)["created"]
    sa, sb, sc_ = s["curves"]
    c("sketch.constraint.coincident", a=f"{sa}.end", b="l3")
    c("sketch.dimension", entities=["origin", f"{sa}.end"], type="horizontal", value=25.5)
    c("sketch.dimension", entities=["origin", f"{sb}.end"], type="horizontal", value=30)
    # Tasche für die Einhängezunge des Rückteils (Unterseite Deckwand)
    zp = c("sketch.line", points=[[30.5, 25.5], [31.8, 25.5], [31.8, 27.7], [30.5, 29]], closed=True, infer=True)["created"]["curves"]
    c("sketch.dimension", entities=["origin", f"{zp[0]}.start"], type="horizontal", value=30.5)
    c("sketch.dimension", entities=["origin", f"{zp[0]}.start"], type="vertical", value=25.5)
    c("sketch.dimension", entities=[zp[0]], value=1.3)          # funktional: Zunge 31.5 + 0.3
    c("sketch.dimension", entities=[zp[1]], value=2.2)          # funktional: 45°-Dach 0.5 über der Zunge
    c("sketch.dimension", entities=[zp[3]], value=3.5)
    done(c, "Front-Profil")
    pts = [{"point": [0, 5]}, {"point": [-29.5, 25]}, {"point": [31.2, 27]}]
    c("solid.extrude", sketch="Front-Profil", profiles=pts, distance=104, direction="symmetric", body_name="Frontteil", name="Frontkoerper")
    c("solid.shell", body="Frontteil", faces=[[0, 0, 31]], thickness=2.5, name="Frontschale")
    c("solid.extrude", sketch="Front-Profil", profiles=pts[1:], distance=99, direction="symmetric", operation="cut",
      targets=["Frontteil"], name="Rueckteil-Freiraum")

    c("sketch.create", plane="XY", name="Fenster")
    c("sketch.draw.dimensioned", command="sketch.rectangle.center",
      params={"center": [0, 0], "corner": [39.5, 13.5]}, dimensions={"width": 79, "height": 27})
    done(c, "Fenster")
    c("solid.extrude", sketch="Fenster", distance=5, operation="cut", targets=["Frontteil"], name="Sichtfenster")

    # Auflagen Ø7 mit Zentrierstiften Ø2.2 (LCD-Löcher Ø2.5), Schraubdom unten
    c("sketch.create", plane="XY", offset=12, name="Auflagen")
    r = c("sketch.draw.dimensioned", command="sketch.rectangle.center",
          params={"center": [0, 0], "corner": [46.5, 27.5], "construction": True}, dimensions={"width": 93, "height": 55})
    corners = list(r["created"]["points"][:4])
    outer = [c("sketch.circle.center", center=p, diameter=7)["created"]["curves"][0] for p in corners]
    pins = [c("sketch.circle.center", center=p, diameter=2.2)["created"]["curves"][0] for p in corners]
    c("sketch.constraint.equal", curves=outer); c("sketch.constraint.equal", curves=pins)
    c("sketch.dimension", entities=[outer[0]], type="diameter", value=7)
    c("sketch.dimension", entities=[pins[0]], type="diameter", value=2.2)   # funktional: Loch Ø2.5
    b = c("sketch.draw.dimensioned", command="sketch.rectangle.center",
          params={"center": [0, -26.25], "corner": [6, -22]}, dimensions={"width": 12, "height": 8.5})
    bc = b["created"]["points"][4]
    c("sketch.constraint.coincident", a=bc, b="y")
    c("sketch.dimension", entities=["origin", bc], type="vertical", value=26.25)
    done(c, "Auflagen")
    for sy, nm, extra in ((1, "Auflagen oben", []), (-1, "Auflagen unten + Schraubdom", [{"point": [0, -26]}])):
        prof = [{"point": [sx * 46.5 + 2.5, sy * 27.5]} for sx in (1, -1)] + [{"point": [sx * 46.5, sy * 27.5]} for sx in (1, -1)] + extra
        c("solid.extrude", sketch="Auflagen", profiles=prof, direction="negative", to=[0, sy * 28, 6.55], extend_to_face=True,
          operation="join", targets=["Frontteil"], name=nm)
    c("solid.extrude", sketch="Auflagen", profiles=[{"point": [sx * 46.5, sy * 27.5]} for sx in (1, -1) for sy in (1, -1)],
      distance=1.4, operation="join", targets=["Frontteil"], name="Zentrierstifte")

    # Aussparung für die Lasche des Rückteils
    c("sketch.create", plane="YZ", name="Laschen-Aussparung")
    rect(c, -35, 8.9, -30.1, 13.5)                         # -30.1: funktional (Lasche -30.4 + 0.3)
    done(c, "Laschen-Aussparung")
    c("solid.extrude", sketch="Laschen-Aussparung", distance=14.6, direction="symmetric", operation="cut",
      targets=["Frontteil"], name="Aussparung")
    # ======================= RÜCKTEIL =======================
    # ---- Rück-Profil (Skizze x = Y, y = Z) ----
    c("sketch.create", plane="YZ", name="Rueck-Profil")
    # Platte + schräge Bodenwand + Einhängezunge (ein Zug)
    pts=[[-28.3,31],[30.3,31],[30.3,28.5],[31.5,27.3],[31.5,26],[28,26],[26.5,28.5],[-26.4,28.5],[-30.4,13.5],[-33,13.5]]
    r=c("sketch.line", points=pts, closed=True, infer=True)["created"]; L=r["curves"]
    # L: 0 B1B2 top(z31) 1 B2B3 2 B3B4 3 B4B5 4 B5B6 5 B6B7 6 B7B8 7 B8B9 8 B9B10 9 B10B1(stand)
    c("sketch.dimension", entities=["origin", f"{L[9]}.start"], type="horizontal", value=33)
    c("sketch.dimension", entities=["origin", f"{L[9]}.start"], type="vertical", value=13.5)
    c("sketch.dimension", entities=[L[9], L[1]], type="angle", value=15)      # Neigung auf dem Tisch
    c("sketch.dimension", entities=["origin", f"{L[0]}.start"], type="vertical", value=31)
    c("sketch.dimension", entities=["origin", f"{L[0]}.end"], type="horizontal", value=30.3)  # funktional: Deckwand 30.5 - 0.2
    c("sketch.dimension", entities=["origin", f"{L[2]}.start"], type="vertical", value=28.5)
    c("sketch.dimension", entities=[L[2], L[1]], type="angle", value=45)      # Zungenrücken 45° (druckbar, Einhängen)
    c("sketch.dimension", entities=["origin", f"{L[3]}.start"], type="horizontal", value=31.5)
    c("sketch.dimension", entities=["origin", f"{L[4]}.start"], type="vertical", value=26)
    c("sketch.dimension", entities=["origin", f"{L[5]}.start"], type="horizontal", value=28)
    c("sketch.dimension", entities=["origin", f"{L[6]}.start"], type="horizontal", value=26.5)
    c("sketch.dimension", entities=["origin", f"{L[5]}.end"], type="vertical", value=28.5)
    c("sketch.constraint.parallel", a=L[7], b=L[9])
    c("sketch.dimension", entities=[L[7], L[9]], value=2.5)                   # Wandstärke
    # Keil: Standfläche verlängert, Rückseite senkrecht dazu
    fa, fb = c("sketch.line", points=[f"{L[0]}.start", [-24.4, 45.5], [29.6, 31]])["created"]["curves"]
    c("sketch.constraint.collinear", a=fa, b=L[9])
    c("sketch.dimension", entities=[fa], value=15)
    c("sketch.constraint.perpendicular", a=fa, b=fb)
    c("sketch.constraint.coincident", a=f"{fb}.end", b=L[0])
    # Lasche für die Schraube: liegt in der Standebene, Oberkante = Innenkante der Bodenwand
    rr = c("sketch.line", points=[f"{L[8]}.start", [-30.4, 9.2], [-34.2, 9.2], f"{L[9]}.start"], infer=True)["created"]
    ta, tb, tcc = rr["curves"]
    c("sketch.constraint.vertical", line=ta)
    c("sketch.constraint.collinear", a=tcc, b=L[9])
    c("sketch.dimension", entities=["origin", f"{ta}.end"], type="vertical", value=9.2)           # funktional: Aussparung 8.9 + 0.3
    # Klemmrippen: drücken die LCD-Platine (Rückseite Z 13.6) mit 0.2 Vorspannung an die Auflagen
    ra = c("sketch.line", points=[[30, 26], [30, 13.4], [25, 13.4], [16.5, 28.5]], infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{ra[0]}.start", b=L[4])
    c("sketch.constraint.coincident", a=f"{ra[2]}.end", b=L[6])
    c("sketch.dimension", entities=["origin", f"{ra[0]}.start"], type="horizontal", value=30)
    c("sketch.dimension", entities=["origin", f"{ra[0]}.end"], type="vertical", value=13.4)   # funktional
    c("sketch.dimension", entities=["origin", f"{ra[1]}.end"], type="horizontal", value=25)
    c("sketch.dimension", entities=["origin", f"{ra[2]}.end"], type="horizontal", value=16.5)
    rb = c("sketch.line", points=[[-25, 28.5], [-25, 13.4], [-29.5, 13.4], [-30.0, 15]], infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{rb[0]}.start", b=L[6])
    c("sketch.constraint.coincident", a=f"{rb[2]}.end", b=L[7])
    c("sketch.dimension", entities=["origin", f"{rb[0]}.start"], type="horizontal", value=25)
    c("sketch.dimension", entities=["origin", f"{rb[0]}.end"], type="vertical", value=13.4)
    c("sketch.dimension", entities=["origin", f"{rb[1]}.end"], type="horizontal", value=29.5)
    c("sketch.dimension", entities=["origin", f"{rb[2]}.end"], type="vertical", value=15)
    done(c, "Rueck-Profil")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [0, 30]}],
      distance=98.6, direction="symmetric", body_name="Rueckteil", name="Rueckplatte")     # funktional: 99 - 2 x 0.2
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [-15, 35]}], start_offset=-18, distance=33.5,
      operation="join", targets=["Rueckteil"], name="Keil")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [-32, 10]}], distance=14, direction="symmetric",
      operation="join", targets=["Rueckteil"], name="Lasche")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [27, 18]}, {"point": [-27, 18]}], start_offset=45, distance=3,
      operation="join", targets=["Rueckteil"], name="Klemmrippen")
    c("solid.mirror", features=["Klemmrippen"], plane="YZ", name="Klemmrippen gespiegelt")

    # ---- ESP-Halterung: Skizzen im Tischsystem (Ursprung C = Standlinie ∩ Rückseite Z 31) ----
    # w: senkrecht zur Standfläche (nach oben, wenn die Anzeige steht), u: entlang der Standfläche nach hinten
    C0 = [0, CY, 31]
    c("sketch.create", plane={"origin": C0, "x_dir": list(W), "y_dir": list(U)}, name="ESP-Tasche")
    tp = c("sketch.line", points=[[2.5, -2.5], [30, -2.5], [30, 5], [22.5, 12.5], [2.5, 12.5]], closed=True, infer=True)["created"]["curves"]
    c("sketch.dimension", entities=["origin", f"{tp[0]}.start"], type="horizontal", value=2.5)    # Bodenwand
    c("sketch.dimension", entities=["origin", f"{tp[0]}.start"], type="vertical", value=2.5)
    c("sketch.dimension", entities=[tp[0]], value=27.5)
    c("sketch.dimension", entities=[tp[1]], value=7.5)
    c("sketch.dimension", entities=[tp[3]], value=20)                # Dach 45°, druckbar ohne Brücke
    c("sketch.dimension", entities=[tp[4]], value=15)                 # bis zur Keilrückwand (u 12.5)
    done(c, "ESP-Tasche")
    c("solid.extrude", sketch="ESP-Tasche", distance=13, distance2=15.5, operation="cut", targets=["Rueckteil"], name="Tasche")
    # Schnapphaken auf dem Taschenboden (Skizze x = u, y = X)
    c("sketch.create", plane={"origin": P(C0, (2.5, W)), "x_dir": list(U), "y_dir": [1, 0, 0]}, name="Schnapphaken")
    hb = rect(c, 9, -14.2, 12.2, -13)
    nz = c("sketch.line", points=[[9, -13], [10.4, -12], [11.4, -12], [11.4, -13]], infer=True)["created"]["curves"]
    c("sketch.constraint.coincident", a=f"{nz[0]}.start", b=f"{hb[2]}.end")
    c("sketch.constraint.coincident", a=f"{nz[2]}.end", b=hb[2])
    c("sketch.dimension", entities=["origin", f"{nz[0]}.end"], type="horizontal", value=10.4)
    c("sketch.dimension", entities=["origin", f"{nz[1]}.start"], type="vertical", value=12)
    c("sketch.dimension", entities=["origin", f"{nz[1]}.end"], type="horizontal", value=11.4)
    done(c, "Schnapphaken")
    c("solid.extrude", sketch="Schnapphaken", profiles=[{"point": [10.6, -13.6]}], distance=18, operation="join", targets=["Rueckteil"], name="Federarm")
    c("solid.extrude", sketch="Schnapphaken", profiles=[{"point": [10.8, -12.5]}], start_offset=15, distance=3, operation="join", targets=["Rueckteil"], name="Rastnase")
    # Seitenwand USB: Haltelippen + runde Öffnung nach Buchsenkontur (Skizze x = w, y = u)
    c("sketch.create", plane={"origin": P(C0, (13, (1, 0, 0))), "x_dir": list(W), "y_dir": list(U)}, name="USB")
    rect(c, 2.5, 10.4, 4.5, 11.4)
    rect(c, 18.5, 10.4, 20.5, 11.4)
    sl = c("sketch.slot.center_to_center", p0=[8.5, 9.9], p1=[14.5, 9.9], width=7)
    c("sketch.constraint.horizontal", line=sl["centre_line"])
    c("sketch.dimension", entities=[sl["curves"][1]], type="diameter", value=7)       # Buchse 3.26 + Steckerkörper (max. 6.5)
    c("sketch.dimension", entities=[sl["centre_line"]], value=6)                     # Länge 13 (Buchse 8.94, Stecker max. 12.35)
    c("sketch.dimension", entities=["origin", sl["middle"]], type="horizontal", value=11.5)   # Platinenmitte
    c("sketch.dimension", entities=["origin", sl["middle"]], type="vertical", value=9.9)      # funktional: Buchsenmitte
    done(c, "USB")
    c("solid.extrude", sketch="USB", profiles=[{"point": [3.5, 10.9]}, {"point": [19.5, 10.9]}], distance=1, direction="negative",
      operation="join", targets=["Rueckteil"], name="Haltelippen")
    c("solid.extrude", sketch="USB", profiles=[{"point": [11.5, 9.9]}], distance=3, operation="cut", targets=["Rueckteil"], name="USB-Oeffnung")
    # Senkschraube M2 x 8 (ISO 7046), senkrecht zur Standfläche, Kopf bündig (Skizze x = X, y = -u)
    c("sketch.create", plane={"origin": C0, "x_dir": [1, 0, 0], "y_dir": [0, -S, -CO]}, name="Schraube")
    sp = c("sketch.circle.center", center=[0, 20.5], diameter=1.6)["created"]["curves"][0]
    c("sketch.constraint.coincident", a=f"{sp}.center", b="y")
    c("sketch.dimension", entities=["origin", f"{sp}.center"], type="vertical", value=20.5)
    c("sketch.dimension", entities=[sp], type="diameter", value=1.6)              # Kernloch M2
    done(c, "Schraube")
    c("solid.hole", sketch="Schraube", points=[f"{sp}.center"], diameter=2.4, type="countersink", cs_diameter=4, cs_angle=90,
      depth=3.5, targets=["Rueckteil"], name="Senkbohrung")
    c("solid.extrude", sketch="Schraube", start_offset=3.5, distance=6, operation="cut", targets=["Frontteil"], name="Kernloch")

    # Druckflächen: Frontteil auf der Front, Rückteil auf der Standfläche
    c("body.print_face", body="Frontteil", point=[0, 20, 0])
    c("body.print_face", body="Rueckteil", point=P(C0, (-10, U), (30, (1, 0, 0))))

    insp = d.inspect_design(measure=False, sketches=True)
    print("timeline issues:", [(x["name"], x["error"], x["warning"]) for x in insp["timeline"] if x["error"] or x["warning"]])
    print("features:", len(insp["timeline"]), [x["name"] for x in insp["timeline"]])
    c("file.save", path=f"{OUT}/abfahrtsanzeige_gehaeuse.sc")
