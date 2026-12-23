# Rev1 schematic fixes (2026-12-23)

Originals are in `pre-fix-backup-2026-12-23`. The PCB file was not changed.

## Pin map
| XIAO | Net | | T-SIM | Net |
|---|---|---|---|---|
| D0 | ADC_PH_F | | IO32 | DRV_IN1 |
| D1 | ADC_TDS_F | | IO33 | DRV_IN2 |
| D2 | EN1 (T-SIM power) | | IO23 | DRV_SLEEP |
| D3 | EN2 (pH power) | | IO34 | DRV_FAULT (active low) |
| D4 | EN3 (RS485 probes + TDS power) | | IO39 | CHG_PGOOD (active low) |
| D5 | VBAT_SENSE (VBAT/2) | | IO5 | CHG_STAT (active low) |
| D6 | UART0_TX_RS485 | | IO19 | TSIM_RXD |
| D7 | UART0_RX_RS485 | | IO18 | TSIM_TXD |
| D8 | UART2_TX_TSIM | | IO22 / IO21 | SCL / SDA (IMU at 0x68) |
| D9 | UART2_RX_TSIM | | | |
| D10 | ONEWIRE_TEMP | | | |

## Firmware rules
- EN2 and EN3 must never be high together (pH and TDS interfere).
- Before EN3 goes low, drive D6 low. Before EN1 goes low, set D8 and D9 to high-Z.
- Stop analog readings when VBAT is below 3.5 V.

## Hardware setup
- Remove JP1 before plugging USB into the XIAO. Refit it afterwards.
- T-SIM: no 18650 cell, slide switch off.
- DFR0055: remove both jumpers.
- SEN0680 and SEN0710 both ship as Modbus address 1. Set SEN0710 to 2 (register 0x07D0) while it is the only probe connected, and match the baud rates.

## Parts
| Change | Parts |
|---|---|
| Removed | U6 (second DFR0845), U13 (rocker switch is now off-board, on J2) |
| Changed | L1 = XAL4020-222MEC; R11 = 0.39R 1% 1206, 0.5W or higher |
| New | U15, U16 = TPS22917DBVR; J2 = 691137710002; JP1 = 1x2 header + shunt; JP2 = solder jumper |
| New R | R12, R13, R20, R21 = 100k; R14, R15 = 1M 1%; R16-R19 = 1k; R22 = 10k; R23 = 4.7k |
| New C | C16, C19, C21 = 1uF; C17, C20 = 1nF; C18, C25 = 10uF; C22-C24 = 100nF |
