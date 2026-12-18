"""Gehäuse für LCD2004 + I2C-Rucksack + Waveshare ESP32-C6-Zero (Tramli-Stil).

Koordinaten: X = Breite, Y = Höhe (oben = +Y bei Wandmontage), Z = Tiefe.
Front bei Z = 0, Rückseite bei Z = D_TOTAL. Beide Teile liegen beim Drucken
auf ihrer grossen Aussenfläche (Front bzw. Rückseite).
"""
import json
import sys

import solidcraft as sc

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

# --- Bauteile (LCD2004 Standardmasse, bitte nachmessen) ---
PCB_W, PCB_H, PCB_T = 98.0, 60.0, 1.6
HOLE_DX, HOLE_DY = 93.0, 55.0          # Lochabstand LCD-Platine
VA_W, VA_H = 77.0, 25.2                # Sichtfenster des LCD
BEZEL_H = 9.5                          # Metallrahmen-Front bis Platinen-Front
BACKPACK_H = 12.0                      # I2C-Modul: Platinen-Rückseite bis höchstes Bauteil
ESP_W, ESP_L, ESP_PCB = 18.0, 25.5, 1.0
USB_Z_ABOVE_PCB = 1.6                  # Mitte USB-C über ESP-Platine

# --- Gehäuse ---
CLR = 0.5          # Luft Platine-Wand
WALL = 2.5
FRONT_T = 2.0
BACK_T = 3.0
GAP_BACK = 3.0     # Luft hinter dem I2C-Modul
R_OUT = 3.0
CHAMFER_OUT = 1.0
WIN_MARGIN = 0.5   # Fenster je Seite grösser als Sichtbereich
WIN_CHAMFER = 1.2

IN_W, IN_H = PCB_W + 2 * CLR, PCB_H + 2 * CLR
W, H = IN_W + 2 * WALL, IN_H + 2 * WALL
Z_PCB_FRONT = FRONT_T + BEZEL_H
Z_PCB_BACK = Z_PCB_FRONT + PCB_T
Z_SPLIT = Z_PCB_BACK + BACKPACK_H + GAP_BACK      # Innenseite Deckel
D_TOTAL = Z_SPLIT + BACK_T

HX, HY = HOLE_DX / 2, HOLE_DY / 2
FRONT_POST_D = 7.0
BACK_POST_D = 5.5
PILOT_D = 2.1          # M2.5 selbstschneidend in PLA/PETG
PILOT_DEPTH = 8.5

# USB-C Öffnung (Stecker-Umspritzung ca. 12 x 6.5 mm)
USB_W, USB_H = 13.5, 7.5
ESP_Z_PCB_FRONT = Z_SPLIT - ESP_PCB                     # Bauteilseite zeigt nach vorne
USB_ZC = ESP_Z_PCB_FRONT - USB_Z_ABOVE_PCB

# Schlüssellöcher
KEY_X, KEY_Y0, KEY_Y1 = 30.0, 8.0, 16.0
KEY_BIG_D, KEY_SLOT_W, KEY_POCKET = 8.5, 4.5, 1.5

# ESP-Halter
ESP_CLR = 0.2
RAIL_T, RAIL_H = 1.2, 2.5

print(json.dumps(dict(W=W, H=H, D=D_TOTAL, z_split=Z_SPLIT, usb_zc=USB_ZC)))


def run(d, cid, **p):
    r = d.call(cid, **p)
    return r


