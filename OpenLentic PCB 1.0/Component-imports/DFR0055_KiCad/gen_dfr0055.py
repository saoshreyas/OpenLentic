#!/usr/bin/env python3
"""KiCad 6+ library for DFRobot DFR0055 Gravity: Terminal Sensor Adapter V2 ("Plugable Terminal V2"),
the adapter shipped in KIT0021 (waterproof DS18B20 kit).

DFRobot gives only the board size (22 x 34 mm) and a pinout; no dimension drawing is published.
Hole, connector and terminal positions below were measured from DFRobot's top-down product photo
(DFR0055_Dim_02.jpg, ~16.5 px/mm) and snapped to DFRobot's usual Gravity values (M3 holes 3.5 mm
from the edges, 15 mm apart). Treat them as +/-0.3 mm.

Module coords: mm from the top-left corner, y down, top view, push terminal on the left (wire entry
on the left edge), Gravity PH2.0 3-pin side-entry connector on the right edge.
Footprint origin = module centre.
"""
import math, os, sys
import cadquery as cq

OUT = sys.argv[1]
LIB = "DFR0055"
FP = "DFRobot_DFR0055_Standoff_PH-Socket"
SYM = "DFRobot_DFR0055_Terminal_Adapter"
MOD3D = "${KIPRJMOD}/DFR0055_KiCad/DFR0055.3dshapes/DFRobot_DFR0055.step"
PH3D = "${KIPRJMOD}/DFR0055_KiCad/DFR0055.3dshapes/PinHeader_1x03_P2.54mm_Vertical_simple.step"

W, H = 34.0, 22.0
CX, CY = W / 2, H / 2
R_CORNER = 2.0
HOLES = [(23.0, 3.5), (23.0, 18.5)]
HOLE_D = 3.1
STANDOFF = 6.0

TERM = (1.1, 3.3, 14.2, 20.2)              # grey push terminal body
TERM_Y = [7.1, 12.18, 17.26]                  # A (data), B (VIN), C (GND)
GRAV = (26.4, 5.6, 34.6, 16.0)              # module's PH2.0 side-entry housing (overhangs right edge ~0.6)
GRAV_Y = {"-": 8.8, "+": 10.8, "D": 12.8}
JMP = [(16.1, 17.7), (19.1, 17.7)]          # pull-up / pull-down 2-pin headers (top pin), 2.54 pitch down

