#!/usr/bin/python3
"""Fill zones and run DRC on BLE_EnvSensor.kicad_pcb (needs the .kicad_pro next to it)."""
import os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.abspath(os.path.join(HERE, '..', 'BLE_EnvSensor.kicad_pcb'))
b = pcbnew.LoadBoard(PCB)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
rpt = os.path.join(HERE, '..', 'drc_report.txt')
pcbnew.WriteDRCReport(b, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
print('filled + saved; DRC ->', os.path.abspath(rpt))