with sc.headless() as d:
    c = lambda cid, **p: run(d, cid, **p)

    # ================= FRONTSCHALE =================
    c("solid.box", length=W, width=H, height=Z_SPLIT, center=[0, 0, Z_SPLIT / 2],
      body_name="Front", name="FrontBlock")
    c("solid.fillet", edges=[[sx * W / 2, sy * H / 2, Z_SPLIT / 2] for sx in (1, -1) for sy in (1, -1)],
      radius=R_OUT, name="FrontCorners")
    c("solid.chamfer", edges=[[0, -H / 2, 0]], distance=CHAMFER_OUT, name="FrontEdge")
    # Innenraum
    c("solid.box", length=IN_W, width=IN_H, height=Z_SPLIT - FRONT_T + 1,
      center=[0, 0, FRONT_T + (Z_SPLIT - FRONT_T + 1) / 2], operation="cut", targets=["Front"],
      name="Cavity")
    # Sichtfenster
    ww, wh = VA_W + 2 * WIN_MARGIN, VA_H + 2 * WIN_MARGIN
    c("solid.box", length=ww, width=wh, height=FRONT_T + 2, center=[0, 0, FRONT_T / 2],
      operation="cut", targets=["Front"], name="Window")
    c("solid.chamfer", edges=[[0, -wh / 2, 0]], distance=WIN_CHAMFER, name="WindowChamfer")
    # Displaydome
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=FRONT_POST_D, height=BEZEL_H + 0.5,
          base=[sx * HX, sy * HY, FRONT_T - 0.5], operation="join", targets=["Front"],
          name=f"FrontPost{i+1}")
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.hole", position=[sx * HX, sy * HY, Z_PCB_FRONT], diameter=PILOT_D,
          depth=PILOT_DEPTH, direction=[0, 0, -1], name=f"Pilot{i+1}")
    # USB-C Aussparung unten (offen zur Trennebene)
    c("solid.box", length=USB_W, width=WALL + 2, height=Z_SPLIT - (USB_ZC - USB_H / 2) + 1,
      center=[0, -H / 2 + WALL / 2, (USB_ZC - USB_H / 2 + Z_SPLIT + 1) / 2],
      operation="cut", targets=["Front"], name="UsbNotch")

    # ================= DECKEL =================
    c("solid.box", length=W, width=H, height=BACK_T, center=[0, 0, Z_SPLIT + BACK_T / 2],
      body_name="Back", name="BackPlate")
    c("solid.fillet", edges=[[sx * W / 2, sy * H / 2, Z_SPLIT + BACK_T / 2] for sx in (1, -1) for sy in (1, -1)],
      radius=R_OUT, body="Back", name="BackCorners")
    c("solid.chamfer", edges=[[0, -H / 2, D_TOTAL]], distance=0.8, body="Back", name="BackEdge")
    # Klemmdome (drücken die LCD-Platine an die Frontdome)
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.cylinder", diameter=BACK_POST_D, height=Z_SPLIT - Z_PCB_BACK + 0.5,
          base=[sx * HX, sy * HY, Z_PCB_BACK], operation="join", targets=["Back"],
          name=f"BackPost{i+1}")
    # Senkkopfschrauben M2.5 durch Deckel + Dom
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
        c("solid.hole", position=[sx * HX, sy * HY, D_TOTAL], clearance="M2.5",
          head="ISO 10642", type="countersink", direction=[0, 0, -1],
          depth=D_TOTAL - Z_PCB_BACK + 1, name=f"Screw{i+1}")
    # USB-C Aussparung im Deckelrand
    c("solid.box", length=USB_W, width=WALL + 1, height=(USB_ZC + USB_H / 2) - Z_SPLIT + 0.4 + 1,
      center=[0, -H / 2 + (WALL + 1) / 2 - 1, (Z_SPLIT - 1 + USB_ZC + USB_H / 2 + 0.4) / 2],
      operation="cut", targets=["Back"], name="UsbNotchBack")
    # ESP-Halter (Schienen, unten offen für USB)
    pw, pl = ESP_W + 2 * ESP_CLR, ESP_L + 2 * ESP_CLR
    y0 = -IN_H / 2                 # Platinenkante an Innenwand unten
    y_top = y0 + pl
    rz = Z_SPLIT - RAIL_H / 2
    rail_len = pl + RAIL_T - 0.2
    for sx, nm in ((1, "RailR"), (-1, "RailL")):
        c("solid.box", length=RAIL_T, width=rail_len, height=RAIL_H + 0.5,
          center=[sx * (pw / 2 + RAIL_T / 2), y0 + 0.2 + rail_len / 2, rz + 0.25],
          operation="join", targets=["Back"], name=nm)
    c("solid.box", length=pw + 2 * RAIL_T, width=RAIL_T, height=RAIL_H + 0.5,
      center=[0, y_top + RAIL_T / 2, rz + 0.25], operation="join", targets=["Back"], name="RailTop")

    # Schlüssellöcher (aussen schmaler Schlitz, innen Taschen für den Schraubenkopf)
    d.call("sketch.create", plane="XY", offset=Z_SPLIT, name="KeySketch")
    for sx in (1, -1):
        d.call("sketch.slot.center_to_center", p0=[sx * KEY_X, KEY_Y0], p1=[sx * KEY_X, KEY_Y1], width=KEY_SLOT_W)
        d.call("sketch.circle.center", center=[sx * KEY_X, KEY_Y0], radius=KEY_BIG_D / 2)
    d.call("sketch.finish")
    c("solid.extrude", sketch="KeySketch", distance=BACK_T + 1, operation="cut", targets=["Back"],
      name="KeyThrough")
    d.call("sketch.create", plane="XY", offset=Z_SPLIT, name="KeyPocketSketch")
    for sx in (1, -1):
        d.call("sketch.slot.center_to_center", p0=[sx * KEY_X, KEY_Y0], p1=[sx * KEY_X, KEY_Y1], width=KEY_BIG_D)
    d.call("sketch.finish")
    c("solid.extrude", sketch="KeyPocketSketch", distance=KEY_POCKET, operation="cut", targets=["Back"],
      name="KeyPocket")

    # Druckflächen
    d.call("body.print_face", body="Front", point=[0, H / 2 - 5, 0])
    d.call("body.print_face", body="Back", point=[0, -H / 2 + 10, D_TOTAL])

    print(d.changes())
    print(json.dumps(d.inspect_design(measure=False, sketches=False), indent=1)[:4000])
    m = d.measure()
    print(json.dumps(m, indent=1)[:3000])
    d.call("file.save", path=f"{OUT}/abfahrtsanzeige_gehaeuse.sc")
