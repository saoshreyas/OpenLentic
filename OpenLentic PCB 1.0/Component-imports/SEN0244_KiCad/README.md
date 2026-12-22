# DFRobot SEN0244 Gravity Analog TDS Meter – KiCad 6+ library

This is the signal board ("TDS Meter V1.0") from DFRobot product 1662.

Geometry comes from DFRobot's vector layout `SEN0244_analog-tds-sensor_layout_V1.0.pdf`. That drawing gives the 42 × 32 mm board, the 35 × 25 mm hole spacing and the Ø3.05 mm holes, so the outline, holes and connector pads are exact. The pin order comes from `SEN0244_analog-tds-sensor_schematics_V1.0.pdf`: J2 pin 1 = A (signal), 2 = VCC, 3 = GND.

## Files
- `SEN0244.kicad_sym` – symbol `DFRobot_SEN0244_TDS_Meter`. Pins: 1 A (0–2.3 V, which is 0–1000 ppm), 2 VCC (3.3–5.5 V), 3 GND.
- `SEN0244.pretty/DFRobot_SEN0244_TDS_Standoff_PH-Socket.kicad_mod` – footprint for mounting on standoffs.
  - The origin is at the centre of the board, in top view. The probe socket (XH2.54-2P, side entry) is on the left edge, and the Gravity PH2.0-3P connector is on the right edge.
  - There are 4 × 3.2 mm NPTH holes for M3 standoffs, 35 × 25 mm apart.
  - Pads 1–3 are a 2.54 mm 1×3 male pin header (1.7 mm pads, 1.0 mm drill). Its pin column sits 6 mm outside the right edge, centred on the module's connector. Pin 1 = A, 2 = +, 3 = −. Use a Gravity PH2.0-to-Dupont (female) cable and match the wire order to these pins. The footprint keeps its original name (`..._PH-Socket`) so symbols you've already placed stay linked.
  - The probe plug enters from the left edge. The fab layer marks about 12 mm of room for the plug and the cable bend; the courtyard doesn't include it.
- `SEN0244.3dshapes/` – a simplified board model with both connectors, sitting on 6 mm standoffs (Offset Z = 6), plus the 2.54 mm header.

## Notes for the buoy
- The board drives the probe with AC (CD4060 oscillator, ±3 V charge pump), so it doesn't polarise the electrodes. It is **not isolated**, though.
- Don't put the TDS probe and the pH probe in the same water at the same time, both powered from one supply. They will interfere with each other. Power them one at a time, for example by switching VCC from a GPIO or load switch, or isolate one of them.
- The output is temperature-dependent. Use your DS18B20 reading for the compensation in DFRobot's GravityTDS library.

## Install
Copy the `SEN0244_KiCad` folder into your project folder. Then add `SEN0244.kicad_sym` and `SEN0244.pretty` as libraries, both with the nickname `SEN0244`.
