#!/usr/bin/env python3
"""KiCad 6+ library for the DFRobot SEN0244 Gravity Analog TDS Sensor/Meter signal board ("TDS Meter V1.0").

Geometry from DFRobot's vector layout SEN0244_analog-tds-sensor_layout_V1.0.pdf (14.70 pt/mm from the
42 / 32 mm dimensions; holes 35.00 x 25.00 apart are dimensioned). Pin order from
SEN0244_analog-tds-sensor_schematics_V1.0.pdf: J2 PH2.0-3P pin 1 = analog out (A), 2 = VCC, 3 = GND.
Module coords: mm from the top-left corner, y down, top view; probe XH2.54-2P side-entry socket on the
left edge, Gravity PH2.0-3P side-entry on the right edge (A, +, - from bottom to top).
Footprint origin = module centre.
"""
import math, os, sys
import cadquery as cq

OUT = sys.argv[1]
LIB = "SEN0244"
FP = "DFRobot_SEN0244_TDS_Standoff_PH-Socket"
SYM = "DFRobot_SEN0244_TDS_Meter"
MOD3D = "${KIPRJMOD}/SEN0244_KiCad/SEN0244.3dshapes/DFRobot_SEN0244_TDS_Board.step"
PH3D = "${KIPRJMOD}/SEN0244_KiCad/SEN0244.3dshapes/PinHeader_1x03_P2.54mm_Vertical_simple.step"

W, H = 42.0, 32.0
CX, CY = W / 2, H / 2
R_CORNER = 3.5
HOLES = [(3.5, 3.5), (38.5, 3.5), (3.5, 28.5), (38.5, 28.5)]
HOLE_D = 3.05
STANDOFF = 6.0

