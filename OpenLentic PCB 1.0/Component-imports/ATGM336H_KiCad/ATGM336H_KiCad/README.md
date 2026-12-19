# Teyleten Robot ATGM336H GPS+BDS breakout – KiCad 6+ library

This library is for the black breakout board sold by Teyleten Robot (Amazon B09LQDG1HY). The same board is also sold as "GOOUUU GPS+BD". It carries a ZHONGKEWEI ATGM336H-5N module (AT6558 chip, 10.1 × 9.7 mm) and a 1×5 2.54 mm header. Pin order on the silkscreen is VCC, GND, TX, RX, PPS.

## ⚠ Measure your board first
Teyleten publishes no drawing. These dimensions come from other sources:
- **Board 15.7 × 13.1 mm:** the size other sellers list for this exact board (ElectroDragon, Open-Electronics).
- **Header:** placed from product photos. It runs along the 13.1 mm edge, centred on it, with its centreline 1.5 mm in from that edge.
- **Underside parts:** the positions of the u.FL jack and the backup cell are only approximate.

Before you order PCBs, check the board size and the header position with calipers. If they differ, change `BW`, `BH`, `PX` and `PY` in `gen_atgm336h.py` and run it again. You need CadQuery to regenerate the STEP files.

## Files
- `ATGM336H.kicad_sym` – symbol `Teyleten_ATGM336H_GPS`. Pins: 1 VCC, 2 GND, 3 TXD (output, NMEA at 9600 baud), 4 RXD (input), 5 PPS (output).
- `ATGM336H.pretty/` – two footprints. In both, the origin is at pin 1 (VCC). Pads are 1.7 mm with a 1.0 mm drill.
  - `Teyleten_ATGM336H_ModuleUp_1x05_P2.54mm`: the ATGM336H can faces up. **The u.FL jack and backup cell are on the underside, facing your board.** With a standard male header, the gap is only about 2.5 mm, which is tight for a mated u.FL plug. Keep the area under the module clear, or use a female socket to raise it.
  - `Teyleten_ATGM336H_ModuleDown_1x05_P2.54mm`: the board is mounted upside down, so the u.FL jack sits on top and is easy to reach. **The pin order is mirrored**: VCC is at the bottom of the column. The can (2.4 mm tall) fits inside the 2.5 mm header gap.
- `ATGM336H.3dshapes/` – one STEP file per footprint. Each includes the header, so the offset is 0.

## Install
Copy the `ATGM336H_KiCad` folder into your project folder. Then add `ATGM336H.kicad_sym` and `ATGM336H.pretty` as libraries, both with the nickname `ATGM336H`. The 3D paths use `${KIPRJMOD}/ATGM336H_KiCad/...`.

## Electrical notes
- Sellers list the supply as 3.3–5 V; the board has its own LDO. The I/O on TXD/RXD is at 3.3 V.
- Connect TXD to your MCU's RX, and RXD to your MCU's TX.
- The antenna is the included active ceramic patch on a u.FL cable. It isn't part of these models.
