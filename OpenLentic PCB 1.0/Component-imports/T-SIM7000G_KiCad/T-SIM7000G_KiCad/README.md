# LilyGO T-SIM7000G – KiCad 6+ library

Board revision: v20200415 / "V1.1" (ESP32-WROVER-B + SIMCom SIM7000G).
Geometry comes from LilyGO's DXF and STEP files (`T-SIM7000G..dxf`, `T-SIM7000G(6.08).stp`). The pin map was checked against LilyGO schematic `SIM7000G_20200415.pdf` (connectors U5/U6) and the official pinout image.

## Files
- `T-SIM7000G.kicad_sym` – symbol `LILYGO_T-SIM7000G` (32 pins)
- `T-SIM7000G.pretty/LILYGO_T-SIM7000G.kicad_mod` – footprint with the two 1x16 headers only
- `T-SIM7000G.pretty/LILYGO_T-SIM7000G_MountingHoles.kicad_mod` – same footprint plus the module's 3 mounting holes as M3 (3.2 mm NPTH) holes
- `T-SIM7000G.3dshapes/LILYGO_T-SIM7000G.step` – LilyGO's PCB STEP, used as the 3D model

## Install
1. Copy this whole `T-SIM7000G_KiCad` folder into your KiCad project folder.
2. Add `T-SIM7000G.kicad_sym` in Preferences → Manage Symbol Libraries, with nickname `T-SIM7000G`.
3. Add `T-SIM7000G.pretty` in Preferences → Manage Footprint Libraries, with nickname `T-SIM7000G`.

The 3D path is `${KIPRJMOD}/T-SIM7000G_KiCad/T-SIM7000G.3dshapes/LILYGO_T-SIM7000G.step`. If you keep the library somewhere else, edit that path.

## Footprint
- Origin is at pin 1 (left header, top pin = 3V3). The view is from the top, with the module mounted component side up.
- Header rows are 30.48 mm apart with a 2.54 mm pitch. Pads are 1.7 mm with a 1.0 mm drill, the standard size for header pins. (The module's own holes have a 0.9 mm drill.)
- Board size is 32.89 × 110.54 mm. F.Fab shows the true outline, including the antenna notch, the 18650-holder area and where the USB-C and power switch stick out. The courtyard includes the USB-C (+0.94 mm on the right) and the switch lever (+1.8 mm on the left).

## ⚠ Stack height: 18650 holder on the module's underside
The battery holder hangs **14.5 mm below the module PCB**, between the header rows. The holder spans footprint x 4.98–25.98 mm and y 7.47–84.00 mm. A standard female header with a male header (about 11 mm total) is **not** tall enough. Use one of these options:
- tall female headers or stacking headers giving at least 14.5 mm, or more with a cell installed;
- a cut-out in your carrier PCB under the holder;
- keep the area under the holder free of tall parts.

The 3D model is offset Z = 16.2 mm, so the holder just touches the carrier. Change this to your real stack height in Footprint Properties → 3D Models.

## Pin map (numbering goes counter-clockwise, like a DIP package)
| # | Left header (top→bottom) | # | Right header (top→bottom) |
|---|---|---|---|
| 1 | 3V3 | 32 | TXD (IO1) |
| 2 | GND | 31 | RXD (IO3) |
| 3 | IO32 | 30 | 3V3 |
| 4 | IO33 | 29 | GND |
| 5 | IO34 (input only) | 28 | IO22 |
| 6 | IO35 – battery ADC | 27 | IO21 |
| 7 | IO25 – modem DTR | 26 | IO23 |
| 8 | IO26 – modem UART (ESP RX) | 25 | IO19 |
| 9 | IO27 – modem UART (ESP TX) | 24 | IO18 |
| 10 | IO4 – modem PWRKEY | 23 | IO5 |
| 11 | IO2 – SD MISO | 22 | IO39 / SVN (input only) |
| 12 | IO15 – SD MOSI | 21 | IO36 / SVP – solar ADC (input only) |
| 13 | IO14 – SD SCK | 20 | IO0 (BOOT) |
| 14 | IO13 – SD CS | 19 | RST / EN |
| 15 | IO12 – LED | 18 | GND |
| 16 | VBAT | 17 | VIN (= USB VBUS, 5 V) |

The names after "/" in the symbol show what the board already uses that GPIO for. Those pins are still brought out to the header, but they are not free.
