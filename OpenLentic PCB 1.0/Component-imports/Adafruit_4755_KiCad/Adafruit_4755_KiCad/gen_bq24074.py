#!/usr/bin/env python3
"""KiCad 6+ library for Adafruit 4755 Universal USB / DC / Solar LiPo charger (bq24074).

Geometry from Adafruit's own EagleCAD board (github.com/adafruit/Adafruit-BQ24074-PCB, Adafruit_BQ24074.brd):
board 38.10 x 33.02 mm, R2.54 corners, 4x 2.5 mm plated holes at 2.54 mm from each corner, and an 11-pin
2.54 mm header (JP3) along the bottom edge at y = 2.54. Pin numbers and net names are Eagle's.
3D model: Adafruit's STEP from github.com/adafruit/Adafruit_CAD_Parts (MIT), same frame as the .brd.
Footprint origin = pin 1 (GND, right end of the header, top view).
"""
import os, sys, math
import cadquery as cq

OUT = sys.argv[1]
LIB = "Adafruit_4755"
SYM = "Adafruit_4755_bq24074_Charger"
BW, BH, RC = 38.1, 33.02, 2.54
HDR_Y = 2.54
# Eagle JP3: pin -> (x, net)
PINS = [(1, 31.75, "GND"), (2, 29.21, "LIPO"), (3, 26.67, "GND"), (4, 24.13, "OUT"), (5, 21.59, "~{CHG}"),
        (6, 19.05, "~{PGOOD}"), (7, 16.51, "~{CE}"), (8, 13.97, "ISET"), (9, 11.43, "THERM"), (10, 8.89, "GND"),
        (11, 6.35, "VBUS")]
TYPES = {"GND": "power_in", "LIPO": "passive", "OUT": "power_out", "~{CHG}": "open_collector",
         "~{PGOOD}": "open_collector", "~{CE}": "input", "ISET": "passive", "THERM": "passive", "VBUS": "passive"}
HOLES = [(2.54, 2.54), (2.54, 30.48), (35.56, 30.48), (35.56, 2.54)]
X1 = 31.75
HDR_H = 2.5            # header plastic = gap between carrier and module

def K(x, y):           # Eagle (y up) -> footprint (y down), origin = pin 1
    return (round(x - X1, 4), round(HDR_Y - y, 4))

def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

def outline(layer, w, g=0.0):
    o = []
    x0, y0, x1, y1, r = -g, -g, BW + g, BH + g, RC + g
    for a, b in [((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)), ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))]:
        A, B = K(*a), K(*b)
        o.append(f'  (fp_line (start {f(A[0])} {f(A[1])}) (end {f(B[0])} {f(B[1])}) (layer "{layer}") (width {w}))')
    for s, e, c in [((x1 - r, y0), (x1, y0 + r), (x1 - r, y0 + r)), ((x1, y1 - r), (x1 - r, y1), (x1 - r, y1 - r)),
                    ((x0 + r, y1), (x0, y1 - r), (x0 + r, y1 - r)), ((x0, y0 + r), (x0 + r, y0), (x0 + r, y0 + r))]:
        a0 = math.atan2(s[1] - c[1], s[0] - c[0]); a1 = math.atan2(e[1] - c[1], e[0] - c[0])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        m = (c[0] + r * math.cos(a0 + d / 2), c[1] + r * math.sin(a0 + d / 2))
        S, M, E = K(*s), K(*m), K(*e)
        o.append(f'  (fp_arc (start {f(S[0])} {f(S[1])}) (mid {f(M[0])} {f(M[1])}) (end {f(E[0])} {f(E[1])}) (layer "{layer}") (width {w}))')
    return o

def rect(x0, y0, x1, y1, layer, w=0.1):
    A, B = K(x0, y0), K(x1, y1)
    return f'  (fp_rect (start {f(min(A[0], B[0]))} {f(min(A[1], B[1]))}) (end {f(max(A[0], B[0]))} {f(max(A[1], B[1]))}) (layer "{layer}") (width {w}) (fill none))'

def text(t, x, y, layer, size=0.8, rot=0, just=""):
    P = K(x, y); th = round(size * 0.15, 3)
    j = f" (justify {just})" if just else ""
    r = f" {rot}" if rot else ""
    return f'  (fp_text user "{t}" (at {f(P[0])} {f(P[1])}{r}) (layer "{layer}") (effects (font (size {size} {size}) (thickness {th})){j}))'

