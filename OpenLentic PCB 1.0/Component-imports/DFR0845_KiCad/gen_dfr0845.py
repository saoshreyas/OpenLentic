#!/usr/bin/env python3
"""KiCad 6+ library for DFRobot DFR0845 (Gravity: Active Isolated RS485 to UART), board V1.0.

Geometry from DFRobot's DFR0845 dimension drawing V1.0 (vector PDF, 1 pt -> mm scale
taken from the 37.00 / 47.00 dimensions). Module coordinates: mm from the module's
top-left corner, y down, top view, terminals on the left, UART on the right.
Footprint origin = module centre.
"""
import math, os, sys
import cadquery as cq

OUT = sys.argv[1]
LIB = "DFR0845"
FP = "DFRobot_DFR0845_Standoff_PH-Socket"
SYM = "DFRobot_DFR0845"
MOD3D = "${KIPRJMOD}/DFR0845_KiCad/DFR0845.3dshapes/DFRobot_DFR0845.step"
PH3D = "${KIPRJMOD}/DFR0845_KiCad/DFR0845.3dshapes/PinHeader_1x04_P2.54mm_Vertical_simple.step"

W, H = 37.0, 47.0
CX, CY = W / 2, H / 2
R_CORNER = 3.5
HOLES = [(3.5, 3.5), (33.5, 3.5), (3.5, 43.5), (33.5, 43.5)]
HOLE_D_MODULE = 3.1          # not dimensioned in drawing (6.0 mm ring shown); M3 clearance assumed
STANDOFF = 6.0               # default module height above carrier (M3 x 6 standoffs)

# terminal block (6P, 5.08 mm), pins at x=4.406, top->bottom
TB_X = 4.406
TB_Y = [10.804, 15.884, 20.964, 26.044, 31.124, 36.204]
# module PH2.0 side-entry UART connector, signal pads (y) top->bottom: +, -, R, T
PH_MOD_Y = {"+": 20.51, "-": 22.51, "R": 24.51, "T": 26.51}

# carrier 2.54 mm male header, column parallel to the module's UART edge
PH_X = 43.0                                 # carrier 2.54 mm header column, 6 mm beyond the module edge
PH_PITCH = 2.54
HDR_N = 4
PH_Y1 = (PH_MOD_Y["+"] + PH_MOD_Y["T"]) / 2 + 1.5 * 2.54   # pin 1 = T; header centred on the module connector
# carrier wire pads in front of the terminal block wire entries
WP_X = -3.0

def K(x, y):  # module coords -> footprint coords
    return (round(x - CX, 4), round(y - CY, 4))

def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

# (pin number, name, type, side, label) -- see README for the T/R direction note
PINS = [
    (1, "T", "input", "L"), (2, "R", "output", "L"), (4, "VCC", "power_in", "L"), (3, "GND", "power_in", "L"),
    (5, "12V_OUT", "passive", "R"), (6, "GND_ISO", "passive", "R"), (7, "A", "bidirectional", "R"),
    (8, "B", "bidirectional", "R"), (9, "12V_IN", "passive", "R"), (10, "GND_ISO", "passive", "R"),
]

# ================= footprint =================
def rounded_rect(x0, y0, x1, y1, r, layer, w):
    o = []
    pts = [((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)),
           ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))]
    for a, b in pts:
        A, B = K(*a), K(*b)
        o.append(f'  (fp_line (start {f(A[0])} {f(A[1])}) (end {f(B[0])} {f(B[1])}) (layer "{layer}") (width {w}))')
    corners = [((x1 - r, y0), (x1, y0 + r), (x1 - r, y0 + r)), ((x1, y1 - r), (x1 - r, y1), (x1 - r, y1 - r)),
               ((x0 + r, y1), (x0, y1 - r), (x0 + r, y1 - r)), ((x0, y0 + r), (x0 + r, y0), (x0 + r, y0 + r))]
    for s, e, c in corners:
        a0 = math.atan2(s[1] - c[1], s[0] - c[0]); a1 = math.atan2(e[1] - c[1], e[0] - c[0])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        m = (c[0] + r * math.cos(a0 + d / 2), c[1] + r * math.sin(a0 + d / 2))
        S, M, E = K(*s), K(*m), K(*e)
        o.append(f'  (fp_arc (start {f(S[0])} {f(S[1])}) (mid {f(M[0])} {f(M[1])}) (end {f(E[0])} {f(E[1])}) (layer "{layer}") (width {w}))')
    return o

