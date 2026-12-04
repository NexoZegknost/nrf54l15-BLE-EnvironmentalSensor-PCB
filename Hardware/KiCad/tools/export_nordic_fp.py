#!/usr/bin/env python3
"""Import the Nordic nRF54L15-QGAA reference layout (Altium PcbDoc) with KiCad's importer,
save it as Hardware/KiCad/tools/nordic_ref.kicad_pcb and copy its footprints into BLE_EnvSensor.pretty."""
import os, sys
import pcbnew
from kc import save
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(REPO, 'Docs/01_nRF54L15/Reference_Layout_QFN52/nRF54L15-QGAA Reference Layout 1_0/'
                         'Altium Designer files/nRF54L15_qgaa_4L_config1.PcbDoc')
LIB = os.path.join(HERE, '..', 'BLE_EnvSensor.pretty')
b = pcbnew.IO_MGR.Load(pcbnew.IO_MGR.ALTIUM_DESIGNER, SRC)
save(b, os.path.join(HERE, 'nordic_ref.kicad_pcb'))
done = set()
for f in b.GetFootprints():
    name = str(f.GetFPID().GetLibItemName())
    if name in done:
        continue
    done.add(name)
    c = f.Duplicate()
    c.SetOrientationDegrees(0)
    c.SetPosition(pcbnew.VECTOR2I(0, 0))
    for p in c.Pads():
        p.SetNetCode(0)
    c.SetReference('REF**')
    c.SetValue(name)
    pcbnew.FootprintSave(LIB, c)
    print('saved footprint', name)