def footprint(name, holes):
    o = [f'(footprint "{name}" (version 20211014) (generator pcbnew)', '  (layer "F.Cu")',
         '  (descr "Adafruit 4755 Universal USB/DC/Solar LiPo charger (bq24074), 38.1x33.02mm, 1x11 2.54mm header '
         '(GND LIPO GND OUT CHG PGOOD CE ISET THERM GND VBUS, Eagle pin order). From Adafruit EagleCAD board file. '
         'USB-C and DC jack overhang the left edge; JST-PH battery/load sockets face the right edge.'
         + (' Includes 4x M2.5 NPTH holes matching the board.' if holes else '') + ' https://www.adafruit.com/product/4755")',
         '  (tags "Adafruit 4755 bq24074 solar LiPo charger USB-C DC breakout")',
         '  (attr through_hole)']
    cx, cy = K(BW / 2, BH / 2)
    o.append(f'  (fp_text reference "REF**" (at {f(cx)} {f(K(0, BH)[1] - 1.5)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    o.append(f'  (fp_text value "{name}" (at {f(cx)} {f(K(0, 0)[1] + 6.0)}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    o.append(f'  (fp_text user "${{REFERENCE}}" (at {f(cx)} {f(cy)}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
    o += outline("F.Fab", 0.1)
    # overhanging / edge parts (from Adafruit STEP)
    o.append(rect(-3.23, 17.21, 9.22, 26.81, "F.Fab")); o.append(text("DC jack 3.5/1.35", 4.5, 28.0, "F.Fab", 0.6))
    o.append(rect(-0.98, 5.68, 6.92, 14.62, "F.Fab")); o.append(text("USB-C", 3.0, 15.4, "F.Fab", 0.6))
    o.append(rect(30.24, 6.84, 37.84, 14.75, "F.Fab")); o.append(text("BATT", 34.0, 15.4, "F.Fab", 0.6))
    o.append(rect(30.24, 18.27, 37.84, 26.18, "F.Fab")); o.append(text("LOAD", 34.0, 17.5, "F.Fab", 0.6))
    for n, x, net in PINS:
        o.append(text(net.replace("~{", "").replace("}", ""), x, HDR_Y + 1.8, "F.Fab", 0.5, 90, "left"))
    if not holes:
        for x, y in HOLES:
            c = K(x, y)
            o.append(f'  (fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + 1.25)} {f(c[1])}) (layer "F.Fab") (width 0.1) (fill none))')
    # silk: outline (broken where USB-C / DC jack cross the left edge), pin-1 mark, pin labels below header
    g = 0.15
    A, B = K(-g, BH + g), K(BW + g, -g)
    xl, xr, yt, yb = A[0], B[0], A[1], B[1]
    def seg(p, q): return f'  (fp_line (start {f(p[0])} {f(p[1])}) (end {f(q[0])} {f(q[1])}) (layer "F.SilkS") (width 0.12))'
    o.append(seg((xl + RC, yt), (xr - RC, yt))); o.append(seg((xl + RC, yb), (xr - RC, yb)))
    o.append(seg((xr, yt + RC), (xr, yb - RC)))
    # left edge pieces: avoid y ranges of USB-C (5.68..14.62) and DC jack (17.21..26.81) in Eagle y
    for y0e, y1e in [(RC, 5.38), (14.92, 16.91), (27.11, BH - RC)]:
        p, q = K(-g, y0e), K(-g, y1e)
        o.append(seg(p, q))
    p1 = K(X1 + 1.9, HDR_Y)
    o.append(f'  (fp_poly (pts (xy {f(p1[0])} 0) (xy {f(p1[0] + 0.9)} -0.5) (xy {f(p1[0] + 0.9)} 0.5) (xy {f(p1[0])} 0)) (layer "F.SilkS") (width 0.12) (fill solid))')
    for n, x, net in PINS:
        o.append(text(net.replace("~{", "").replace("}", ""), x, -1.0, "F.SilkS", 0.6, 90, "right"))
    # courtyard: board + jacks overhang on the left
    c = 0.25
    poly = [(-3.23 - c, 26.81 + c), (-3.23 - c, 17.21 - c), (-c, 17.21 - c), (-c, 14.62 + c), (-0.98 - c, 14.62 + c),
            (-0.98 - c, 5.68 - c), (-c, 5.68 - c), (-c, -c - 0.0), (BW + c, -c), (BW + c, BH + c), (-c, BH + c), (-c, 26.81 + c)]
    # also cover the silk pin labels below the board edge
    poly[7] = (-c, -c); poly[8] = (BW + c, -c)
    pts = [K(round(x, 2), round(y, 2)) for x, y in poly]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        o.append(f'  (fp_line (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) (layer "F.CrtYd") (width 0.05))')
    for n, x, net in PINS:
        P = K(x, HDR_Y)
        shape = "rect" if n == 1 else "circle"
        o.append(f'  (pad "{n}" thru_hole {shape} (at {f(P[0])} {f(P[1])}) (size 1.7 1.7) (drill 1) (layers *.Cu *.Mask))')
    if holes:
        for x, y in HOLES:
            P = K(x, y)
            o.append(f'  (pad "" np_thru_hole circle (at {f(P[0])} {f(P[1])}) (size 2.7 2.7) (drill 2.7) (layers *.Cu *.Mask))')
    base = "${KIPRJMOD}/Adafruit_4755_KiCad/Adafruit_4755.3dshapes/"
    o += [f'  (model "{base}Adafruit_4755_USB_Solar_Charger.step"', f'    (offset (xyz {f(-X1)} {f(-HDR_Y)} {f(HDR_H)}))',
          '    (scale (xyz 1 1 1))', '    (rotate (xyz 0 0 0))', '  )',
          f'  (model "{base}PinHeader_1x11_P2.54mm_simple.step"', '    (offset (xyz 0 0 0))',
          '    (scale (xyz 1 1 1))', '    (rotate (xyz 0 0 0))', '  )', ')']
    return "\n".join(o) + "\n"

def symbol():
    w = 10.16
    L = ['(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)',
         f'  (symbol "{SYM}" (in_bom yes) (on_board yes)',
         f'    (property "Reference" "U" (id 0) (at {f(-w)} 13.97 0) (effects (font (size 1.27 1.27)) (justify left)))',
         f'    (property "Value" "Adafruit_4755" (id 1) (at {f(w)} 13.97 0) (effects (font (size 1.27 1.27)) (justify right)))',
         f'    (property "Footprint" "{LIB}:Adafruit_4755_bq24074_1x11_P2.54mm" (id 2) (at 0 -16.51 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "https://learn.adafruit.com/adafruit-bq24074-universal-usb-dc-solar-charger-breakout" (id 3) (at 0 -19.05 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_keywords" "Adafruit 4755 bq24074 solar LiPo LiIon charger USB-C DC power path" (id 4) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_description" "Adafruit 4755 universal USB/DC/solar 1-cell LiPo charger, bq24074, 0.5-1.5A, power-path OUT (<=4.4V). Pin numbers = Adafruit Eagle JP3." (id 5) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_fp_filters" "Adafruit*4755*" (id 6) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (symbol "{SYM}_0_1"',
         f'      (rectangle (start {f(-w)} 12.7) (end {f(w)} -12.7) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))',
         '      (text "bq24074" (at -3.81 -10.16 0) (effects (font (size 1.27 1.27))))',
         '    )', f'    (symbol "{SYM}_1_1"']
    left = [(11, "VBUS", 10.16), (2, "LIPO", 5.08), (9, "THERM", 0), (8, "ISET", -2.54), (7, "~{CE}", -5.08)]
    right = [(4, "OUT", 10.16), (6, "~{PGOOD}", 5.08), (5, "~{CHG}", 2.54)]
    bottom = [(1, "GND", -5.08), (3, "GND", -7.62), (10, "GND", -10.16)]
    for n, nm, y in left:
        L.append(f'      (pin {TYPES[nm]} line (at {f(-w - 2.54)} {f(y)} 0) (length 2.54) (name "{nm}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))')
    for n, nm, y in right:
        L.append(f'      (pin {TYPES[nm]} line (at {f(w + 2.54)} {f(y)} 180) (length 2.54) (name "{nm}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))')
    for n, nm, x in bottom:
        L.append(f'      (pin power_in line (at {f(w + 2.54)} {f(x)} 180) (length 2.54) (name "{nm}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))')
    L += ['    )', '  )', ')']
    return "\n".join(L) + "\n"

def header_step(path):
    """1x11 male header in footprint 3D coords (origin pin 1, pins at -x), plastic 2.5 mm on the carrier."""
    n = 11
    plastic = cq.Workplane("XY").box(2.54 * n, 2.5, HDR_H, centered=False).translate((-2.54 * (n - 1) - 1.27, -1.25, 0))
    pins = None
    for i in range(n):
        p = cq.Workplane("XY").box(0.64, 0.64, 3.0 + HDR_H + 1.57 + 2.0, centered=(True, True, False)).translate((-2.54 * i, 0, -3.0))
        pins = p if pins is None else pins.union(p)
    a = cq.Assembly(name="PinHeader_1x11_P2.54mm_simple")
    a.add(plastic, name="plastic", color=cq.Color(0.1, 0.1, 0.1))
    a.add(pins, name="pins", color=cq.Color(0.85, 0.75, 0.4))
    a.save(path, exportType="STEP")

os.makedirs(os.path.join(OUT, f"{LIB}.pretty"), exist_ok=True)
os.makedirs(os.path.join(OUT, f"{LIB}.3dshapes"), exist_ok=True)
open(os.path.join(OUT, f"{LIB}.pretty", "Adafruit_4755_bq24074_1x11_P2.54mm.kicad_mod"), "w").write(footprint("Adafruit_4755_bq24074_1x11_P2.54mm", False))
open(os.path.join(OUT, f"{LIB}.pretty", "Adafruit_4755_bq24074_1x11_P2.54mm_MountingHoles.kicad_mod"), "w").write(footprint("Adafruit_4755_bq24074_1x11_P2.54mm_MountingHoles", True))
open(os.path.join(OUT, f"{LIB}.kicad_sym"), "w").write(symbol())
header_step(os.path.join(OUT, f"{LIB}.3dshapes", "PinHeader_1x11_P2.54mm_simple.step"))
print("done")
