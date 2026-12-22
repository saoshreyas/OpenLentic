#!/usr/bin/env python3
"""KiCad 6+ library for the signal board of DFRobot SEN0169-V2 (Gravity: 7/24 Industrial Analog pH Meter
Kit V2, board "Gravity pH Meter V2.0").

Geometry from DFRobot's layout drawing SEN0169-V2_analog-ph-sensor-v2-pro_layout_V1.0.pdf (a 1051x576
raster, 14.39 px/mm from the 42.00 / 32.00 dimensions; holes 35.00 x 25.00 apart are dimensioned).
Module coords: mm from the top-left corner, y down, top view, BNC on the left (overhangs the left edge
by 21.2 mm), Gravity PH2.0 3-pin side-entry connector on the right (A, +, - from bottom to top).
Footprint origin = module centre.
"""
import math, os, sys
import cadquery as cq

OUT = sys.argv[1]
LIB = "SEN0169-V2"
FP = "DFRobot_SEN0169-V2_pH_Standoff_PH-Socket"
SYM = "DFRobot_SEN0169-V2_pH_Meter"
MOD3D = "${KIPRJMOD}/SEN0169-V2_KiCad/SEN0169-V2.3dshapes/DFRobot_SEN0169-V2_pH_Board.step"
PH3D = "${KIPRJMOD}/SEN0169-V2_KiCad/SEN0169-V2.3dshapes/PinHeader_1x03_P2.54mm_Vertical_simple.step"

W, H = 42.0, 32.0
CX, CY = W / 2, H / 2
R_CORNER = 3.2
HOLES = [(3.5, 3.5), (38.5, 3.5), (3.5, 28.5), (38.5, 28.5)]
HOLE_D = 3.1
STANDOFF = 6.0

BNC_Y = 15.98                               # BNC axis
BNC_BODY = (-2.15, 9.07, 11.25, 22.9)       # square body, 13.8 mm
BNC_NUT = (-10.0, 12.7)                     # x start, diameter (to body)
BNC_TUBE = (-21.2, 9.8)                     # x start, diameter (to nut)
BNC_PEGS = [(6.0, 10.97), (6.0, 20.93)]
GRAV = (34.1, 11.06, 41.66, 21.06)          # module PH2.0 side-entry housing
GRAV_Y = {"-": 14.0, "+": 16.0, "A": 18.0}

PH_X = 48.0                                 # carrier 2.54 mm header column, 6 mm beyond the module edge
PH_PITCH = 2.54
HDR_N = 3
PH_Y1 = GRAV_Y["+"] + 2.54   # pin 1 = A; header centred on the module connector

def K(x, y):
    return (round(x - CX, 4), round(y - CY, 4))

def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

def rounded_rect(x0, y0, x1, y1, r, layer, w):
    o = []
    for a, b in [((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)),
                 ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))]:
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

def rect(x0, y0, x1, y1, layer, w):
    A, B = K(x0, y0), K(x1, y1)
    return f'  (fp_rect (start {f(min(A[0], B[0]))} {f(min(A[1], B[1]))}) (end {f(max(A[0], B[0]))} {f(max(A[1], B[1]))}) (layer "{layer}") (width {w}) (fill none))'

def text(t, x, y, layer, size=1.0, rot=0, just=""):
    P = K(x, y); th = round(size * 0.15, 3)
    j = f" (justify {just})" if just else ""
    r = f" {rot}" if rot else ""
    return f'  (fp_text user "{t}" (at {f(P[0])} {f(P[1])}{r}) (layer "{layer}") (effects (font (size {size} {size}) (thickness {th})){j}))'

