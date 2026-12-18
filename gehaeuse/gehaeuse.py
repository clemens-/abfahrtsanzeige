"""Gehäuse für LCD2004 + I2C-Modul + Waveshare ESP32-C6-Zero im Stil von tramli.

Strangprofil mit grossen Frontfasen. Das Hinterteil ist ein Keil, auf dessen
Unterseite die Anzeige um STAND_DEG nach hinten geneigt auf dem Tisch steht.
Der USB-C-Stecker des ESP führt seitlich (rechts, von vorne gesehen) hinaus.

Koordinaten: X = Breite, Y = Höhe entlang der Front (oben = +Y), Z = Tiefe
(Front bei Z = 0, nach hinten positiv). Aufruf: python gehaeuse.py [AUSGABEORDNER]
"""
import json
import math
import sys

import solidcraft as sc

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# ---------- Bauteile (LCD2004 Standardmasse, bitte nachmessen) ----------
PCB_W, PCB_H, PCB_T = 98.0, 60.0, 1.6
HOLE_DX, HOLE_DY = 93.0, 55.0
VA_W, VA_H = 77.0, 25.2           # Sichtbereich, mittig auf der Platine
BEZEL_H = 9.5                     # Metallrahmen-Front bis Platinen-Front
ESP_W, ESP_L = 18.0, 25.5
ESP_PCB, USB_ABOVE_PCB = 1.0, 1.6

# ---------- Gehäuse ----------
STAND_DEG = 15.0                  # Neigung der Front nach hinten auf dem Tisch
CLR = 0.5
WALL = 2.5                        # Frontteil
WALL_K = 3.0                      # Keil (Schlüssellöcher in der Rückwand)
FRONT_HALF = 25.0                 # halbe Höhe der Frontfläche
TOP_HALF = 33.0                   # halbe Gesamthöhe
CHAMFER = TOP_HALF - FRONT_HALF   # 45°-Fase, 8 mm
DEPTH_TOP = 31.0                  # Tiefe oben (Platz für das I2C-Modul)
WIN_MARGIN, WIN_CHAMFER = 0.5, 1.2

IN_W, IN_H = PCB_W + 2 * CLR, PCB_H + 2 * CLR
W = IN_W + 2 * WALL               # 104
t = math.tan(math.radians(STAND_DEG))
c15, s15 = math.cos(math.radians(STAND_DEG)), math.sin(math.radians(STAND_DEG))

Z_PCB_FRONT = WALL + BEZEL_H      # 12.0
Z_PCB_BACK = Z_PCB_FRONT + PCB_T  # 13.6
Z_SPLIT = 14.5                    # Trennebene Front / Keil, hier beginnt die Standfläche

# Aussenprofil Keil: Rückwand z = DEPTH_TOP + (TOP_HALF - y)·t, Standfläche y = -TOP_HALF + (z - Z_SPLIT)·t
z_bc = (DEPTH_TOP + 2 * TOP_HALF * t + Z_SPLIT * t * t) / (1 + t * t)
y_bc = -TOP_HALF + (z_bc - Z_SPLIT) * t
off_k = WALL_K / c15              # Wandstärke senkrecht -> Versatz entlang der Achse


def back_in_z(y):
    return DEPTH_TOP + (TOP_HALF - y) * t - off_k


def bottom_in_y(z):
    return -TOP_HALF + (z - Z_SPLIT) * t + off_k


# innere Ecke unten hinten
zi = (DEPTH_TOP + TOP_HALF * t - off_k + (TOP_HALF - off_k) * t + Z_SPLIT * t * t) / (1 + t * t)
yi = bottom_in_y(zi)

HX, HY = HOLE_DX / 2, HOLE_DY / 2
FRONT_POST_D, PILOT_D = 7.0, 2.1
SEAT_Z = 27.0                     # Auflage Schraubenkopf (Kopf bleibt im Keil)
SCREW_L = 20.0                    # M2.5 x 20, ISO 4762
PILOT_BOTTOM = SEAT_Z - SCREW_L - 0.5  # 6.5: Restwand zur Fase >= 2 mm
WELL_D, CLEAR_D = 5.2, 2.9
BACK_POST_D, BACK_POST_FRONT_D = 8.0, 5.5

# Schlüssellöcher (in Ebenenkoordinaten der inneren Rückwand)
KEY_X, KEY_V0, KEY_V1 = 30.0, 10.0, 18.0
KEY_BIG_D, KEY_SLOT_W, KEY_POCKET = 8.5, 4.5, 1.5

