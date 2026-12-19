#!/usr/bin/env python3
"""KiCad 6+ library for the Teyleten Robot ATGM336H GPS+BDS breakout (black 'GOOUUU GPS+BD' board).

No manufacturer drawing exists for this breakout. Board size 15.7 x 13.1 mm is the size the board's
other sellers publish (ElectroDragon, Open-Electronics); the 1x5 2.54 mm header runs along the
13.1 mm edge, centred, ~1.5 mm in from it (from product photos). Pin order (top silk): VCC GND TX RX PPS.
The ATGM336H-5N module (10.1 x 9.7 mm) is on the top side; the u.FL antenna jack and the backup cell
are on the bottom side.

Board coords: x along 15.7 mm from the header edge, y along 13.1 mm from the VCC end, top view.
"""
import os, sys
import cadquery as cq

OUT = sys.argv[1]
LIB = "ATGM336H"
SYM = "Teyleten_ATGM336H_GPS"
BW, BH, T = 15.7, 13.1, 1.0
PX = 1.5
PY = [(BH - 4 * 2.54) / 2 + 2.54 * i for i in range(5)]   # 1.47 .. 11.63
NAMES = [("VCC", "power_in"), ("GND", "power_in"), ("TXD", "output"), ("RXD", "input"), ("PPS", "output")]
MOD = (4.9, 2.4, 15.0, 12.1)        # ATGM336H-5N can (x0,y0,x1,y1), 2.4 mm tall
UFL = (10.6, 3.6, 13.4, 6.2)        # u.FL jack on the bottom (approx. from photos)
CELL = (7.4, 8.2, 2.4)              # backup cell centre x, y, radius (bottom, approx.)
HDR = 2.5                           # standard male header plastic height = gap to carrier

VARIANTS = {
    "Teyleten_ATGM336H_ModuleUp_1x05_P2.54mm": False,    # GPS can on top, u.FL facing the carrier
    "Teyleten_ATGM336H_ModuleDown_1x05_P2.54mm": True,   # board flipped, u.FL on top
}

def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

def bmap(x, y, flipped):
    """board coords -> footprint coords (KiCad, y down), origin = pin 1."""
    yy = (BH - y) if flipped else y
    y1 = (BH - PY[0]) if flipped else PY[0]
    return (round(x - PX, 4), round(yy - y1, 4))

