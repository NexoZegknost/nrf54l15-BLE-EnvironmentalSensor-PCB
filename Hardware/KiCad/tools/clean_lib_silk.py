#!/usr/bin/python3
"""Tidy the footprints imported from the Nordic reference layout (BLE_EnvSensor.pretty), in place.

- Reference text: 0.7 mm, centred, on the silkscreen (build_pcb.py places it on the board).
- The Altium "${REFERENCE}" copy on a mechanical layer moves to F.Fab (assembly drawing), 0.3 mm.
- Silkscreen segments that come closer than 0.15 mm to a pad's solder-mask opening are removed
  (the fab would clip them anyway, and in the 0201 block they read as clutter).
Safe to run more than once.
"""
import os
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', 'BLE_EnvSensor.pretty')
NORDIC = ['QFN53P40_600x600x90L35x20T470N', 'CAPC0603X03L_C', 'INDC0603X03L_C', 'CAPC1005X04L', 'INDC1608X06L',
          'BT-XTAL_2016', 'XTAL_2012']
MM = 1e6
CLR = 0.15

def box(bb, grow=0.0):
    return (bb.GetLeft() / MM - grow, bb.GetTop() / MM - grow, bb.GetRight() / MM + grow, bb.GetBottom() / MM + grow)

def hits(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]

def clean(fp):
    keep = []
    r = fp.Reference()
    r.SetLayer(pcbnew.F_SilkS); r.SetTextSize(pcbnew.VECTOR2I(int(0.7 * MM), int(0.7 * MM)))
    r.SetTextThickness(int(0.12 * MM)); r.SetKeepUpright(True); r.SetPos0(pcbnew.VECTOR2I(0, 0))
    r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    pads = [box(p.GetBoundingBox(), CLR) for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Mask)]
    has_fab_ref = False
    for g in list(fp.GraphicalItems()):
        if isinstance(g, pcbnew.FP_TEXT):
            if g.GetText() == '${REFERENCE}':
                if has_fab_ref:
                    fp.Remove(g); keep.append(g); continue
                has_fab_ref = True
                g.SetLayer(pcbnew.F_Fab); g.SetTextSize(pcbnew.VECTOR2I(int(0.3 * MM), int(0.3 * MM)))
                g.SetTextThickness(int(0.05 * MM)); g.SetPos0(pcbnew.VECTOR2I(0, 0)); g.SetTextAngleDegrees(0)
                g.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); g.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
            continue
        if g.GetLayer() == pcbnew.F_SilkS and any(hits(box(g.GetBoundingBox()), p) for p in pads):
            fp.Remove(g); keep.append(g)
    return keep

trash = []
for name in NORDIC:
    fp = pcbnew.FootprintLoad(LIB, name)
    trash += clean(fp)
    pcbnew.FootprintSave(LIB, fp)
    print(name, 'silk items left', sum(1 for g in fp.GraphicalItems()
                                       if not isinstance(g, pcbnew.FP_TEXT) and g.GetLayer() == pcbnew.F_SilkS))