# ESP auf der inneren Rückwand, Längsachse X, USB-C nach +X
ESP_CLR, RAIL_T, RAIL_H = 0.2, 1.2, 2.5
ESP_VC = -12.0 / c15              # Mitte ESP (entlang der Rückwand)
USB_W, USB_H = 13.5, 7.5

# Ebene der inneren Rückwand: Ursprung bei x=0, y=0
P_ORIGIN = [0.0, 0.0, back_in_z(0.0)]
P_X = [1.0, 0.0, 0.0]
P_Y = [0.0, c15, -s15]            # entlang der Rückwand nach oben
P_N = [0.0, s15, c15]             # Normale nach hinten


def on_plane(u, v, n=0.0):
    return [P_ORIGIN[i] + u * P_X[i] + v * P_Y[i] + n * P_N[i] for i in range(3)]


info = dict(W=W, H=2 * TOP_HALF, depth_top=DEPTH_TOP, bottom_back=[round(y_bc, 2), round(z_bc, 2)],
            inner_corner=[round(yi, 2), round(zi, 2)])
print(json.dumps(info))

with sc.headless() as d:
    c = d.call

    def prism(name, pts, width, body):
        c("sketch.create", plane="YZ", name=name)
        c("sketch.line", points=pts, closed=True)
        c("sketch.finish")
        return c("solid.extrude", sketch=name, distance=width, direction="symmetric",
                 operation="new", body_name=body, name=name + "Ext")

    # ================= FRONTTEIL =================
    outer_f = [[FRONT_HALF, 0], [TOP_HALF, CHAMFER], [TOP_HALF, Z_SPLIT],
               [-TOP_HALF, Z_SPLIT], [-TOP_HALF, CHAMFER], [-FRONT_HALF, 0]]
    prism("FrontProfil", outer_f, W, "Front")
    d_off = WALL * math.sqrt(2)
    yi_c = TOP_HALF - WALL
    zc = yi_c - (FRONT_HALF - d_off)          # wo die innere Fase die Innenwand trifft
    yf = FRONT_HALF - d_off + WALL            # innere Fase bei z = WALL
    inner_f = [[yf, WALL], [yi_c, zc], [yi_c, Z_SPLIT + 1], [-yi_c, Z_SPLIT + 1], [-yi_c, zc], [-yf, WALL]]
    prism("FrontInnen", inner_f, IN_W, "FrontCavity")
    # Displaydome: aus dem Hohlraum aussparen, damit sie in Fasen und Wände übergehen
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=FRONT_POST_D, height=Z_PCB_FRONT, base=[sx * HX, sy * HY, 0],
          operation="cut", targets=["FrontCavity"], name=f"DomF{i+1}")
    c("solid.combine", target="Front", tools=["FrontCavity"], operation="cut")
    # Sichtfenster mit Fase
    ww, wh = VA_W + 2 * WIN_MARGIN, VA_H + 2 * WIN_MARGIN
    c("solid.box", length=ww, width=wh, height=WALL + 2, center=[0, 0, WALL / 2],
      operation="cut", targets=["Front"], name="Fenster")
    c("solid.chamfer", edges=[[0, -wh / 2, 0]], distance=WIN_CHAMFER, body="Front", name="FensterFase")
    # Kernlöcher M2.5
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=PILOT_D, height=Z_PCB_FRONT - PILOT_BOTTOM + 0.5,
          base=[sx * HX, sy * HY, PILOT_BOTTOM], operation="cut", targets=["Front"], name=f"Kern{i+1}")

    # ================= KEIL =================
    outer_k = [[TOP_HALF, Z_SPLIT], [TOP_HALF, DEPTH_TOP], [y_bc, z_bc], [-TOP_HALF, Z_SPLIT]]
    prism("KeilProfil", outer_k, W, "Keil")
    yt = TOP_HALF - WALL_K
    inner_k = [[yt, Z_SPLIT - 1], [yt, back_in_z(yt)], [yi, zi], [bottom_in_y(Z_SPLIT - 1), Z_SPLIT - 1]]
    prism("KeilInnen", inner_k, W - 2 * WALL_K, "KeilCavity")
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=BACK_POST_D, height=60, base=[sx * HX, sy * HY, Z_SPLIT],
          operation="cut", targets=["KeilCavity"], name=f"DomK{i+1}")
    c("solid.combine", target="Keil", tools=["KeilCavity"], operation="cut")
    # Klemmdome bis zur LCD-Platine
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=BACK_POST_FRONT_D, height=Z_SPLIT - Z_PCB_BACK + 0.5,
          base=[sx * HX, sy * HY, Z_PCB_BACK], operation="join", targets=["Keil"], name=f"Klemm{i+1}")
    # Schraubenlöcher: Durchgang + Kopfsenkung (unten als Nut zur Standfläche offen)
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=CLEAR_D, height=SEAT_Z - Z_PCB_BACK + 1, base=[sx * HX, sy * HY, Z_PCB_BACK - 0.5],
          operation="cut", targets=["Keil"], name=f"Loch{i+1}")
        c("solid.cylinder", diameter=WELL_D, height=40, base=[sx * HX, sy * HY, SEAT_Z],
          operation="cut", targets=["Keil"], name=f"Senk{i+1}")

    # ESP-Halter auf der inneren Rückwand
    c("sketch.create", plane={"origin": P_ORIGIN, "x_dir": P_X, "y_dir": P_Y}, name="EspHalter")
    pw, pl = ESP_W + 2 * ESP_CLR, ESP_L + 2 * ESP_CLR
    u_end = W / 2 - WALL_K                  # Innenseite rechte Wand
    u0 = u_end - pl                          # linkes Ende der ESP-Tasche
    v_lo, v_hi = ESP_VC - pw / 2, ESP_VC + pw / 2
    for (a, b) in [((u0 - RAIL_T, v_hi), (u_end + 0.5, v_hi + RAIL_T)),
                   ((u0 - RAIL_T, v_lo - RAIL_T), (u_end + 0.5, v_lo)),
                   ((u0 - RAIL_T, v_lo - RAIL_T), (u0, v_hi + RAIL_T))]:
        c("sketch.line", points=[[a[0], a[1]], [b[0], a[1]], [b[0], b[1]], [a[0], b[1]]], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch="EspHalter", distance=RAIL_H + 0.5, direction="negative", start_offset=0.5,
      operation="join", targets=["Keil"], name="EspSchienen")

    # USB-C Öffnung in der rechten Stirnwand
    usb_c = on_plane(u_end, ESP_VC, -(ESP_PCB + USB_ABOVE_PCB))
    usb_c[0] = u_end - 1.0
    c("sketch.create", plane={"origin": usb_c, "x_dir": P_Y, "y_dir": P_N}, name="UsbSkizze")
    c("sketch.rectangle.center", center=[0, 0], corner=[USB_W / 2, USB_H / 2])
    c("sketch.finish")
    c("solid.extrude", sketch="UsbSkizze", distance=WALL_K + 3, operation="cut", targets=["Keil"], name="UsbOeffnung")

    # Schlüssellöcher in der Rückwand
    c("sketch.create", plane={"origin": P_ORIGIN, "x_dir": P_X, "y_dir": P_Y}, name="KeySkizze")
    for sx in (1, -1):
        c("sketch.slot.center_to_center", p0=[sx * KEY_X, KEY_V0], p1=[sx * KEY_X, KEY_V1], width=KEY_SLOT_W)
        c("sketch.circle.center", center=[sx * KEY_X, KEY_V0], radius=KEY_BIG_D / 2)
    c("sketch.finish")
    c("solid.extrude", sketch="KeySkizze", distance=WALL_K + 2, start_offset=-0.5, operation="cut",
      targets=["Keil"], name="KeyDurch")
    c("sketch.create", plane={"origin": P_ORIGIN, "x_dir": P_X, "y_dir": P_Y}, name="KeyTasche")
    for sx in (1, -1):
        c("sketch.slot.center_to_center", p0=[sx * KEY_X, KEY_V0], p1=[sx * KEY_X, KEY_V1], width=KEY_BIG_D)
    c("sketch.finish")
    c("solid.extrude", sketch="KeyTasche", distance=KEY_POCKET + 0.5, start_offset=-0.5, operation="cut",
      targets=["Keil"], name="KeyKopf")

    # Druckflächen: Front auf die Sichtseite, Keil auf die Rückwand
    c("body.print_face", body="Front", point=[0, FRONT_HALF - 3, 0])
    pb = on_plane(0, -20, off_k * c15)       # Punkt auf der äusseren Rückwand
    c("body.print_face", body="Keil", point=pb)

    print(d.changes())
    insp = d.inspect_design(measure=False, sketches=False)
    print("timeline issues:", [(x["name"], x["error"], x["warning"]) for x in insp["timeline"] if x["error"] or x["warning"]])
    c("file.save", path=f"{OUT}/abfahrtsanzeige_gehaeuse.sc")
