# DFRobot DFR0055 Gravity Terminal Sensor Adapter V2 – KiCad 6+ library

This is the "Plugable Terminal V2" adapter that ships in the KIT0021 waterproof DS18B20 kit (dfrobot.com/product-1354).

## ⚠ Where the dimensions come from
DFRobot publishes only the board size (34 × 22 mm) and a pinout, with no dimension drawing. I measured everything else from DFRobot's top-down product photo (`DFR0055_Dim_02.jpg`, about 16.5 px/mm). Then I snapped the values to DFRobot's usual Gravity layout:
- **M3 holes:** 3.5 mm from the top and bottom edges, 15 mm apart, at x = 23 mm.
- **Gravity connector:** 2 mm pitch.

Expect ±0.3 mm. Check the two hole positions with calipers before ordering. If they differ, edit the numbers at the top of `gen_dfr0055.py` and run it again (it needs CadQuery).

## Files
- `DFR0055.kicad_sym` – symbol `DFRobot_DFR0055_Terminal_Adapter`. Pins: 1 D, 2 VCC, 3 GND.
- `DFR0055.pretty/DFRobot_DFR0055_Standoff_PH-Socket.kicad_mod` – footprint for mounting on standoffs.
  - The origin is at the centre of the module, in top view. The push terminal is on the left, with wires entering from the left edge. The Gravity connector is on the right.
  - There are 2 × 3.2 mm NPTH holes for M3 standoffs. Both holes are on the Gravity side, so the terminal end has no support. Pressing the terminal levers loads that end, so put a spacer or some foam under it.
  - Pads 1–3 are a 2.54 mm 1×3 male pin header (1.7 mm pads, 1.0 mm drill). Its pin column sits 6 mm outside the right edge, centred on the module's connector. Pin 1 = D, 2 = +, 3 = −. Use a Gravity PH2.0-to-Dupont (female) cable and match the wire order to these pins. The footprint keeps its original name (`..._PH-Socket`) so symbols you've already placed stay linked.
- `DFR0055.3dshapes/` – a simplified module model on 6 mm standoffs (Offset Z = 6), plus the 2.54 mm header.

## Pinout and pull-up
| Gravity | Push terminal | DS18B20 wire (type A) |
|---|---|---|
| D | A | yellow |
| + | B | red |
| − | C | black |

The board has two jumpers. One adds a 10 kΩ pull-up from A to B, and the other a 10 kΩ pull-down from A to C. **For a DS18B20, fit the PULL UP jumper only.** The datasheet calls for 4.7 kΩ. At 3.3 V with the 90 cm probe cable, 10 kΩ usually works. On longer runs, add a 4.7 kΩ pull-up on your own board instead.

## Install
Copy the `DFR0055_KiCad` folder into your project folder. Then add `DFR0055.kicad_sym` and `DFR0055.pretty` as libraries, both with the nickname `DFR0055`.