def footprint(name, flipped):
    o = [f'(footprint "{name}" (version 20211014) (generator pcbnew)', '  (layer "F.Cu")']
    side = ("board mounted upside down (ATGM336H can facing the carrier, u.FL jack and backup cell on top; "
            "pin order mirrored)") if flipped else \
           ("ATGM336H can on top; u.FL jack and backup cell underneath, facing the carrier")
    o.append(f'  (descr "Teyleten Robot ATGM336H GPS+BDS breakout (GOOUUU GPS+BD), 15.7x13.1mm, 1x5 2.54mm header VCC GND TXD RXD PPS, {side}. '
             'Board size from seller listings, header position from photos - check against your board.")')
    o.append('  (tags "ATGM336H ATGM336H-5N GPS GNSS BDS BeiDou breakout module Teyleten GOOUUU")')
    o.append('  (attr through_hole)')
    x0, y0 = bmap(0, 0, flipped); x1, y1 = bmap(BW, BH, flipped)
    bx0, bx1 = min(x0, x1), max(x0, x1); by0, by1 = min(y0, y1), max(y0, y1)
    o.append(f'  (fp_text reference "REF**" (at {f((bx0 + bx1) / 2)} {f(by0 - 1.3)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    o.append(f'  (fp_text value "{name}" (at {f((bx0 + bx1) / 2)} {f(by1 + 1.3)}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    # fab: board, GPS can, u.FL, cell
    o.append(f'  (fp_rect (start {f(bx0)} {f(by0)}) (end {f(bx1)} {f(by1)}) (layer "F.Fab") (width 0.1) (fill none))')
    def frect(r, layer="F.Fab"):
        a = bmap(r[0], r[1], flipped); b = bmap(r[2], r[3], flipped)
        return f'  (fp_rect (start {f(min(a[0], b[0]))} {f(min(a[1], b[1]))}) (end {f(max(a[0], b[0]))} {f(max(a[1], b[1]))}) (layer "{layer}") (width 0.1) (fill none))'
    o.append(frect(MOD))
    o.append(frect(UFL))
    c = bmap(CELL[0], CELL[1], flipped)
    o.append(f'  (fp_circle (center {f(c[0])} {f(c[1])}) (end {f(c[0] + CELL[2])} {f(c[1])}) (layer "F.Fab") (width 0.1) (fill none))')
    u = bmap((UFL[0] + UFL[2]) / 2, UFL[3] + 0.8 if not flipped else UFL[1] - 0.8, flipped)
    lab = "u.FL (top)" if flipped else "u.FL (under board)"
    o.append(f'  (fp_text user "{lab}" (at {f(u[0])} {f(u[1])}) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.09))))')
    m = bmap((MOD[0] + MOD[2]) / 2, (MOD[1] + MOD[3]) / 2, flipped)
    o.append(f'  (fp_text user "${{REFERENCE}}" (at {f(m[0])} {f(m[1] - 3.6)}) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    for i, (n, t) in enumerate(NAMES):
        p = bmap(PX, PY[i], flipped)
        o.append(f'  (fp_text user "{n}" (at {f(p[0] + 1.3)} {f(p[1])}) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.09)) (justify left)))')
    # silk: board outline 0.12 outside, pin 1 marker, labels
    g = 0.12
    o.append(f'  (fp_rect (start {f(bx0 - g)} {f(by0 - g)}) (end {f(bx1 + g)} {f(by1 + g)}) (layer "F.SilkS") (width 0.12) (fill none))')
    o.append(f'  (fp_poly (pts (xy {f(bx0 - 0.4)} 0) (xy {f(bx0 - 1.2)} -0.5) (xy {f(bx0 - 1.2)} 0.5) (xy {f(bx0 - 0.4)} 0)) (layer "F.SilkS") (width 0.12) (fill solid))')
    for i, (n, t) in enumerate(NAMES):
        p = bmap(PX, PY[i], flipped)
        o.append(f'  (fp_text user "{n}" (at {f(bx0 - 1.5)} {f(p[1])}) (layer "F.SilkS") (effects (font (size 0.7 0.7) (thickness 0.1)) (justify right)))')
    # courtyard
    c = 0.25
    o.append(f'  (fp_rect (start {f(bx0 - c)} {f(by0 - c)}) (end {f(bx1 + c)} {f(by1 + c)}) (layer "F.CrtYd") (width 0.05) (fill none))')
    # pads
    for i in range(5):
        p = bmap(PX, PY[i], flipped)
        shape = "rect" if i == 0 else "circle"
        o.append(f'  (pad "{i + 1}" thru_hole {shape} (at {f(p[0])} {f(p[1])}) (size 1.7 1.7) (drill 1) (layers *.Cu *.Mask))')
    stepname = name + ".step"
    o.append(f'  (model "${{KIPRJMOD}}/ATGM336H_KiCad/ATGM336H.3dshapes/{stepname}"')
    o.append('    (offset (xyz 0 0 0))')
    o.append('    (scale (xyz 1 1 1))')
    o.append('    (rotate (xyz 0 0 0))')
    o.append('  )')
    o.append(')')
    return "\n".join(o) + "\n"

def symbol():
    w, top = 7.62, 5.08
    L = ['(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)',
         f'  (symbol "{SYM}" (in_bom yes) (on_board yes)',
         f'    (property "Reference" "U" (id 0) (at {f(-w)} {f(top + 3.81)} 0) (effects (font (size 1.27 1.27)) (justify left)))',
         f'    (property "Value" "ATGM336H" (id 1) (at {f(w)} {f(top + 3.81)} 0) (effects (font (size 1.27 1.27)) (justify right)))',
         f'    (property "Footprint" "{LIB}:Teyleten_ATGM336H_ModuleUp_1x05_P2.54mm" (id 2) (at 0 {f(-top - 5.08)} 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "Datasheet" "https://www.amazon.com/dp/B09LQDG1HY" (id 3) (at 0 -12.7 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_keywords" "ATGM336H ATGM336H-5N GPS GNSS BDS BeiDou breakout module Teyleten" (id 4) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_description" "Teyleten Robot ATGM336H GPS+BDS breakout, 3.3-5V supply, UART 9600 baud NMEA (TXD = data out), PPS output, u.FL active antenna" (id 5) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '    (property "ki_fp_filters" "Teyleten*ATGM336H*" (id 6) (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         f'    (symbol "{SYM}_0_1"',
         f'      (rectangle (start {f(-w)} {f(top + 2.54)}) (end {f(w)} {f(-top - 2.54)}) (stroke (width 0.254) (type default) (color 0 0 0 0)) (fill (type background)))',
         f'      (text "GPS+BDS" (at 0 0 0) (effects (font (size 1 1))))',
         '    )',
         f'    (symbol "{SYM}_1_1"']
    pins = [(1, "VCC", "power_in", -w - 2.54, top, 0), (2, "GND", "power_in", -w - 2.54, -top, 0),
            (3, "TXD", "output", w + 2.54, top, 180), (4, "RXD", "input", w + 2.54, top - 2.54, 180),
            (5, "PPS", "output", w + 2.54, -top, 180)]
    for n, nm, t, x, y, a in pins:
        L.append(f'      (pin {t} line (at {f(x)} {f(y)} {a}) (length 2.54) (name "{nm}" (effects (font (size 1.27 1.27)))) (number "{n}" (effects (font (size 1.27 1.27)))))')
    L += ['    )', '  )', ')']
    return "\n".join(L) + "\n"

def step(path, flipped):
    """Assembly in footprint 3D coords: origin = pin 1, +y = towards the top of the PCB view, z = 0 on the carrier."""
    def P(x, y):
        k = bmap(x, y, flipped)
        return (k[0], -k[1])
    def box(r, z0, z1):
        a, b = P(r[0], r[1]), P(r[2], r[3])
        return cq.Workplane("XY").box(abs(b[0] - a[0]), abs(b[1] - a[1]), z1 - z0, centered=False) \
            .translate((min(a[0], b[0]), min(a[1], b[1]), z0))
    zb0, zb1 = HDR, HDR + T                    # PCB
    up_side = (zb1, +1) if not flipped else (zb0, -1)    # where the GPS can sits
    dn_side = (zb0, -1) if not flipped else (zb1, +1)    # where u.FL/cell sit
    pcb = box((0, 0, BW, BH), zb0, zb1)
    for i in range(5):
        x, y = P(PX, PY[i])
        pcb = pcb.cut(cq.Workplane("XY").circle(0.5).extrude(T + 0.2).translate((x, y, zb0 - 0.1)))
    def slab(r, base, d, h):
        return box(r, base, base + h) if d > 0 else box(r, base - h, base)
    can = slab(MOD, up_side[0], up_side[1], 2.4)
    ufl = slab(UFL, dn_side[0], dn_side[1], 1.25)
    cx, cy = P(CELL[0], CELL[1])
    cz = dn_side[0] if dn_side[1] > 0 else dn_side[0] - 1.4
    cell = cq.Workplane("XY").circle(CELL[2]).extrude(1.4).translate((cx, cy, cz))
    # 1x5 male header: plastic on the carrier, pins 3 mm into the carrier, short end through the board
    hx, hy0 = P(PX, PY[0]); _, hy4 = P(PX, PY[4])
    plastic = cq.Workplane("XY").box(2.5, abs(hy4 - hy0) + 2.54, HDR, centered=False) \
        .translate((hx - 1.25, min(hy0, hy4) - 1.27, 0))
    pins = None
    for i in range(5):
        x, y = P(PX, PY[i])
        p = cq.Workplane("XY").box(0.64, 0.64, 3.0 + HDR + T + 2.0, centered=(True, True, False)).translate((x, y, -3.0))
        pins = p if pins is None else pins.union(p)
    a = cq.Assembly(name="Teyleten_ATGM336H")
    a.add(pcb, name="pcb", color=cq.Color(0.06, 0.06, 0.06))
    a.add(can, name="ATGM336H_5N", color=cq.Color(0.8, 0.8, 0.82))
    a.add(ufl, name="uFL", color=cq.Color(0.85, 0.7, 0.3))
    a.add(cell, name="backup_cell", color=cq.Color(0.75, 0.75, 0.75))
    a.add(plastic, name="header_plastic", color=cq.Color(0.1, 0.1, 0.1))
    a.add(pins, name="header_pins", color=cq.Color(0.85, 0.75, 0.4))
    a.save(path, exportType="STEP")

os.makedirs(os.path.join(OUT, f"{LIB}.pretty"), exist_ok=True)
os.makedirs(os.path.join(OUT, f"{LIB}.3dshapes"), exist_ok=True)
for name, fl in VARIANTS.items():
    open(os.path.join(OUT, f"{LIB}.pretty", name + ".kicad_mod"), "w").write(footprint(name, fl))
    step(os.path.join(OUT, f"{LIB}.3dshapes", name + ".step"), fl)
open(os.path.join(OUT, f"{LIB}.kicad_sym"), "w").write(symbol())
print("done")