def rect(x0, y0, x1, y1, layer, w):
    A, B = K(x0, y0), K(x1, y1)
    return f'  (fp_rect (start {f(A[0])} {f(A[1])}) (end {f(B[0])} {f(B[1])}) (layer "{layer}") (width {w}) (fill none))'

def text(t, x, y, layer, size=1.0, rot=0, just=""):
    P = K(x, y); th = round(size * 0.15, 3)
    j = f" (justify {just})" if just else ""
    r = f" {rot}" if rot else ""
    return f'  (fp_text user "{t}" (at {f(P[0])} {f(P[1])}{r}) (layer "{layer}") (effects (font (size {size} {size}) (thickness {th})){j}))'

def footprint():
    o = []
    o.append(f'(footprint "{FP}" (version 20211014) (generator pcbnew)')
    o.append('  (layer "F.Cu")')
    o.append('  (descr "DFRobot DFR0845 Gravity Active Isolated RS485 to UART module (V1.0), 37x47mm, mounted on 4x M3 standoffs '
             '(holes 30x40mm). Carrier side: 2.54 mm 1x4 male pin header (6 mm from the module edge) for the Gravity UART cable (pads 1-4) '
             'and 6 wire pads in front of the screw terminals (pads 5-10). From DFRobot dimension drawing V1.0. '
             'https://wiki.dfrobot.com/dfr0845/")')
    o.append('  (tags "DFRobot DFR0845 Gravity RS485 UART isolated TD541S485H module")')
    o.append('  (attr through_hole)')
    o.append(f'  (fp_text reference "REF**" (at 0 {f(-CY - 1.6)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    o.append(f'  (fp_text value "{FP}" (at 0 {f(CY + 1.6)}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
    o.append('  (fp_text user "${REFERENCE}" (at 0 -6) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')

    # ---- F.Fab: module outline + parts on it ----
    o += rounded_rect(0, 0, W, H, R_CORNER, "F.Fab", 0.1)
    o.append(rect(0.21, 8.26, 8.41, 38.74, "F.Fab", 0.1))                 # terminal block
    o.append(text("RS485 + 12V-IN terminals", 6.6, 23.5, "F.Fab", 0.8, 90))
    o.append(rect(12.68, 0.45, 24.36, 8.58, "F.Fab", 0.1))                # B0512M isolated DC-DC
    o.append(text("DC-DC 10.2mm tall", 18.5, 4.5, "F.Fab", 0.7))
    o.append(rect(29.25, 17.51, 36.85, 29.51, "F.Fab", 0.1))              # module's PH2.0 UART
    o.append(text("UART", 33.0, 16.4, "F.Fab", 0.7))
    o.append(rect(11.69, 42.46, 18.39, 45.18, "F.Fab", 0.1))              # 120R switch
    o.append(text("120R SW", 15.0, 41.4, "F.Fab", 0.7))
    for lab, y in zip(["12V", "GND", "A", "B", "12V", "GND"], TB_Y):
        o.append(text(lab, 10.2, y, "F.Fab", 0.8))
    for x, y in HOLES:
        c = K(x, y)
        o.append(f'  (fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + 3.0)} {f(c[1])}) (layer "F.Fab") (width 0.1) (fill none))')
    # carrier header body
    o.append(rect(PH_X - 1.27, PH_Y1 + 1.27, PH_X + 1.27, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27, "F.Fab", 0.1))

    # ---- F.SilkS ----
    g = 0.15
    o += rounded_rect(-g, -g, W + g, H + g, R_CORNER + g, "F.SilkS", 0.12)
    o.append(text("DFR0845", CX, CY - 2, "F.SilkS", 1.0))
    o.append(text("RS485 ISO", CX, CY, "F.SilkS", 0.8))
    # PH socket outline + labels
    o.append(rect(PH_X - 1.33, PH_Y1 + 1.33, PH_X + 1.33, PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.33, "F.SilkS", 0.12))
    for i, lab in enumerate(["T", "R", "GND", "VCC"]):
        o.append(text(lab, PH_X + 2.0, PH_Y1 - i * PH_PITCH, "F.SilkS", 0.7, 0, "left"))
    # pin-1 marker for socket
    p = K(PH_X - 1.9, PH_Y1)
    o.append(f'  (fp_poly (pts (xy {f(p[0])} {f(p[1])}) (xy {f(p[0] - 0.8)} {f(p[1] - 0.5)}) (xy {f(p[0] - 0.8)} {f(p[1] + 0.5)}) (xy {f(p[0])} {f(p[1])})) (layer "F.SilkS") (width 0.12) (fill solid))')
    for lab, y in zip(["12V", "GND", "A", "B", "12Vi", "GND"], TB_Y):
        o.append(text(lab, WP_X - 1.6, y, "F.SilkS", 0.8, 0, "right"))

    # ---- F.CrtYd: module + standoff heads, wire-pad column, PH socket ----
    c = 0.25
    L = WP_X - 1.0 - c - 0.0
    wy0, wy1 = TB_Y[0] - 1.0 - c, TB_Y[-1] + 1.0 + c
    Rph = PH_X + 1.27 + c
    py0, py1 = PH_Y1 - (HDR_N - 1) * PH_PITCH - 1.27 - c, PH_Y1 + 1.27 + c
    poly = [(-c, -c), (W + c, -c), (W + c, py0), (Rph, py0), (Rph, py1), (W + c, py1), (W + c, H + c),
            (-c, H + c), (-c, wy1), (L, wy1), (L, wy0), (-c, wy0)]
    poly = [K(round(x, 2), round(y, 2)) for x, y in poly]
    for a, b in zip(poly, poly[1:] + poly[:1]):
        o.append(f'  (fp_line (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) (layer "F.CrtYd") (width 0.05))')

    # ---- pads ----
    # 1..4: 2.54 mm male header (KiCad PinHeader pad: 1.7 x 1.7, drill 1.0), pin 1 = T
    for i in range(4):
        P = K(PH_X, PH_Y1 - i * PH_PITCH)
        shape = "rect" if i == 0 else "oval"
        o.append(f'  (pad "{i + 1}" thru_hole {shape} (at {f(P[0])} {f(P[1])}) (size 1.7 1.7) (drill 1) (layers *.Cu *.Mask))')
    # 5..10: wire pads (22-24 AWG) in front of each screw terminal
    for i, y in enumerate(TB_Y):
        P = K(WP_X, y)
        shape = "rect" if i == 0 else "circle"
        o.append(f'  (pad "{i + 5}" thru_hole {shape} (at {f(P[0])} {f(P[1])}) (size 2 2) (drill 1) (layers *.Cu *.Mask))')
    # mounting holes for M3 standoffs
    for x, y in HOLES:
        P = K(x, y)
        o.append(f'  (pad "" np_thru_hole circle (at {f(P[0])} {f(P[1])}) (size 3.2 3.2) (drill 3.2) (layers *.Cu *.Mask))')

    # ---- 3D ----
    o.append(f'  (model "{MOD3D}"')
    o.append(f'    (offset (xyz 0 0 {f(STANDOFF)}))')
    o.append('    (scale (xyz 1 1 1))')
    o.append('    (rotate (xyz 0 0 0))')
    o.append('  )')
    P = K(PH_X, PH_Y1)
    o.append(f'  (model "{PH3D}"')
    o.append(f'    (offset (xyz {f(P[0])} {f(-P[1])} 0))')
    o.append('    (scale (xyz 1 1 1))')
    o.append('    (rotate (xyz 0 0 0))')
    o.append('  )')
    o.append(')')
    return "\n".join(o) + "\n"

# ================= symbol =================
def symbol():
    Wb, top = 15.24, 7.62
    Hb = top + 3.81
    L = ['(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)',
         f'  (symbol "{SYM}" (in_bom yes) (on_board yes)']
    def prop(k, v, i, x, y, hide=False, just=""):
        h = " hide" if hide else ""
        j = f" (justify {just})" if just else ""
        L.append(f'    (property "{k}" "{v}" (id {i}) (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)){j}{h}))')
    prop("Reference", "U", 0, -Wb, Hb + 1.27, just="left")
    prop("Value", "DFR0845", 1, Wb, Hb + 1.27, just="right")
    prop("Footprint", f"{LIB}:{FP}", 2, 0, -Hb - 2.54, True)
    prop("Datasheet", "https://wiki.dfrobot.com/dfr0845/", 3, 0, -Hb - 5.08, True)
    prop("ki_keywords", "DFRobot Gravity RS485 RS-485 UART TTL isolated converter TD541S485H module", 4, 0, 0, True)
    prop("ki_description", "DFRobot DFR0845 Gravity active isolated RS485 to UART module, 3.3-5V logic, 12V/2W isolated bus supply. "
         "T = data into the module (MCU TX), R = data out (MCU RX).", 5, 0, 0, True)
    prop("ki_fp_filters", "DFRobot*DFR0845*", 6, 0, 0, True)
    L.append(f'    (symbol "{SYM}_0_1"')
    L.append(f'      (rectangle (start {f(-Wb)} {f(Hb)}) (end {f(Wb)} {f(-Hb)}) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))')
    # isolation barrier
    L.append(f'      (polyline (pts (xy 0 {f(Hb - 1.27)}) (xy 0 {f(-Hb + 1.27)})) (stroke (width 0.254) (type dash) (color 0 0 0 0)) (fill (type none)))')
    L.append(f'      (text "UART" (at -7.62 {f(top + 2.2)} 0) (effects (font (size 1 1))))')
    L.append(f'      (text "RS485 (isolated)" (at 7.62 {f(top + 2.2)} 0) (effects (font (size 1 1))))')
    L.append('    )')
    L.append(f'    (symbol "{SYM}_1_1"')
    # layout (left: T, R, gap, VCC, GND; right: 12V_OUT..B, gap, 12V_IN, GND_ISO)
    left = [(1, "T", "input", top), (2, "R", "output", top - 2.54),
            (4, "VCC", "power_in", top - 7.62), (3, "GND", "power_in", -top)]
    right = [(5, "12V_OUT", "passive", top), (6, "GND_ISO", "passive", top - 2.54),
             (7, "A", "bidirectional", top - 5.08), (8, "B", "bidirectional", top - 7.62),
             (9, "12V_IN", "passive", top - 12.7), (10, "GND_ISO", "passive", -top)]
    for num, name, t, y in left:
        L.append(f'      (pin {t} line (at {f(-Wb - 2.54)} {f(y)} 0) (length 2.54) (name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))')
    for num, name, t, y in right:
        L.append(f'      (pin {t} line (at {f(Wb + 2.54)} {f(y)} 180) (length 2.54) (name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))')
    L.append('    )')
    L.append('  )')
    L.append(')')
    return "\n".join(L) + "\n"

# ================= 3D (CadQuery) =================
def M3(x, y):  # module coords -> model coords (origin module centre, y up)
    return (x - CX, -(y - CY))

def box(x0, y0, x1, y1, z0, z1):
    (ax, ay), (bx, by) = M3(x0, y0), M3(x1, y1)
    return cq.Workplane("XY").box(abs(bx - ax), abs(by - ay), z1 - z0, centered=False) \
        .translate((min(ax, bx), min(ay, by), z0))

def module_step(path):
    T = 1.6
    pcb = cq.Workplane("XY").box(W, H, T, centered=(True, True, False)).edges("|Z").fillet(R_CORNER)
    pcb = pcb.faces(">Z").workplane().pushPoints([M3(x, y) for x, y in HOLES]).hole(HOLE_D_MODULE)
    # screw terminal 6P 5.08, 10 mm tall, wire entries on the outer (-x) face, screws on top
    tb = box(0.21, 8.26, 8.41, 38.74, T, T + 10.0)
    for y in TB_Y:
        cx, cy = M3(TB_X, y)
        tb = tb.cut(cq.Workplane("XY").box(4.0, 3.6, 3.6).translate((M3(0.21, 0)[0] + 1.9, cy, T + 3.2)))
        tb = tb.cut(cq.Workplane("XY").circle(1.7).extrude(1.2).translate((cx, cy, T + 10.0 - 1.2)))
    screws = None
    for y in TB_Y:
        cx, cy = M3(TB_X, y)
        s = cq.Workplane("XY").circle(1.5).extrude(0.6).translate((cx, cy, T + 10.0 - 1.2))
        s = s.cut(cq.Workplane("XY").box(2.6, 0.5, 0.4).translate((cx, cy, T + 10.0 - 0.8)))
        screws = s if screws is None else screws.union(s)
    # B0512M-2WR2 SIP-4 isolated DC-DC, 11.6 x 6.0 x 10.16
    dcdc = box(12.72, 0.5, 24.32, 6.5, T, T + 10.16)
    # module PH2.0 side-entry UART connector (opening towards the right edge)
    ph = box(29.25, 18.2, 36.85, 28.8, T, T + 4.4)
    ph = ph.cut(box(31.0, 19.0, 37.0, 28.0, T + 0.8, T + 3.6))
    # 120R slide switch + actuator
    sw = box(11.69, 42.46, 18.39, 45.18, T, T + 1.5)
    act = box(15.25, 45.18, 16.65, 46.9, T + 0.3, T + 1.3)
    # bottom side: TD541S485H transceiver (approx. from product photo) and THT pin stubs
    u1 = box(13.3, 16.4, 23.7, 30.7, -2.65, 0)
    pins = None
    pin_pos = [(TB_X, y) for y in TB_Y] + [(x, 1.723) for x in (14.71, 17.25, 19.79, 22.33)]
    for x, y in pin_pos:
        c = cq.Workplane("XY").circle(0.5).extrude(2.0).translate((*M3(x, y), -2.0))
        pins = c if pins is None else pins.union(c)
    # a few SMD parts on top for orientation
    smd = None
    for x0, y0, x1, y1, h in [(21.9, 21.0, 25.9, 23.5, 2.3), (21.9, 25.5, 25.9, 28.0, 2.3), (21.9, 32.5, 25.9, 35.0, 2.3),
                              (31.0, 11.6, 33.0, 14.4, 1.2), (26.4, 7.7, 29.2, 9.5, 1.0), (27.1, 15.0, 29.5, 16.0, 1.0)]:
        b = box(x0, y0, x1, y1, T, T + h)
        smd = b if smd is None else smd.union(b)
    a = cq.Assembly(name="DFRobot_DFR0845")
    a.add(pcb, name="pcb", color=cq.Color(0.08, 0.08, 0.08))
    a.add(tb, name="terminal_block", color=cq.Color(0.1, 0.6, 0.25))
    a.add(screws, name="screws", color=cq.Color(0.75, 0.75, 0.75))
    a.add(dcdc, name="dcdc_B0512M", color=cq.Color(0.12, 0.12, 0.12))
    a.add(ph, name="uart_PH2", color=cq.Color(0.95, 0.9, 0.8))
    a.add(sw, name="switch", color=cq.Color(0.2, 0.2, 0.2))
    a.add(act, name="switch_actuator", color=cq.Color(0.85, 0.85, 0.85))
    a.add(u1, name="U1_TD541S485H", color=cq.Color(0.1, 0.1, 0.1))
    a.add(pins, name="tht_pins", color=cq.Color(0.8, 0.8, 0.8))
    a.add(smd, name="smd", color=cq.Color(0.15, 0.15, 0.15))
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
module_step(os.path.join(OUT, f"{LIB}.3dshapes", "DFRobot_DFR0845.step"))
header_step(os.path.join(OUT, f"{LIB}.3dshapes", "PinHeader_1x04_P2.54mm_Vertical_simple.step"))
print("done")
