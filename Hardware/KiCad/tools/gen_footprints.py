#!/usr/bin/env python3
"""Generate project footprints into BLE_EnvSensor.pretty.

Nordic nRF54L15 QFN52 (QGAA): 6x6 mm, pitch 0.4 mm, b 0.20 mm, L 0.35 mm, exposed pad 4.70 mm
(datasheet v1.0, section 10.2.3, table 84). Pins 1-13 left (top->bottom), 14-26 bottom,
27-39 right (bottom->top), 40-52 top, 53 = exposed pad (VSS).
"""
import os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'BLE_EnvSensor.pretty')
os.makedirs(OUT, exist_ok=True)

def f(v):
    return ('%.4f' % v).rstrip('0').rstrip('.')

def qfn52():
    name = 'Nordic_QFN-52-1EP_6x6mm_P0.4mm_EP4.7x4.7mm'
    pitch, n, body = 0.4, 13, 6.0
    pl, pw, pc = 0.80, 0.20, 2.90   # pad length, width, centre distance from origin
    L = [f'(footprint "{name}" (version 20221018) (generator pcbnew) (layer "F.Cu")',
         '  (descr "Nordic nRF54L15-QGAA QFN52 6x6 mm, 0.4 mm pitch, EP 4.7 mm (datasheet v1.0 table 84)")',
         '  (tags "QFN 52 nRF54L15")', '  (attr smd)',
         f'  (fp_text reference "REF**" (at 0 -4.3) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{name}" (at 0 4.3) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
         '  (fp_text user "${REFERENCE}" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    h = body / 2
    for a, b in [((-h, -h), (h, -h)), ((h, -h), (h, h)), ((h, h), (-h, h)), ((-h, h), (-h, -h + 1)), ((-h, -h + 1), (-h + 1, -h))]:
        L.append(f'  (fp_line (start {f(a[0])} {f(a[1])}) (end {f(b[0])} {f(b[1])}) (stroke (width 0.1) (type solid)) (layer "F.Fab"))')
    s, e = h + 0.11, 2.4 + pw / 2 + 0.3
    for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        L.append(f'  (fp_line (start {f(sx*s)} {f(sy*s)}) (end {f(sx*e)} {f(sy*s)}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
        if (sx, sy) != (-1, -1):
            L.append(f'  (fp_line (start {f(sx*s)} {f(sy*s)}) (end {f(sx*s)} {f(sy*e)}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    L.append(f'  (fp_circle (center -3.6 -2.4) (end -3.45 -2.4) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS"))')
    c = 3.75
    L.append(f'  (fp_rect (start {-c} {-c}) (end {c} {c}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))')
    pad = lambda num, x, y, w, hh: L.append(
        f'  (pad "{num}" smd roundrect (at {f(x)} {f(y)}) (size {f(w)} {f(hh)}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25))')
    off = (n - 1) / 2 * pitch
    for i in range(n):
        t = -off + i * pitch
        pad(1 + i, -pc, t, pl, pw)          # left, top -> bottom
        pad(14 + i, t, pc, pw, pl)          # bottom, left -> right
        pad(27 + i, pc, -t, pl, pw)         # right, bottom -> top
        pad(40 + i, -t, -pc, pw, pl)        # top, right -> left
    L.append('  (pad "53" smd rect (at 0 0) (size 4.7 4.7) (layers "F.Cu" "F.Mask") (zone_connect 2))')
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            L.append(f'  (pad "" smd roundrect (at {f(i*1.55)} {f(j*1.55)}) (size 1.25 1.25) (layers "F.Paste") (roundrect_rratio 0.2))')
    for i in (-1.5, -0.5, 0.5, 1.5):
        for j in (-1.5, -0.5, 0.5, 1.5):
            L.append(f'  (pad "53" thru_hole circle (at {f(i*1.1)} {f(j*1.1)}) (size 0.5 0.5) (drill 0.25) (layers "*.Cu") (zone_connect 2))')
    L.append(')')
    open(os.path.join(OUT, name + '.kicad_mod'), 'w').write('\n'.join(L) + '\n')
    print('wrote', name)

def bs_cr2032_8():
    """Lian Xin BS-CR2032-8 SMD holder (LCSC C7498149), from Docs/05_Power_CR2032 drawing.

    Body 15.9 x 24.3 mm; narrow terminal (1.8 mm) at the top edge, wide terminal (2.8 mm) at the bottom,
    body + bottom terminal 25.9 mm long; two locating posts 1 x 3 mm, 7.2 mm apart.
    Polarity (assumed from the drawing): the centre plate under the cell (negative face) runs to the narrow
    top terminal = pad 2 (-); the clip on top of the cell runs to the wide bottom terminal = pad 1 (+).
    VERIFY pad positions and polarity against the LCSC/EasyEDA footprint of C7498149 before ordering.
    """
    name = 'BatteryHolder_LianXin_BS-CR2032-8'
    oy = 12.95                       # drawing y (from top terminal edge) -> footprint y
    Y = lambda v: v - oy
    L = [f'(footprint "{name}" (version 20221018) (generator pcbnew) (layer "F.Cu")',
         '  (descr "CR2032 SMD holder Lian Xin BS-CR2032-8 (LCSC C7498149). Pad 1 = +, pad 2 = -. Verify against vendor footprint.")',
         '  (tags "CR2032 coin cell holder BS-CR2032-8")', '  (attr smd)',
         f'  (fp_text reference "REF**" (at 0 {f(Y(-2.2))}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{name}" (at 0 {f(Y(28.2))}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
         '  (fp_text user "${REFERENCE}" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    w = 15.9 / 2
    L.append(f'  (fp_rect (start {f(-w)} {f(Y(0))}) (end {f(w)} {f(Y(24.3))}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))')
    L.append(f'  (fp_circle (center 0 {f(Y(12.15))}) (end 10 {f(Y(12.15))}) (stroke (width 0.1) (type dash)) (fill none) (layer "F.Fab"))')
    sw = w + 0.15
    for x in (-sw, sw):
        L.append(f'  (fp_line (start {f(x)} {f(Y(3.5))}) (end {f(x)} {f(Y(21.5))}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    L.append(f'  (fp_text user "+" (at 3.5 {f(Y(24.9))}) (layer "F.SilkS") (effects (font (size 1.5 1.5) (thickness 0.2))))')
    L.append(f'  (fp_text user "-" (at 2.8 {f(Y(0.8))}) (layer "F.SilkS") (effects (font (size 1.5 1.5) (thickness 0.2))))')
    c = 10.5  # coin cell (20 mm) overhangs the 15.9 mm holder
    L.append(f'  (fp_rect (start {f(-c)} {f(Y(-1.0))}) (end {f(c)} {f(Y(27.4))}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))')
    L.append(f'  (pad "1" smd roundrect (at 0 {f(Y(25.2))}) (size 3.2 3.4) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.1))')
    L.append(f'  (pad "2" smd roundrect (at 0 {f(Y(0.8))}) (size 2.2 2.6) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.1))')
    for x in (-3.6, 3.6):
        L.append(f'  (pad "" np_thru_hole oval (at {f(x)} {f(Y(6.3))}) (size 1.3 3.3) (drill oval 1.3 3.3) (layers "*.Cu" "*.Mask"))')
    L.append(')')
    open(os.path.join(OUT, name + '.kicad_mod'), 'w').write('\n'.join(L) + '\n')
    print('wrote', name)

bs_cr2032_8()  # nRF54L15 block footprints come from the Nordic layout (export_nordic_fp.py)
