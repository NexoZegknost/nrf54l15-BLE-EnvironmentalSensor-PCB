# nRF54L15 BLE Environmental Sensor – PCB

Class project: schematic and 4-layer PCB layout (Altium Designer) for a coin-cell powered
Bluetooth LE environmental sensor module.

## Key parts

| Function | Part |
|---|---|
| BLE SoC | Nordic nRF54L15-QGAA (QFN52, 6 × 6 mm), DC/DC enabled (Nordic config 1) |
| Sensor | Bosch BME280 (temperature / humidity / pressure), I²C @ 0x76 on P1.11 (SCL) / P1.12 (SDA) |
| Antenna | Johanson 2450AT18A100 chip antenna, 50 Ω CPWG feed |
| Crystals | 32 MHz Kyocera CX2016DB32000D0FLJCC (8 pF), 32.768 kHz TXC 9HT11-32.768KDZC-T (9 pF) |
| Power | CR2032 coin cell (BS-CR2032-8 holder), no external regulator |
| Debug | Tag-Connect TC2030-NL footprint (SWD) |
| PCB | JLCPCB 4-layer 1.6 mm, JLC04161H-1080 stack-up (TOP / GND / PWR / BOTTOM), 25 × 35 mm |

## Repository layout

```
Calc/       Hand calculations (50 Ω CPWG, battery life, ...)
Design/     Pin assignment, BOM draft, design decisions, layout checklist
Docs/       Datasheets, Nordic reference layout, JLCPCB stack-up
            Docs/Knowledge/: project knowledge base (Vietnamese), start here
Hardware/   Altium project (schematic, PCB, libraries)
Output/     Gerber, drill, BOM, pick & place, ERC/DRC reports
Report/     Project report
Slides/     Presentation slides
```

Missing datasheets can be fetched with `Docs/download_datasheets.ps1` (Windows PowerShell).

## Status

- [x] Component selection and pin assignment
- [ ] 50 Ω CPWG dimensions
- [ ] Schematic
- [ ] PCB layout
- [ ] Manufacturing outputs
- [ ] Report and slides

Deadline: 12 Dec 2026.