PH_X = 40.0                                 # carrier 2.54 mm header column, 6 mm beyond the module edge
PH_PITCH = 2.54
HDR_N = 3
PH_Y1 = GRAV_Y["+"] + 2.54   # pin 1 = D; header centred on the module connector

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
         '  (descr "DFRobot DFR0055 Gravity Terminal Sensor Adapter V2 (KIT0021 DS18B20 kit), 34x22mm, on 2x M3 standoffs. '
         'Carrier side: 2.54 mm 1x3 male pin header (6 mm from the module edge) for the Gravity cable, pin 1 = D. '
         'Hole/connector positions measured from DFRobot photo (+/-0.3mm). https://wiki.dfrobot.com/dfr0055/")',
         '  (tags "DFRobot DFR0055 KIT0021 DS18B20 terminal adapter Gravity")',
         '  (attr through_hole)',
         f'  (fp_text reference "REF**" (at 0 {f(-CY - 1.5)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{FP}" (at 0 {f(CY + 1.5)}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         f'  (fp_text user "${{REFERENCE}}" (at {f(K(20.5, 11)[0])} {f(K(20.5, 11)[1])}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    o += rounded_rect(0, 0, W, H, R_CORNER, "F.Fab", 0.1)
    o.append(rect(*TERM, "F.Fab", 0.1))
    o.append(text("push terminal", 7.6, 1.8, "F.Fab", 0.7))
    for lab, y in zip(["A  DATA", "B  VIN", "C  GND"], TERM_Y):
        o.append(text(lab, 7.6, y, "F.Fab", 0.7))
    o.append(rect(*GRAV, "F.Fab", 0.1))
    o.append(text("Gravity", 30.5, 4.6, "F.Fab", 0.6))
    for x, y in JMP:
        o.append(rect(x - 1.27, y - 1.27, x + 1.27, y + 3.81, "F.Fab", 0.1))
    o.append(text("PU PD", 17.6, 15.6, "F.Fab", 0.6))
    for x, y in HOLES:
        c = K(x, y)
        o.append(f'  (fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + 3.0)} {f(c[1])}) (layer "F.Fab") (width 0.1) (fill none))')
    o.append(rect(PH_X - 1.27, PH_Y1 + 1.27, PH_X + 1.27, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27, "F.Fab", 0.1))
    # silk
    g = 0.15
    o += rounded_rect(-g, -g, W + g, H + g, R_CORNER + g, "F.SilkS", 0.12)
    o.append(text("DFR0055", 20.0, 8.0, "F.SilkS", 0.8))
    o.append(rect(PH_X - 1.33, PH_Y1 + 1.33, PH_X + 1.33, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.33, "F.SilkS", 0.12))
    for i, lab in enumerate(["D", "+", "-"]):
        o.append(text(lab, PH_X + 2.0, PH_Y1 - i * PH_PITCH, "F.SilkS", 0.7, 0, "left"))
    p = K(PH_X - 1.9, PH_Y1)
    o.append(f'  (fp_poly (pts (xy {f(p[0])} {f(p[1])}) (xy {f(p[0] - 0.8)} {f(p[1] - 0.5)}) (xy {f(p[0] - 0.8)} {f(p[1] + 0.5)}) (xy {f(p[0])} {f(p[1])})) (layer "F.SilkS") (width 0.12) (fill solid))')
    # courtyard: module (+ socket overhang) and carrier socket
    c = 0.25
    Rm = max(W, GRAV[2]) + c
    Rph = PH_X + 1.27 + c
    py0, py1 = PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27 - c, PH_Y1 + 1.27 + c
    poly = [(-c, -c), (W + c, -c), (W + c, GRAV[1] - c), (Rm, GRAV[1] - c), (Rm, py0), (Rph, py0), (Rph, py1),
            (Rm, py1), (Rm, GRAV[3] + c), (W + c, GRAV[3] + c), (W + c, H + c), (-c, H + c)]
    poly = [K(round(x, 2), round(y, 2)) for x, y in poly]
    for a, b in zip(poly, poly[1:] + poly[:1]):
        o.append(f'  (fp_line (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) (layer "F.CrtYd") (width 0.05))')
    # pads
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
    w, top = 7.62, 2.54
    L = ['(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)',
         f'  (symbol "{SYM}" (in_bom yes) (on_board yes)',
         f'    (property "Reference" "U" (id 0) (at {f(-w)} 6.35 0) (effects (font (size 1.27 1.27)) (justify left)))',
         f'    (property "Value" "DFR0055" (id 1) (at {f(w)} 6.35 0) (effects (font (size 1.27 1.27)) (justify right)))',
         f'    (property "Footprint" "{LIB}:{FP}" (id 2) (at 0 -8.89 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "https://wiki.dfrobot.com/dfr0055/" (id 3) (at 0 -11.43 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_keywords" "DFRobot DFR0055 KIT0021 DS18B20 terminal adapter Gravity 1-wire" (id 4) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_description" "DFRobot Gravity terminal sensor adapter V2 (KIT0021 DS18B20 kit). Gravity D/+/- = push terminal A/B/C. '
         'Jumper-selectable 10k pull-up (A-B) or pull-down (A-C) on D." (id 5) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_fp_filters" "DFRobot*DFR0055*" (id 6) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (symbol "{SYM}_0_1"',
         f'      (rectangle (start {f(-w)} 5.08) (end {f(w)} -5.08) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))',
         '      (text "DS18B20" (at 2.54 2.54 0) (effects (font (size 1 1))))',
         '      (text "probe" (at 2.54 0.762 0) (effects (font (size 1 1))))',
         '    )',
         f'    (symbol "{SYM}_1_1"',
         f'      (pin bidirectional line (at {f(-w - 2.54)} 0 0) (length 2.54) (name "D" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))',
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
    # grey push terminal, ~11 mm tall, wire entries on the left face, release levers on top
    term = box(*TERM, T, T + 11.0)
    levers = None
    for y in TERM_Y:
        cx, cy = M3(0, y)
        term = term.cut(cq.Workplane("XY").box(3.0, 3.0, 3.0).translate((M3(TERM[0], 0)[0] + 1.4, cy, T + 2.8)))
        lv = box(6.0, y - 2.2, 11.5, y + 2.2, T + 11.0, T + 12.0)
        levers = lv if levers is None else levers.union(lv)
    # Gravity PH2.0 3P side entry
    grav = box(*GRAV, T, T + 6.0)
    grav = grav.cut(box(28.0, 6.4, 34.7, 15.2, T + 0.8, T + 5.2))
    # jumper headers with caps
    jmp = None
    for x, y in JMP:
        b = box(x - 1.27, y - 1.27, x + 1.27, y + 3.81, T, T + 2.5).union(box(x - 1.27, y - 1.27, x + 1.27, y + 3.81, T + 2.5, T + 8.5))
        jmp = b if jmp is None else jmp.union(b)
    # THT stubs on the bottom
    pins = None
    for x, y in [(10.5, yy) for yy in TERM_Y] + [(27.8, yy) for yy in GRAV_Y.values()] + \
                [(x, y) for x, y in JMP] + [(x, y + 2.54) for x, y in JMP]:
        c = cq.Workplane("XY").circle(0.4).extrude(1.8).translate((*M3(x, y), -1.8))
        pins = c if pins is None else pins.union(c)
    a = cq.Assembly(name="DFRobot_DFR0055")
    a.add(pcb, name="pcb", color=cq.Color(0.08, 0.08, 0.08))
    a.add(term, name="push_terminal", color=cq.Color(0.65, 0.66, 0.64))
    a.add(levers, name="levers", color=cq.Color(0.6, 0.61, 0.6))
    a.add(grav, name="gravity_PH2", color=cq.Color(0.95, 0.93, 0.85))
    a.add(jmp, name="jumpers", color=cq.Color(0.1, 0.1, 0.1))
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
module_step(os.path.join(OUT, f"{LIB}.3dshapes", "DFRobot_DFR0055.step"))
header_step(os.path.join(OUT, f"{LIB}.3dshapes", "PinHeader_1x03_P2.54mm_Vertical_simple.step"))
print("done")
