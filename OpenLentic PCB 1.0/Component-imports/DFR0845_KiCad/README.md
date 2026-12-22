# DFRobot DFR0845 – KiCad 6+ library

Covers the Gravity: Active Isolated RS485 to UART module, board V1.0. It uses a Mornsun TD541S485H transceiver and a B0512M-2WR2 isolated DC-DC converter.
The geometry comes from DFRobot's dimension drawing (`DFR0845_..._dimension_V1.0.pdf`, a vector drawing scaled to its 37.00 / 47.00 mm dimensions). The pins come from `DFR0845_..._schematics_V1.0.pdf`.

## Files
- `DFR0845.kicad_sym` – symbol `DFRobot_DFR0845`, with 10 pins and a dashed line marking the isolation barrier
- `DFR0845.pretty/DFRobot_DFR0845_Standoff_PH-Socket.kicad_mod` – footprint
- `DFR0845.3dshapes/DFRobot_DFR0845.step` – simplified module model (board, terminals, DC-DC, UART connector, switch, bottom-side U1)
- `DFR0845.3dshapes/PinHeader_1x04_P2.54mm_Vertical_simple.step` – simplified model of the carrier's 2.54 mm header

## Install
1. Copy the `DFR0845_KiCad` folder into your project folder. The 3D paths use `${KIPRJMOD}/DFR0845_KiCad/...`.
2. Add `DFR0845.kicad_sym` to the symbol libraries and `DFR0845.pretty` to the footprint libraries, both with the nickname `DFR0845`.

## Footprint (standoff mount)
- The origin is at the centre of the module, in top view, with the screw terminals on the left and the UART connector on the right.
- There are 4 × 3.2 mm NPTH holes for M3 standoffs, 30 × 40 mm apart, each 3.5 mm in from the edges. The board is 37 × 47 mm with 3.5 mm corner radii.
- **Pads 1–4** are a 2.54 mm 1×4 male pin header (1.7 mm pads, 1.0 mm drill). Its pin column sits 6 mm outside the module's UART edge, centred on the module's connector. Pad 1 = T, 2 = R, 3 = GND, 4 = VCC. Use a Gravity PH2.0-to-Dupont (female) cable and match the wire order to these pins. The footprint keeps its original name (`..._PH-Socket`) so symbols you've already placed stay linked.
- **Pads 5–10** are wire pads (2.0 mm pad, 1.0 mm drill, for 22–24 AWG), placed in front of each screw-terminal wire entry. From top to bottom they are RS485 12V, GND_ISO, A, B, 12V-IN, GND_ISO. If your field cable goes straight into the module's terminals, put no-connect flags on symbol pins 5–10 and leave these pads unused.
- The 3D model sits on 6 mm standoffs (Offset Z = 6 mm). The bottom side carries U1, which is about 2.7 mm tall, and the through-hole pin stubs, so don't go below about 5 mm. To change the height, open Footprint Properties → 3D Models.

## ⚠ T/R direction
DFRobot's schematic shows P1 pin "T" connected through a level shifter to the TD541S485H **TXD input**, and "R" connected from its **RXD output**. So **MCU TX → T** and **MCU RX ← R**. This is a straight-through connection, not crossed. The symbol pin types follow this: T is an input and R is an output.

## Power and grounds
- `VCC` / `GND`: 3.3–5 V on the logic side.
- `12V_OUT` and `12V_IN` are the same isolated 12 V net (`12V_1`). The on-board isolated supply feeds it through a diode and can deliver up to 2 W (about 160 mA). An external 12 V supply on 12V-IN can also feed it.
- `GND_ISO` is the isolated bus ground (PGND). Keep it separate from `GND` on your carrier, or you lose the isolation.
- The 120 Ω termination is switched on the module itself (S1).

## Assumptions
- The module's own mounting-hole drill isn't dimensioned on the drawing, which shows only a 6.0 mm ring. The 3D model uses 3.1 mm.
- Component heights in the 3D model are typical values for those parts: 10 mm for the terminal block, 10.16 mm for the SIP-4 DC-DC and 4.4 mm for the PH connector. U1's position on the bottom side was estimated from DFRobot's product photo.
