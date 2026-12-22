# DFRobot SEN0169-V2 pH signal board – KiCad 6+ library

This is the "Gravity pH Meter V2.0" signal board from the 7/24 Industrial Analog pH Meter Kit V2 (dfrobot.com/product-2069).

Its geometry comes from DFRobot's `SEN0169-V2_analog-ph-sensor-v2-pro_layout_V1.0.pdf`. That file is a raster drawing at 14.39 px/mm. The drawing gives the board size (42 × 32 mm) and the hole spacing (35 × 25 mm). I measured the BNC and the Gravity connector from the same drawing, so expect about ±0.1 mm.

## Files
- `SEN0169-V2.kicad_sym` – symbol `DFRobot_SEN0169-V2_pH_Meter`. Pins: 1 A (analog out, 0–3.0 V), 2 VCC (3.3–5.5 V), 3 GND.
- `SEN0169-V2.pretty/DFRobot_SEN0169-V2_pH_Standoff_PH-Socket.kicad_mod` – footprint for mounting on standoffs.
  - The origin is at the centre of the board, in top view, with the BNC on the left and the Gravity connector on the right.
  - There are 4 × 3.2 mm NPTH holes for M3 standoffs, 35 × 25 mm apart and 3.5 mm in from each edge.
  - Pads 1–3 are a 2.54 mm 1×3 male pin header (1.7 mm pads, 1.0 mm drill). Its pin column sits 6 mm outside the right edge, centred on the module's connector. Pin 1 = A, 2 = +, 3 = −. Use a Gravity PH2.0-to-Dupont (female) cable and match the wire order to these pins. The footprint keeps its original name (`..._PH-Socket`) so symbols you've already placed stay linked.
  - **The BNC sticks out 21.2 mm past the left edge**, at a height of 13.8 mm. The courtyard includes it. The probe's BNC plug adds about another 25 mm, plus room to bend the cable. That extra space is marked on F.Fab only, so leave it clear at the edge of your board or enclosure.
- `SEN0169-V2.3dshapes/` – a simplified model of the board with the BNC, sitting on 6 mm standoffs (Offset Z = 6), plus the 2.54 mm header.

## Notes
- Gravity pin order on the module's silkscreen, from bottom to top: A, +, −.
- The output is 0–3.0 V, so it suits a 3.3 V ADC such as the ESP32's. The ESP32's ADC is nonlinear near the rails, so calibrate with buffer solutions in the voltage range you'll actually use.
- For a probe left in water for long periods (the 7/24 kit), keep the probe input away from noisy grounds on the carrier. The signal board is not isolated.

## Install
Copy the `SEN0169-V2_KiCad` folder into your project folder. Then add `SEN0169-V2.kicad_sym` and `SEN0169-V2.pretty` as libraries, both with the nickname `SEN0169-V2`.