XH = (0.05, 10.99, 5.33, 21.0)              # probe socket housing (side entry, opening at the left edge)
XH_BACK = (5.33, 12.19, 7.64, 19.81)
XH_Y = [14.72, 17.26]                       # XH pads (pitch 2.54)
PROBE_PLUG = 12.0                           # XH plug + cable bend room beyond the left edge (approx.)
GRAV = (34.43, 10.99, 42.03, 21.0)          # module PH2.0 side-entry housing
GRAV_Y = {"-": 14.01, "+": 16.01, "A": 18.02}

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
         '  (descr "DFRobot SEN0244 Gravity Analog TDS Meter V1.0 signal board, 42x32mm, on 4x M3 standoffs (holes 35x25mm). '
         'Probe plugs into an XH2.54-2P side-entry socket at the left edge (leave room for plug and cable). '
         'Carrier side: 2.54 mm 1x3 male pin header (6 mm from the module edge) for the Gravity cable, pin 1 = A. '
         'From DFRobot layout drawing V1.0. https://wiki.dfrobot.com/sen0244/")',
         '  (tags "DFRobot SEN0244 TDS conductivity meter Gravity analog")',
         '  (attr through_hole)',
         f'  (fp_text reference "REF**" (at 0 {f(-CY - 1.5)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{FP}" (at 0 {f(CY + 1.5)}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         f'  (fp_text user "${{REFERENCE}}" (at {f(K(24, 23)[0])} {f(K(24, 23)[1])}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    o += rounded_rect(0, 0, W, H, R_CORNER, "F.Fab", 0.1)
    # probe XH socket + plug room
    o.append(rect(*XH, "F.Fab", 0.1))
    o.append(rect(*XH_BACK, "F.Fab", 0.1))
    o.append(rect(-PROBE_PLUG, XH[1], 0, XH[3], "F.Fab", 0.1))
    o.append(text("TDS probe XH2.54", 3.8, 9.6, "F.Fab", 0.6))
    o.append(text("plug + cable", -PROBE_PLUG / 2, 16.0, "F.Fab", 0.6))
    o.append(rect(*GRAV, "F.Fab", 0.1))
    o.append(text("Gravity", 37.9, 10.0, "F.Fab", 0.6))
    for x, y in HOLES:
        c = K(x, y)
        o.append(f'  (fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + 3.0)} {f(c[1])}) (layer "F.Fab") (width 0.1) (fill none))')
    o.append(rect(PH_X - 1.27, PH_Y1 + 1.27, PH_X + 1.27, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27, "F.Fab", 0.1))
    # silk
    g = 0.15
    o += rounded_rect(-g, -g, W + g, H + g, R_CORNER + g, "F.SilkS", 0.12)
    o.append(text("TDS", CX, 9.0, "F.SilkS", 1.0))
    o.append(rect(PH_X - 1.33, PH_Y1 + 1.33, PH_X + 1.33, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.33, "F.SilkS", 0.12))
    for i, lab in enumerate(["A", "+", "-"]):
        o.append(text(lab, PH_X + 2.0, PH_Y1 - i * PH_PITCH, "F.SilkS", 0.7, 0, "left"))
    p = K(PH_X - 1.9, PH_Y1)
    o.append(f'  (fp_poly (pts (xy {f(p[0])} {f(p[1])}) (xy {f(p[0] - 0.8)} {f(p[1] - 0.5)}) (xy {f(p[0] - 0.8)} {f(p[1] + 0.5)}) (xy {f(p[0])} {f(p[1])})) (layer "F.SilkS") (width 0.12) (fill solid))')
    # courtyard: module + carrier socket (probe plug room is marked on F.Fab only)
    c = 0.25
    Rph = PH_X + 1.27 + c
    py0, py1 = PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27 - c, PH_Y1 + 1.27 + c
    Rm = max(W, GRAV[2]) + c
    poly = [(-c, -c), (W + c, -c), (W + c, GRAV[1] - c), (Rm, GRAV[1] - c), (Rm, py0), (Rph, py0), (Rph, py1),
            (Rm, py1), (Rm, GRAV[3] + c), (W + c, GRAV[3] + c), (W + c, H + c), (-c, H + c)]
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
         f'    (property "Value" "SEN0244" (id 1) (at {f(w)} 6.35 0) (effects (font (size 1.27 1.27)) (justify right)))',
         f'    (property "Footprint" "{LIB}:{FP}" (id 2) (at 0 -8.89 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "https://wiki.dfrobot.com/sen0244/" (id 3) (at 0 -11.43 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_keywords" "DFRobot SEN0244 TDS conductivity water quality meter Gravity analog" (id 4) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_description" "DFRobot Gravity Analog TDS Meter V1.0 signal board (SEN0244), 3.3-5.5V supply, analog output 0-2.3V (0-1000 ppm), AC-excited probe on XH2.54-2P" (id 5) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_fp_filters" "DFRobot*SEN0244*" (id 6) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (symbol "{SYM}_0_1"',
         f'      (rectangle (start {f(-w)} 5.08) (end {f(w)} -5.08) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))',
         '      (text "TDS" (at 2.54 2.032 0) (effects (font (size 1.27 1.27) bold)))',
         '      (text "XH probe" (at 2.54 -0.254 0) (effects (font (size 0.9 0.9))))',
         '      (text "0-2.3V out" (at 2.54 -2.286 0) (effects (font (size 0.9 0.9))))',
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
    xh = box(*XH, T, T + 6.0)
    xh = xh.cut(box(-0.1, 11.8, 4.2, 20.2, T + 0.8, T + 5.2))
    xh = xh.union(box(*XH_BACK, T, T + 3.0))
    ics = box(15.15, 13.46, 18.33, 22.1, T, T + 1.75).union(box(23.8, 12.83, 27.0, 22.73, T, T + 1.75))
    grav = box(*GRAV, T, T + 6.0)
    grav = grav.cut(box(36.2, 11.8, 42.2, 20.2, T + 0.8, T + 5.2))
    smd = None
    smd = ics
    for x0, y0, x1, y1, hgt in [(16.0, 8.6, 18.6, 9.9, 1.1)] + [(19.5 + 1.65 * k, 8.85, 20.3 + 1.65 * k, 9.7, 0.5) for k in range(10)] + [(9.5 + 1.75 * k, 21.0 + 3.6, 10.3 + 1.75 * k, 22.0 + 3.6, 0.5) for k in range(4)]:
        bx = box(x0, y0, x1, y1, T, T + hgt)
        smd = smd.union(bx)
    pins = None
    for x, y in []:
        pass
    a = cq.Assembly(name="DFRobot_SEN0244_TDS_Board")
    a.add(pcb, name="pcb", color=cq.Color(0.08, 0.08, 0.08))
    a.add(xh, name="probe_XH2.54", color=cq.Color(0.95, 0.95, 0.95))
    a.add(grav, name="gravity_PH2", color=cq.Color(0.95, 0.93, 0.85))
    a.add(smd, name="ics_smd", color=cq.Color(0.15, 0.15, 0.15))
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
module_step(os.path.join(OUT, f"{LIB}.3dshapes", "DFRobot_SEN0244_TDS_Board.step"))
header_step(os.path.join(OUT, f"{LIB}.3dshapes", "PinHeader_1x03_P2.54mm_Vertical_simple.step"))
print("done")