def footprint():
    o = [f'(footprint "{FP}" (version 20211014) (generator pcbnew)', '  (layer "F.Cu")',
         '  (descr "DFRobot SEN0169-V2 / Gravity pH Meter V2.0 signal board, 42x32mm, on 4x M3 standoffs (holes 35x25mm). '
         'BNC overhangs the left edge by 21.2mm (plus the probe plug). Carrier side: 2.54 mm 1x3 male pin header (6 mm from the module edge) '
         'for the Gravity cable, pin 1 = A. From DFRobot layout drawing V1.0. https://wiki.dfrobot.com/sen0169-v2/")',
         '  (tags "DFRobot SEN0169-V2 SEN0161-V2 pH meter Gravity analog BNC")',
         '  (attr through_hole)',
         f'  (fp_text reference "REF**" (at 0 {f(-CY - 1.5)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{FP}" (at 0 {f(CY + 1.5)}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         f'  (fp_text user "${{REFERENCE}}" (at {f(K(24, 23)[0])} {f(K(24, 23)[1])}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    o += rounded_rect(0, 0, W, H, R_CORNER, "F.Fab", 0.1)
    # BNC outline (top view)
    b = BNC_BODY
    o.append(rect(b[0], b[1], b[2], b[3], "F.Fab", 0.1))
    o.append(rect(BNC_NUT[0], BNC_Y - BNC_NUT[1] / 2, b[0], BNC_Y + BNC_NUT[1] / 2, "F.Fab", 0.1))
    o.append(rect(BNC_TUBE[0], BNC_Y - BNC_TUBE[1] / 2, BNC_NUT[0], BNC_Y + BNC_TUBE[1] / 2, "F.Fab", 0.1))
    o.append(text("BNC (probe)", -10.5, BNC_Y - 7.6, "F.Fab", 0.8))
    o.append(text("probe plug +~25mm", -10.5, BNC_Y + 7.6, "F.Fab", 0.7))
    o.append(rect(*GRAV, "F.Fab", 0.1))
    o.append(text("Gravity", 37.9, 10.0, "F.Fab", 0.6))
    for x, y in HOLES:
        c = K(x, y)
        o.append(f'  (fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + 3.0)} {f(c[1])}) (layer "F.Fab") (width 0.1) (fill none))')
    o.append(rect(PH_X - 1.27, PH_Y1 + 1.27, PH_X + 1.27, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27, "F.Fab", 0.1))
    # silk
    g = 0.15
    o += rounded_rect(-g, -g, W + g, H + g, R_CORNER + g, "F.SilkS", 0.12)
    o.append(text("pH", CX, 9.0, "F.SilkS", 1.0))
    o.append(rect(PH_X - 1.33, PH_Y1 + 1.33, PH_X + 1.33, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.33, "F.SilkS", 0.12))
    for i, lab in enumerate(["A", "+", "-"]):
        o.append(text(lab, PH_X + 2.0, PH_Y1 - i * PH_PITCH, "F.SilkS", 0.7, 0, "left"))
    p = K(PH_X - 1.9, PH_Y1)
    o.append(f'  (fp_poly (pts (xy {f(p[0])} {f(p[1])}) (xy {f(p[0] - 0.8)} {f(p[1] - 0.5)}) (xy {f(p[0] - 0.8)} {f(p[1] + 0.5)}) (xy {f(p[0])} {f(p[1])})) (layer "F.SilkS") (width 0.12) (fill solid))')
    # courtyard: module + BNC overhang + carrier socket
    c = 0.25
    Lb = BNC_TUBE[0] - c
    by0, by1 = b[1] - c, b[3] + c
    Rph = PH_X + 1.27 + c
    py0, py1 = PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27 - c, PH_Y1 + 1.27 + c
    poly = [(-c, -c), (W + c, -c), (W + c, py0), (Rph, py0), (Rph, py1), (W + c, py1), (W + c, H + c),
            (-c, H + c), (-c, by1), (Lb, by1), (Lb, by0), (-c, by0)]
    poly = [K(round(x, 2), round(y, 2)) for x, y in poly]
    for a, bb in zip(poly, poly[1:] + poly[:1]):
        o.append(f'  (fp_line (start {f(a[0])} {f(a[1])}) (end {f(bb[0])} {f(bb[1])}) (layer "F.CrtYd") (width 0.05))')
    for i in range(3):
        P = K(PH_X, PH_Y1 - i * PH_PITCH)
        shape = "rect" if i == 0 else "oval"
        o.append(f'  (pad "{i + 1}" thru_hole {shape} (at {f(P[0])} {f(P[1])}) (size 1.7 1.7) (drill 1) (layers *.Cu *.Mask))')
    for x, y in HOLES:
        P = K(x, y)
        o.append(f'  (pad "" np_thru_hole circle (at {f(P[0])} {f(P[1])}) (size 3.2 3.2) (drill 3.2) (layers *.Cu *.Mask))')
    o += [f'  (model "{MOD3D}"', f'    (offset (xyz 0 0 {f(STANDOFF)}))', '    (scale (xyz 1 1 1))', '    (rotate (xyz 0 0 0))', '  )']
    P = K(PH_X, PH_Y1)
    o += [f'  (model "{PH3D}"', f'    (offset (xyz {f(P[0])} {f(-P[1])} 0))', '    (scale (xyz 1 1 1))', '    (rotate (xyz 0 0 0))', '  )', ')']
    return "\n".join(o) + "\n"

def symbol():
    w = 10.16
    L = ['(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)',
         f'  (symbol "{SYM}" (in_bom yes) (on_board yes)',
         f'    (property "Reference" "U" (id 0) (at {f(-w)} 6.35 0) (effects (font (size 1.27 1.27)) (justify left)))',
         f'    (property "Value" "SEN0169-V2" (id 1) (at {f(w)} 6.35 0) (effects (font (size 1.27 1.27)) (justify right)))',
         f'    (property "Footprint" "{LIB}:{FP}" (id 2) (at 0 -8.89 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "https://wiki.dfrobot.com/sen0169-v2/" (id 3) (at 0 -11.43 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_keywords" "DFRobot SEN0169-V2 SEN0161-V2 pH meter Gravity analog BNC" (id 4) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_description" "DFRobot Gravity pH Meter V2.0 signal board (SEN0169-V2 industrial kit), 3.3-5.5V supply, analog output 0-3.0V, BNC probe input" (id 5) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_fp_filters" "DFRobot*SEN0169*" (id 6) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (symbol "{SYM}_0_1"',
         f'      (rectangle (start {f(-w)} 5.08) (end {f(w)} -5.08) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))',
         '      (text "pH" (at 2.54 2.032 0) (effects (font (size 1.27 1.27) bold)))',
         '      (text "BNC probe" (at 2.54 -0.254 0) (effects (font (size 0.9 0.9))))',
         '      (text "0-3.0V out" (at 2.54 -2.286 0) (effects (font (size 0.9 0.9))))',
         '    )',
         f'    (symbol "{SYM}_1_1"',
         f'      (pin output line (at {f(-w - 2.54)} 0 0) (length 2.54) (name "A" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))',
         f'      (pin power_in line (at {f(-w - 2.54)} 2.54 0) (length 2.54) (name "VCC" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))',
         f'      (pin power_in line (at {f(-w - 2.54)} -2.54 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))',
         '    )', '  )', ')']
    return "\n".join(L) + "\n"

def M3(x, y):
    return (x - CX, -(y - CY))

def box(x0, y0, x1, y1, z0, z1):
    (ax, ay), (bx, by) = M3(x0, y0), M3(x1, y1)
    return cq.Workplane("XY").box(abs(bx - ax), abs(by - ay), z1 - z0, centered=False).translate((min(ax, bx), min(ay, by), z0))

def module_step(path):
    T = 1.6
    pcb = cq.Workplane("XY").box(W, H, T, centered=(True, True, False)).edges("|Z").fillet(R_CORNER)
    pcb = pcb.faces(">Z").workplane().pushPoints([M3(x, y) for x, y in HOLES]).hole(HOLE_D)
    b = BNC_BODY
    side = b[3] - b[1]
    zc = T + side / 2
    body = box(b[0], b[1], b[2], b[3], T, T + side)
    xb = M3(b[0], 0)[0]; xn = M3(BNC_NUT[0], 0)[0]; xt = M3(BNC_TUBE[0], 0)[0]
    yc = M3(0, BNC_Y)[1]
    nut = cq.Workplane("YZ").polygon(6, BNC_NUT[1] / math.cos(math.pi / 6)).extrude(xb - xn).translate((xn, yc, zc))
    tube = cq.Workplane("YZ").circle(BNC_TUBE[1] / 2).extrude(xn - xt).translate((xt, yc, zc))
    tube = tube.cut(cq.Workplane("YZ").circle(BNC_TUBE[1] / 2 - 1.0).extrude(8.0).translate((xt - 0.1, yc, zc)))
    lugs = None
    for s in (1, -1):
        l = cq.Workplane("YZ").circle(0.6).extrude(1.2).rotate((0, 0, 0), (1, 0, 0), 0).translate((xt + 4.0, yc + s * (BNC_TUBE[1] / 2 + 0.5), zc))
        lugs = l if lugs is None else lugs.union(l)
    pin = cq.Workplane("YZ").circle(0.6).extrude(6.0).translate((xt + 1.0, yc, zc))
    grav = box(*GRAV, T, T + 6.0)
    grav = grav.cut(box(35.8, 11.9, 41.8, 20.2, T + 0.8, T + 5.2))
    smd = None
    for x0, y0, x1, y1, hgt in [(21.7, 23.7, 26.7, 28.2, 1.6),     # op-amp (SOIC-8 area)
                               (22.5, 15.9, 25.4, 17.6, 1.2), (19.0, 18.0, 21.0, 19.5, 0.8), (27.5, 18.0, 29.5, 19.5, 0.8),
                               (30.0, 18.0, 32.0, 19.5, 0.8), (27.5, 21.0, 29.5, 22.5, 0.8), (30.0, 21.0, 32.0, 22.5, 0.8)]:
        bx = box(x0, y0, x1, y1, T, T + hgt)
        smd = bx if smd is None else smd.union(bx)
    pins = None
    for x, y in BNC_PEGS + [(11.0, 16.15), (11.0, 18.7)] + [(35.5, yy) for yy in GRAV_Y.values()]:
        c = cq.Workplane("XY").circle(0.5).extrude(1.8).translate((*M3(x, y), -1.8))
        pins = c if pins is None else pins.union(c)
    a = cq.Assembly(name="DFRobot_SEN0169-V2_pH_Board")
    a.add(pcb, name="pcb", color=cq.Color(0.08, 0.08, 0.08))
    a.add(body, name="bnc_body", color=cq.Color(0.75, 0.75, 0.75))
    a.add(nut, name="bnc_nut", color=cq.Color(0.8, 0.8, 0.8))
    a.add(tube, name="bnc_sleeve", color=cq.Color(0.85, 0.85, 0.85))
    a.add(lugs, name="bnc_lugs", color=cq.Color(0.85, 0.85, 0.85))
    a.add(pin, name="bnc_pin", color=cq.Color(0.9, 0.8, 0.4))
    a.add(grav, name="gravity_PH2", color=cq.Color(0.95, 0.93, 0.85))
    a.add(smd, name="smd", color=cq.Color(0.15, 0.15, 0.15))
    a.add(pins, name="tht_pins", color=cq.Color(0.8, 0.8, 0.8))
    a.save(path, exportType="STEP")

def header_step(path):
    """Simple 2.54 mm 1xN male header: origin = pin 1, pins along +Y, plastic 2.5 mm, pins 3 mm below / 6 mm above it."""
    n = HDR_N
    body = cq.Workplane("XY").box(2.54, 2.54 * n, 2.5, centered=False).translate((-1.27, -1.27, 0))
    pins = None
    for i in range(n):
        p = cq.Workplane("XY").box(0.64, 0.64, 11.5, centered=(True, True, False)).translate((0, 2.54 * i, -3.0))
        pins = p if pins is None else pins.union(p)
    a = cq.Assembly(name="PinHeader_1x%02d_P2.54mm_Vertical_simple" % n)
    a.add(body, name="plastic", color=cq.Color(0.1, 0.1, 0.1))
    a.add(pins, name="pins", color=cq.Color(0.85, 0.75, 0.4))
    a.save(path, exportType="STEP")

os.makedirs(os.path.join(OUT, f"{LIB}.pretty"), exist_ok=True)
os.makedirs(os.path.join(OUT, f"{LIB}.3dshapes"), exist_ok=True)
open(os.path.join(OUT, f"{LIB}.pretty", f"{FP}.kicad_mod"), "w").write(footprint())
open(os.path.join(OUT, f"{LIB}.kicad_sym"), "w").write(symbol())
module_step(os.path.join(OUT, f"{LIB}.3dshapes", "DFRobot_SEN0169-V2_pH_Board.step"))
header_step(os.path.join(OUT, f"{LIB}.3dshapes", "PinHeader_1x03_P2.54mm_Vertical_simple.step"))
print("done")
