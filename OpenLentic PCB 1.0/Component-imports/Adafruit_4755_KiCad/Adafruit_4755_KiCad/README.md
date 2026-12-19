# Adafruit 4755 Universal USB / DC / Solar LiPo charger (bq24074) – KiCad 6+ library

Everything here comes from Adafruit's own design files:
- **Footprint:** taken from the EagleCAD board, `github.com/adafruit/Adafruit-BQ24074-PCB` (`Adafruit_BQ24074.brd`). Pad positions, outline and holes are exact.
- **3D model:** `4755 USB Solar Charger.step` from `github.com/adafruit/Adafruit_CAD_Parts`. It's MIT licensed; the licence file is included in `Adafruit_4755.3dshapes/`.

## Files
- `Adafruit_4755.kicad_sym` – symbol `Adafruit_4755_bq24074_Charger`. It has 11 pins, numbered as Adafruit's Eagle header JP3.
- `Adafruit_4755.pretty/`
  - `Adafruit_4755_bq24074_1x11_P2.54mm` – just the header (1.7 mm pads, 1.0 mm drill).
  - `Adafruit_4755_bq24074_1x11_P2.54mm_MountingHoles` – the same, plus 4 × 2.7 mm NPTH holes for M2.5 screws, matching the board's 2.5 mm holes at its corners.
- `Adafruit_4755.3dshapes/` – Adafruit's STEP model, plus a simple 1×11 header model.

## Footprint details
- The origin is at pin 1, which is the GND pin at the **right** end of the header in top view. The header runs along the bottom edge, 2.54 mm in from the edge.
- The board is 38.10 × 33.02 mm with 2.54 mm corner radii.
- The USB-C port sticks out 1.0 mm past the left edge, and the DC jack sticks out 3.2 mm. The courtyard includes both. Leave room for the plugs as well.
- The JST-PH BATT and LOAD sockets open toward the right edge.
- The board has nothing on its underside. The 3D model sits on a standard header, with the module's board 2.5 mm above yours.

## Pinout (header, left → right in top view)
| Pin | Name | Notes |
|---|---|---|
| 11 | VBUS | Input rail (USB/DC/solar, 5–10 V) |
| 10 | GND | |
| 9 | THERM | Battery thermistor (10K NTC). A jumper on the board ties it to a fixed resistor. |
| 8 | ISET | Charge-current set. The board has 0.5 / 1.0 / 1.5 A solder jumpers; 1.0 A is closed by default. |
| 7 | ~CE | Charge enable, active low |
| 6 | ~PGOOD | Open drain, low = input power good |
| 5 | ~CHG | Open drain, low = charging |
| 4 | OUT | Power-path load output, ≤4.4 V |
| 3 | GND | |
| 2 | LIPO | Battery + |
| 1 | GND | |

For a 3.3 V MCU such as the ESP32, read ~PGOOD and ~CHG with pull-ups to 3.3 V. They're open-drain outputs.
