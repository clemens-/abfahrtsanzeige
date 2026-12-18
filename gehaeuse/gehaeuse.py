"""Gehäuse für LCD2004 + I2C-Modul + Waveshare ESP32-C6-Zero im Stil von tramli.

Drei Teile:
  Frontteil  Strangprofil mit flachen 35°-Fasen, hält das LCD
  Rückwand   schliesst das Gehäuse, klemmt die LCD-Platine, Standfläche 15°
  Keil       schmale Stütze hinten (nur so breit wie der ESP), nimmt den ESP auf;
             der USB-C-Stecker führt seitlich hinaus und ist von vorne verdeckt

Alle Masse stehen als Bemassung in den Skizzen (Raster 0,5 mm, funktionale
Ausnahmen kommentiert). Koordinaten: X = Breite, Y = Höhe entlang der Front,
Z = Tiefe (Front bei Z = 0). Aufruf: python gehaeuse.py [AUSGABEORDNER]
"""
import sys

import solidcraft as sc

OUT = sys.argv[1] if len(sys.argv) > 1 else "."


def done(c, name):
    s = c("sketch.solve")
    assert s["dof"] == 0, f"{name}: {s['dof']} Freiheitsgrade offen"
    c("sketch.finish")


def corner_rect(c, w, h, construction=True):
    """Mittiges Rechteck w x h (z. B. Lochbild), Mittelpunkt im Ursprung."""
    r = c("sketch.draw.dimensioned", command="sketch.rectangle.center",
          params={"center": [0, 0], "corner": [w / 2, h / 2], "construction": construction},
          dimensions={"width": w, "height": h})
    return r


with sc.headless() as d:
    def c(cid, **p):
        return d._command(cid, p, {})

    # ======================= FRONTTEIL =======================
    # Profil (Skizze x = Y, Skizze y = Z): Front 46 hoch, Fase bis 66 auf 7 Tiefe (35°), Tiefe 13.5
    c("sketch.create", plane="YZ", name="Front-Profil")
    c("sketch.line", points=[[23, 0], [33, 7], [33, 13.5], [-33, 13.5], [-33, 7], [-23, 0]], closed=True, infer=True)
    c("sketch.constraint.symmetry", a="l1.start", b="l5.end", line="y")
    c("sketch.constraint.symmetry", a="l1.end", b="l4.end", line="y")
    c("sketch.constraint.collinear", a="l6", b="x")
    c("sketch.dimension", entities=["l6"], value=46)
    c("sketch.dimension", entities=["l3"], value=66)
    c("sketch.dimension", entities=["origin", "l1.end"], type="vertical", value=7)
    c("sketch.dimension", entities=["origin", "l2.end"], type="vertical", value=13.5)   # LCD-Platine hinten 13.6
    done(c, "Front-Profil")
    c("solid.extrude", sketch="Front-Profil", distance=104, direction="symmetric", body_name="Frontteil", name="Frontkoerper")
    c("solid.shell", body="Frontteil", faces=[[0, 0, 13.5]], thickness=2.5, name="Frontschale")

    # Sichtfenster 79 x 27 (Sichtbereich LCD 77 x 25.2)
    c("sketch.create", plane="XY", name="Fenster")
    c("sketch.draw.dimensioned", command="sketch.rectangle.center",
      params={"center": [0, 0], "corner": [39.5, 13.5]}, dimensions={"width": 79, "height": 27})
    done(c, "Fenster")
    c("solid.extrude", sketch="Fenster", distance=5, operation="cut", targets=["Frontteil"], name="Sichtfenster")

    # Displaydome: Ø7 mit Kernloch Ø2.1 (M2.5), auf der Platinenfront Z = 12, bis zur Fase
    c("sketch.create", plane="XY", offset=12, name="Dome-Front")
    r = corner_rect(c, 93, 55)
    corners = list(r["created"]["points"][:4]) if "corners" not in r else list(r["corners"].values())
    outer, inner = [], []
    for p in corners:
        outer.append(c("sketch.circle.center", center=p, diameter=7)["created"]["curves"][0])
    for p in corners:
        inner.append(c("sketch.circle.center", center=p, diameter=2.1)["created"]["curves"][0])
    c("sketch.constraint.equal", curves=outer)
    c("sketch.constraint.equal", curves=inner)
    c("sketch.dimension", entities=[outer[0]], type="diameter", value=7)
    c("sketch.dimension", entities=[inner[0]], type="diameter", value=2.1)        # Kernloch M2.5 in PETG/PLA
    done(c, "Dome-Front")
    for sy, nm in ((1, "Displaydome oben"), (-1, "Displaydome unten")):
        # bis auf die innere Fasenfläche (Punkt auf der Fläche, Z = 10.05 - 5 * 0.7)
        c("solid.extrude", sketch="Dome-Front", profiles=[{"point": [sx * 46.5 + 2.5, sy * 27.5]} for sx in (1, -1)],
          direction="negative", to=[0, sy * 28, 6.55], extend_to_face=True,
          operation="join", targets=["Frontteil"], name=nm)

    # ======================= RÜCKWAND + KEIL =======================
    # Profil: Rückwand-Viereck, Keil-Dreieck und Freischnitt unter der Standfläche
    c("sketch.create", plane="YZ", name="Rueck-Profil")
    c("sketch.line", points=[[33, 13.5], [33, 31], [-28.3, 31], [-33, 13.5]], closed=True, infer=True)
    c("sketch.constraint.symmetry", a="l1.start", b="l3.end", line="y")
    c("sketch.dimension", entities=["l4"], value=66)
    c("sketch.dimension", entities=["origin", "l1.start"], type="vertical", value=13.5)
    c("sketch.dimension", entities=["origin", "l1.end"], type="vertical", value=31)
    c("sketch.dimension", entities=["l3", "l1"], type="angle", value=15)               # Neigung auf dem Tisch
    # Keil: Standfläche verlängert, Rückseite senkrecht dazu (steht senkrecht auf dem Tisch)
    fa, fb = c("sketch.line", points=["l2.end", [-24.3, 46], [31.5, 31]])["created"]["curves"]
    c("sketch.constraint.collinear", a=fa, b="l3")
    c("sketch.dimension", entities=[fa], value=15.5)
    c("sketch.constraint.perpendicular", a=fa, b=fb)
    c("sketch.constraint.coincident", a=f"{fb}.end", b="l2")
    # Freischnitt unter der Standfläche (kürzt die unteren Klemmdome)
    ta = c("sketch.line", points=["l3.end", [-38, 13.5], [-38, 31], "l2.end"], infer=True)["created"]["curves"][0]
    c("sketch.dimension", entities=["origin", f"{ta}.end"], type="horizontal", value=38)
    done(c, "Rueck-Profil")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [0, 20]}], distance=104, direction="symmetric",
      body_name="Rueckwand", name="Rueckkoerper")
    c("solid.shell", body="Rueckwand", faces=[[0, 0, 13.5]], thickness=2.5, name="Rueckschale")
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [-7, 36]}], distance=31, direction="symmetric",
      operation="new", body_name="Keil", name="Keilkoerper")

    # Klemmdome Ø8 von der Rückwand bis an die LCD-Platine (Z 31 -> 13.6), Schrauben M2.5 x 20
    c("sketch.create", plane="XY", offset=31, name="Dome-Rueck")
    r = corner_rect(c, 93, 55)
    corners_b = list(r["created"]["points"][:4]) if "corners" not in r else list(r["corners"].values())
    posts = [c("sketch.circle.center", center=p, diameter=8)["created"]["curves"][0] for p in corners_b]
    c("sketch.constraint.equal", curves=posts)
    c("sketch.dimension", entities=[posts[0]], type="diameter", value=8)
    done(c, "Dome-Rueck")
    c("solid.extrude", sketch="Dome-Rueck", profiles=[{"point": [sx * 46.5 + 2, sy * 27.5]} for sx in (1, -1) for sy in (1, -1)],
      distance=17.4, direction="negative", operation="join", targets=["Rueckwand"], name="Klemmdome")   # bis Platine 13.6
    c("solid.extrude", sketch="Rueck-Profil", profiles=[{"point": [-35, 20]}], distance=110, direction="symmetric",
      operation="cut", targets=["Rueckwand"], name="Freischnitt")
    c("solid.hole", sketch="Dome-Rueck", points=corners_b, diameter=2.9, type="counterbore",
      cb_diameter=5.2, cb_depth=3.5, depth=17.5, name="Schraubenloecher")

    # ESP-Tasche 26 x 18.5 durch Rückwand in den Keil (Boden Z = 38) + 2 Schrauben M2.5 x 8 für den Keil
    c("sketch.create", plane="XY", offset=28.5, name="ESP-Tasche")
    r = c("sketch.draw.dimensioned", command="sketch.rectangle.center",
          params={"center": [0, -14.5], "corner": [13, -5.25]}, dimensions={"width": 26, "height": 18.5})
    cen = r["created"]["points"][4]
    c("sketch.constraint.coincident", a=cen, b="y")
    c("sketch.dimension", entities=["origin", cen], type="vertical", value=14.5)
    holes = []
    for sx in (1, -1):
        big = c("sketch.circle.center", center=[sx * 8, 0], diameter=2.9)
        cp = big["created"]["points"][0] if big["created"]["points"] else None
        holes.append(big["created"]["curves"][0])
        small = c("sketch.circle.center", center=f"{holes[-1]}.center", diameter=2.1)
        holes.append(small["created"]["curves"][0])
        c("sketch.constraint.coincident", a=f"{holes[-2]}.center", b="x")
    c("sketch.constraint.symmetry", a=f"{holes[0]}.center", b=f"{holes[2]}.center", line="y")
    c("sketch.dimension", entities=["origin", f"{holes[0]}.center"], type="horizontal", value=8)
    c("sketch.constraint.equal", curves=[holes[0], holes[2]])
    c("sketch.constraint.equal", curves=[holes[1], holes[3]])
    c("sketch.dimension", entities=[holes[0]], type="diameter", value=2.9)
    c("sketch.dimension", entities=[holes[1]], type="diameter", value=2.1)
    done(c, "ESP-Tasche")
    c("solid.extrude", sketch="ESP-Tasche", profiles=[{"point": [0, -14.5]}], distance=9.5, operation="cut",
      targets=["Rueckwand", "Keil"], name="Tasche")
    c("solid.extrude", sketch="ESP-Tasche", profiles=[{"point": [sx * 8 + 1.25, 0]} for sx in (1, -1)] + [{"point": [sx * 8, 0]} for sx in (1, -1)],
      distance=2.5, operation="cut", targets=["Rueckwand"], name="Keilschrauben")
    c("solid.extrude", sketch="ESP-Tasche", profiles=[{"point": [sx * 8, 0]} for sx in (1, -1)],
      distance=8.5, operation="cut", targets=["Keil"], name="Keilkernloch")

    # USB-C-Öffnung 13.5 x 7.5 in der rechten Keilwand (Steckermitte Z 35.4 = Taschenboden 38 - Platine 1 - 1.6)
    c("sketch.create", plane="YZ", offset=13, name="USB")
    r = c("sketch.draw.dimensioned", command="sketch.rectangle.center",
          params={"center": [-14.5, 35.4], "corner": [-7.75, 39.15]}, dimensions={"width": 13.5, "height": 7.5})
    cu = r["created"]["points"][4]
    c("sketch.dimension", entities=["origin", cu], type="horizontal", value=14.5)
    c("sketch.dimension", entities=["origin", cu], type="vertical", value=35.4)
    done(c, "USB")
    c("solid.extrude", sketch="USB", distance=3, operation="cut", targets=["Keil"], name="USB-Oeffnung")

    # Druckflächen
    c("body.print_face", body="Frontteil", point=[0, 20, 0])
    c("body.print_face", body="Rueckwand", point=[35, 20, 31])
    c("body.print_face", body="Keil", point=[0, -26.3, 38.5])

    print(d.changes())
    insp = d.inspect_design(measure=False, sketches=True)
    print("timeline issues:", [(x["name"], x["error"], x["warning"]) for x in insp["timeline"] if x["error"] or x["warning"]])
    print("features:", len(insp["timeline"]), [x["name"] for x in insp["timeline"]])
    c("file.save", path=f"{OUT}/abfahrtsanzeige_gehaeuse.sc")
