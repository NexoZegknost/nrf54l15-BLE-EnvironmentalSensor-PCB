#!/usr/bin/python3
"""Build Hardware/KiCad/BLE_EnvSensor.kicad_pcb.

The nRF54L15 block (U1, decoupling, DC/DC, crystals, Nordic RF matching, with its tracks, vias and
keep-outs) is taken unchanged from the Nordic reference layout (tools/nordic_ref.kicad_pcb, made by
export_nordic_fp.py), rotated 90 degrees and moved into a 25 x 35 mm board. Everything else is placed
and routed here. Needs: KiCad 7+ pcbnew Python module, the schematic netlist (tools/netlist.net).
"""
import math, os, sys
import pcbnew
from kc import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse, find, first

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'BLE_EnvSensor.kicad_pcb')
STOCK = os.environ.get('KICAD_FP_DIR', '/usr/share/kicad/footprints')
PLIB = os.path.join(HERE, '..', 'BLE_EnvSensor.pretty')

# ------------------------------------------------------------ geometry
X0, Y0, W, H = 100.0, 100.0, 25.0, 35.0           # board outline
NC = (112.5, 118.5)                                # new centre of the Nordic block
OC = (148.5, 105.0)                                # centre of the Nordic reference board
CLR = (118.5, 100.0, 125.0, 106.5)                 # antenna ground clearance (Johanson eval: 6.5 x 6.5)

def tr(x, y):
    """Nordic coordinates -> board coordinates (rotate 90 deg CCW, move)."""
    dx, dy = x - OC[0], y - OC[1]
    return (NC[0] + dy, NC[1] - dx)

# ------------------------------------------------------------ netlist
NET = parse(open(os.path.join(HERE, 'netlist.net')).read())
pinnet = {}
for n in find(first(NET, 'nets'), 'net'):
    name = first(n, 'name')[1]
    for x in find(n, 'node'):
        pinnet[(first(x, 'ref')[1], first(x, 'pin')[1])] = name
comps = {}
for c in find(first(NET, 'components'), 'comp'):
    comps[first(c, 'ref')[1]] = (first(c, 'value')[1], first(c, 'footprint')[1])

OLD2NEW = {'DCC': '/MCU_RF/DCC', 'DECD': '/MCU_RF/DECD', 'DECA': '/MCU_RF/DECA', 'XC1': '/MCU_RF/XC1',
           'XC2': '/MCU_RF/XC2', 'P1.00/XL1': '/MCU_RF/XL1', 'P1.01/XL2': '/MCU_RF/XL2', 'VDD:nRF': 'VDD',
           'GND': 'GND', 'NetL2_1': '/MCU_RF/ANT', 'NetC6_2': '/MCU_RF/RF_N1', 'NetC9_2': '/MCU_RF/RF_N2',
           'RF': '/MCU_RF/RF_50R', 'P2.07': 'SWO', 'SWDIO': 'SWDIO', 'SWDCLK': 'SWDCLK', 'NRESET': 'NRESET',
           'P1.10': 'LED', 'P1.11/AIN4': 'I2C_SCL', 'P1.12/AIN5': 'I2C_SDA'}

b = load(os.path.join(HERE, 'nordic_ref.kicad_pcb'))
nets = {}
def net(name):
    if name not in nets:
        ni = b.FindNet(name)
        if ni is None:
            ni = pcbnew.NETINFO_ITEM(b, name)
            b.Add(ni)
        nets[name] = ni
    return nets[name]

# ------------------------------------------------------------ clean the reference board
_trash = []   # keep removed items alive: freeing them from Python crashes pcbnew 7
def remove(it):
    b.Remove(it); _trash.append(it)
for d in list(b.GetDrawings()):
    remove(d)
for z in list(b.Zones()):
    bb = z.GetBoundingBox()
    thin_edge = z.GetIsRuleArea() and (bb.GetWidth() < mm(0.3) or bb.GetHeight() < mm(0.3)) and \
        max(bb.GetWidth(), bb.GetHeight()) > mm(10)
    if thin_edge:
        remove(z)
for t in list(b.GetTracks()):
    if t.GetNetname() not in OLD2NEW:
        remove(t)
# rename nets of what is left
for t in b.GetTracks():
    t.SetNet(net(OLD2NEW[t.GetNetname()]))
for z in b.Zones():
    if not z.GetIsRuleArea():
        z.SetNet(net(OLD2NEW[z.GetNetname()]))

# move everything: rotate +90 about the old centre, then translate
rot = pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T)
c = V(*OC)
d = V(NC[0] - OC[0], NC[1] - OC[1])
items = list(b.GetFootprints()) + list(b.GetTracks()) + list(b.Zones())
for it in items:
    it.Rotate(c, rot)
    it.Move(d)

# footprints of the block: library link + pad nets from our netlist
for f in b.GetFootprints():
    ref = f.GetReference()
    f.SetFPID(pcbnew.LIB_ID('BLE_EnvSensor', str(f.GetFPID().GetLibItemName())))
    f.SetValue(comps[ref][0])
    for p in f.Pads():
        n = pinnet.get((ref, p.GetNumber()))
        if n and not n.startswith('unconnected-'):
            p.SetNet(net(n))
        else:
            p.SetNetCode(0)

# swap every Nordic footprint for the library copy (identical geometry) so the board matches the library
for f in list(b.GetFootprints()):
    name = str(f.GetFPID().GetLibItemName())
    n = pcbnew.FootprintLoad(PLIB, name)
    n.SetFPID(pcbnew.LIB_ID('BLE_EnvSensor', name))
    n.SetReference(f.GetReference()); n.SetValue(f.GetValue())
    n.SetOrientation(f.GetOrientation()); n.SetPosition(f.GetPosition())
    nets_by_pad = {p.GetNumber(): p.GetNet() for p in f.Pads()}
    for p in n.Pads():
        if p.GetNumber() in nets_by_pad:
            p.SetNet(nets_by_pad[p.GetNumber()])
    remove(f); b.Add(n)

# layer names back to KiCad defaults
for lid, nm in [(pcbnew.F_Cu, 'F.Cu'), (pcbnew.In1_Cu, 'In1.Cu'), (pcbnew.In2_Cu, 'In2.Cu'), (pcbnew.B_Cu, 'B.Cu')]:
    b.SetLayerName(lid, nm)

# trim the old VDD feed that ran to the edge of the Nordic module
for t in list(b.GetTracks()):
    if t.GetNetname() == 'VDD' and t.GetClass() == 'PCB_TRACK' and max(t.GetStart().y, t.GetEnd().y) > mm(125.3):
        remove(t)

def report():
    for n in ['SWDIO', 'SWDCLK', 'NRESET', 'SWO', 'LED', 'I2C_SCL', 'I2C_SDA', 'VDD', '/MCU_RF/RF_50R']:
        pts = []
        for t in b.GetTracks():
            if t.GetNetname() == n and t.GetClass() == 'PCB_TRACK':
                pts += [xy(t.GetStart()), xy(t.GetEnd())]
        print(n, sorted(set((round(x, 3), round(y, 3)) for x, y in pts))[:12])

if 'report' in sys.argv:
    report(); sys.exit(0)

# ------------------------------------------------------------ board setup
ds = b.GetDesignSettings()
ds.m_CopperEdgeClearance = mm(0.3)
ds.m_MinClearance = mm(0.1)
ds.m_TrackMinWidth = mm(0.1)
ds.m_ViasMinSize = mm(0.4)
ds.m_MinThroughDrill = mm(0.2)
ds.m_HoleClearance = mm(0.2)
ds.m_HoleToHoleMin = mm(0.25)
ds.SetBoardThickness(mm(1.6))
dnc = ds.m_NetSettings.m_DefaultNetClass
dnc.SetClearance(mm(0.15)); dnc.SetTrackWidth(mm(0.15)); dnc.SetViaDiameter(mm(0.45)); dnc.SetViaDrill(mm(0.2))

def seg(layer, a, c, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
    s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(mm(w)); b.Add(s); return s

def arc(layer, a, m, c, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(layer)
    s.SetArcGeometry(V(*a), V(*m), V(*c)); s.SetWidth(mm(w)); b.Add(s); return s

# outline with R1 corners
R = 1.0; x1, y1, x2, y2 = X0, Y0, X0 + W, Y0 + H
k = R * (1 - math.sqrt(0.5))
E = pcbnew.Edge_Cuts
seg(E, (x1 + R, y1), (x2 - R, y1)); seg(E, (x2, y1 + R), (x2, y2 - R))
seg(E, (x2 - R, y2), (x1 + R, y2)); seg(E, (x1, y2 - R), (x1, y1 + R))
arc(E, (x2 - R, y1), (x2 - k, y1 + k), (x2, y1 + R)); arc(E, (x2, y2 - R), (x2 - k, y2 - k), (x2 - R, y2))
arc(E, (x1 + R, y2), (x1 + k, y2 - k), (x1, y2 - R)); arc(E, (x1, y1 + R), (x1 + k, y1 + k), (x1 + R, y1))

# ------------------------------------------------------------ zones: reuse the Nordic GND pours, grown to the board
def rect_outline(z, a, c):
    o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
    for p in [(a[0], a[1]), (c[0], a[1]), (c[0], c[1]), (a[0], c[1])]:
        o.Append(mm(p[0]), mm(p[1]))

for z in b.Zones():
    if z.GetIsRuleArea() or z.GetNetname() not in ('GND',):
        continue
    bb = z.GetBoundingBox()
    if bb.GetWidth() < mm(10):
        continue
    rect_outline(z, (X0, Y0), (X0 + W, Y0 + H))
    z.SetLocalClearance(mm(0.15))
    if z.GetFirstLayer() == pcbnew.In2_Cu:
        z.SetNet(net('VDD'))          # In2 becomes the VDD plane
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)

def keepout(a, c, layers, pours=True, tracks=False, vias=True, pads=False, fps=False):
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    for l in layers: ls.AddLayer(l)
    z.SetLayerSet(ls)
    z.SetDoNotAllowCopperPour(pours); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias)
    z.SetDoNotAllowPads(pads); z.SetDoNotAllowFootprints(fps)
    rect_outline(z, a, c)
    b.Add(z); return z

CU4 = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
keepout((CLR[0], CLR[1] - 1), (CLR[2] + 1, CLR[3]), CU4)        # antenna ground clearance, all layers

# ------------------------------------------------------------ footprints
def add_fp(ref, lib, name, x, y, r=0, bottom=False):
    libdir = PLIB if lib == 'BLE_EnvSensor' else os.path.join(STOCK, lib + '.pretty')
    f = pcbnew.FootprintLoad(libdir, name)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetReference(ref); f.SetValue(comps[ref][0])
    b.Add(f)
    if bottom:
        f.Flip(f.GetPosition(), True)
    f.SetOrientationDegrees(r)
    f.SetPosition(V(x, y))
    for p in f.Pads():
        n = pinnet.get((ref, p.GetNumber()))
        if n and not n.startswith('unconnected-'):
            p.SetNet(net(n))
    return f

def pad(ref, num):
    f = b.FindFootprintByReference(ref)
    return xy([p for p in f.Pads() if p.GetNumber() == num][0].GetPosition())

def fpname(ref):
    lib, name = comps[ref][1].split(':')
    return lib, name

PLACE = {
    'ANT1': (122.5, 103.0, 90), 'L21': (122.5, 107.3, 90), 'C20': (122.5, 109.25, 90), 'L20': (121.05, 108.28, 180),
    'J1': (122.3, 115.6, 90),
    'U2': (103.3, 116.295, 270), 'C22': (102.275, 113.9, 90), 'C23': (101.2, 117.0, 270),
    'R1': (105.0, 118.75, 90), 'R2': (105.0, 120.9, 90), 'R3': (104.3, 111.5, 180), 'D1': (102.4, 111.5, 0),
}
for ref, (x, y, r) in PLACE.items():
    add_fp(ref, *fpname(ref), x, y, r)
J1 = b.FindFootprintByReference('J1'); J1.Reference().SetPosition(V(122.3, 119.6)); J1.Reference().SetTextAngleDegrees(0)
BT1 = add_fp('BT1', *fpname('BT1'), 112.5, 121.1, 0, bottom=True)

# ------------------------------------------------------------ routing helpers
def track(netname, pts, w=0.15, layer=pcbnew.F_Cu):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(w))
        t.SetLayer(layer); t.SetNet(net(netname)); b.Add(t)

def via(netname, x, y, d=0.45, drill=0.2):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(d)); v.SetDrill(mm(drill))
    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(net(netname)); b.Add(v); return v

def free_for_via(x, y, d=0.45, gap=0.2):
    """True when a via at (x, y) keeps `gap` to every pad, track, via and hole of another net."""
    r = d / 2 + gap
    if not (X0 + 0.3 + d / 2 <= x <= X0 + W - 0.3 - d / 2 and Y0 + 0.3 + d / 2 <= y <= Y0 + H - 0.3 - d / 2):
        return False
    if CLR[0] - 0.3 <= x <= CLR[2] and y <= CLR[3] + 0.3:
        return False
    p = V(x, y)
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            if math.dist(xy(t.GetPosition()), (x, y)) < r + t.GetWidth() / MM / 2:
                return False
            continue
        if t.GetNetname() == 'GND':
            continue
        elif t.HitTest(p, mm(r + t.GetWidth() / MM / 2) - t.GetWidth() // 2):
            return False
    for f in b.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() == 'GND' and pd.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                continue
            bb = pd.GetBoundingBox()
            cx = min(max(x, bb.GetLeft() / MM), bb.GetRight() / MM)
            cy = min(max(y, bb.GetTop() / MM), bb.GetBottom() / MM)
            if math.dist((cx, cy), (x, y)) < r:
                return False
    return True

# ------------------------------------------------------------ routing
F, B_ = pcbnew.F_Cu, pcbnew.B_Cu
RFW = 0.12                                   # CPWG W 0.12 / G 0.15 (Calc/CPWG_50ohm.md)
# RF: Nordic matching output -> C20 / L20 / L21 tee -> antenna feed
rf0 = (113.089, 111.656)
track('/MCU_RF/RF_50R', [rf0, (113.089, 111.1), (113.389, 110.8), (121.9, 110.8), (122.5, 110.2), pad('C20', '1')], RFW)
track('/MCU_RF/ANT_MATCH', [pad('L21', '1'), pad('C20', '2')], 0.2)
track('/MCU_RF/ANT_MATCH', [pad('L20', '1'), (122.5, 108.28)], 0.2)
track('Net-(ANT1-FEED)', [pad('L21', '2'), pad('ANT1', '1')], 0.25)
via('GND', 119.85, 108.28)
track('GND', [pad('L20', '2'), (119.85, 108.28)], 0.25)

# SWD to Tag-Connect J1
track('SWDCLK', [(118.703, 115.622), (119.0, 115.6), pad('J1', '4')])
track('SWDIO', [(118.703, 115.923), (119.4, 115.923), (120.347, 116.87), pad('J1', '2')])
track('NRESET', [(118.703, 114.117), (119.4, 114.117), (119.4, 112.7), (119.9, 112.2), (124.25, 112.2), (124.25, 115.1),
                 (123.75, 115.6), pad('J1', '3')])
track('SWO', [(118.703, 119.799), (119.3, 119.799)])
via('SWO', 119.3, 119.799); via('SWO', 120.75, 114.33)
track('SWO', [(119.3, 119.799), (120.1, 119.0), (120.1, 114.98), (120.75, 114.33)], layer=B_)
track('SWO', [(120.75, 114.33), pad('J1', '6')])
via('VDD', 123.95, 117.5)
track('VDD', [pad('J1', '1'), (123.3, 117.5), (123.95, 117.5)])

# BME280 (U2) on I2C, pull-ups, decoupling
track('I2C_SCL', [(106.331, 117.266), pad('U2', '4')])
track('I2C_SCL', [(105.0, 117.27), pad('R1', '2')])
track('I2C_SDA', [(106.331, 117.574), (106.0, 117.574), (105.7, 117.874), (105.7, 118.15)])
via('I2C_SDA', 105.7, 118.15); via('I2C_SDA', 105.2, 116.6)
track('I2C_SDA', [(105.7, 118.15), (105.2, 117.65), (105.2, 116.6)], layer=B_)
track('I2C_SDA', [(105.2, 116.6), (104.95, 116.62), pad('U2', '3')])
track('I2C_SDA', [(105.7, 118.15), (105.7, 119.72), pad('R2', '2')])
via('VDD', 104.25, 119.26); track('VDD', [pad('R1', '1'), (104.25, 119.26)])
via('VDD', 105.0, 122.1); track('VDD', [pad('R2', '1'), (105.0, 122.1)])
via('VDD', 105.1, 115.75); track('VDD', [pad('U2', '2'), (104.8, 115.97), (105.1, 115.75)])
via('GND', 104.95, 114.85); track('GND', [pad('U2', '1'), (104.6, 115.32), (104.95, 114.85)])
track('VDD', [pad('U2', '8'), pad('C22', '1')], 0.2)
via('VDD', 101.4, 114.38); track('VDD', [pad('C22', '1'), (101.4, 114.38)], 0.2)
via('GND', 102.275, 112.75); track('GND', [pad('C22', '2'), (102.275, 112.75)], 0.2)
track('VDD', [pad('U2', '6'), (101.6, 116.62), pad('C23', '1')], 0.2)
via('VDD', 100.6, 116.0); track('VDD', [pad('C23', '1'), (100.75, 116.15), (100.6, 116.0)], 0.2)
via('GND', 101.45, 115.65); track('GND', [pad('U2', '7'), (101.75, 115.97), (101.45, 115.65)], 0.2)
track('GND', [pad('U2', '5'), (101.6, 117.27), pad('C23', '2')], 0.2)
via('GND', 101.2, 118.3); track('GND', [pad('C23', '2'), (101.2, 118.3)], 0.2)

# status LED
track('LED', [(106.331, 116.957), (106.1, 116.957), (105.85, 116.707), (105.85, 112.0), (105.35, 111.5), pad('R3', '1')])
track('Net-(D1-A)', [pad('R3', '2'), pad('D1', '2')])
via('GND', 101.3, 110.8); track('GND', [pad('D1', '1'), (101.3, 110.8)])

# CR2032 (+) on the bottom -> VDD plane (In2)
for y in (108.0, 109.15, 110.3):
    via('VDD', 110.2, y)
    track('VDD', [(110.2, y), (110.9, y)], 0.4, layer=B_)


# GND pads that the top pour cannot reach (boxed in by neighbouring nets): tie them down with a via
def gnd_tie(ref, num):
    px, py = pad(ref, num)
    for r in (0.75, 0.85, 1.0, 1.15):          # via fully outside the pad
        for k in range(16):
            a = k * math.pi / 8
            x, y = round(px + r * math.cos(a), 3), round(py + r * math.sin(a), 3)
            if free_for_via(x, y, gap=0.25):
                via('GND', x, y); track('GND', [(px, py), (x, y)], 0.15)
                return (x, y)
    raise SystemExit('no via spot for %s.%s' % (ref, num))
track('GND', [pad('C5', '1'), (112.067, 114.658)], 0.2)   # existing Nordic GND via above C5
for rn in (('J1', '5'),):
    print('gnd tie', rn, gnd_tie(*rn))

# ------------------------------------------------------------ GND stitching
stitch = []
def stitch_via(x, y):
    if free_for_via(x, y):
        stitch.append(via('GND', x, y))
# along both sides of the RF line
for i in range(12):
    x = 114.0 + i * 0.75
    for y in (110.2, 111.4):
        stitch_via(x, y)
for y in (108.9, 109.7, 110.4):
    stitch_via(121.6, y)
    stitch_via(123.4, y)
# around the antenna clearance edge
for x in (117.9, 118.9, 119.9, 120.9, 124.0):
    stitch_via(x, 107.1)
stitch_via(117.9, 106.0); stitch_via(117.9, 105.0); stitch_via(117.9, 104.0); stitch_via(117.9, 103.0)
stitch_via(117.9, 102.0); stitch_via(117.9, 101.0)
# board perimeter
step = 1.5
for i in range(int(W / step) + 1):
    x = X0 + 0.9 + i * step
    stitch_via(x, Y0 + 0.9); stitch_via(x, Y0 + H - 0.9)
for i in range(int(H / step) + 1):
    y = Y0 + 0.9 + i * step
    stitch_via(X0 + 0.9, y); stitch_via(X0 + W - 0.9, y)
print('stitching vias', len(stitch))

# ------------------------------------------------------------ reference designators on the silkscreen
# One size for every ref; each one goes to the nearest spot next to its part that clears all pads, courtyards,
# other refs and the board edge. Refs that find no spot (dense Nordic block) are hidden on the silkscreen;
# every footprint keeps a ${REFERENCE} on its fab layer for the assembly drawing.
SILK_H, SILK_T = 0.7, 0.12
def bbox_mm(box, grow=0.0):
    return (box.GetLeft() / MM - grow, box.GetTop() / MM - grow, box.GetRight() / MM + grow, box.GetBottom() / MM + grow)
def hits(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
side_obst = {True: [], False: []}            # bottom? -> obstacle boxes
for f in b.GetFootprints():
    bot = f.IsFlipped()
    for pd in f.Pads():
        side_obst[bot].append(bbox_mm(pd.GetBoundingBox(), 0.15))
        if pd.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
            side_obst[not bot].append(bbox_mm(pd.GetBoundingBox(), 0.15))
    cy = f.GetCourtyard(pcbnew.B_CrtYd if bot else pcbnew.F_CrtYd)
    if cy.OutlineCount():
        side_obst[bot].append(bbox_mm(cy.BBox()) + (f.GetReference(),))
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':                # silk on top of a via hole is unreadable
        for s_ in (True, False):
            side_obst[s_].append(bbox_mm(t.GetBoundingBox(), 0.15))
# silk outlines of the parts (already trimmed in the library by clean_lib_silk.py) and mask openings
silk_layers = (pcbnew.F_SilkS, pcbnew.B_SilkS)
crt = {}
for f in b.GetFootprints():
    c_ = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    crt[f.GetReference()] = bbox_mm(c_.BBox()) if c_.OutlineCount() else None
pad_boxes = {True: [], False: []}
for f in b.GetFootprints():
    for pd in f.Pads():
        for s_ in (True, False):
            if pd.IsOnLayer(pcbnew.B_Mask if s_ else pcbnew.F_Mask):
                pad_boxes[s_].append(bbox_mm(pd.GetBoundingBox(), 0.15))
via_boxes = [bbox_mm(t.GetBoundingBox(), 0.15) for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
for f in b.GetFootprints():                  # what is left is an obstacle for the reference texts
    for g in f.GraphicalItems():
        if not isinstance(g, pcbnew.FP_TEXT) and g.GetLayer() in silk_layers:
            side_obst[g.GetLayer() == pcbnew.B_SilkS].append(bbox_mm(g.GetBoundingBox(), 0.1))
for s_ in (True, False):
    side_obst[s_] += pad_boxes[s_]
placed = []
order = list(b.GetFootprints())
def fp_area(f):
    c_ = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    bb = c_.BBox() if c_.OutlineCount() else f.GetBoundingBox(False, False)
    return bb.GetWidth() * bb.GetHeight()
order.sort(key=lambda f: (-fp_area(f), f.GetReference()))      # big parts pick their spot first
for f in order:
    bot = f.IsFlipped()
    r = f.Reference()
    r.SetTextSize(V(SILK_H, SILK_H)); r.SetTextThickness(mm(SILK_T)); r.SetKeepUpright(True); r.SetVisible(True)
    r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    r.SetMirrored(bot); r.SetLayer(pcbnew.B_SilkS if bot else pcbnew.F_SilkS)
    cy = f.GetCourtyard(pcbnew.B_CrtYd if bot else pcbnew.F_CrtYd)
    body = bbox_mm(cy.BBox()) if cy.OutlineCount() else bbox_mm(f.GetBoundingBox(False, False))
    cx, cyy = (body[0] + body[2]) / 2, (body[1] + body[3]) / 2
    best = None
    for ang in (0, 90):
        r.SetTextAngleDegrees(ang)
        r.SetPosition(V(0, 0)); tb = bbox_mm(r.GetBoundingBox()); tw, th = tb[2] - tb[0], tb[3] - tb[1]
        cands = []
        if (body[2] - body[0]) * (body[3] - body[1]) > 20:     # big part: the ref may sit on its own body
            cands += [(cx + i * 0.5, cyy + j * 0.5) for i in range(-6, 7) for j in range(-6, 7)]
        for k in range(-12, 13):
            d = k * 0.25
            cands += [((body[0] + body[2]) / 2 + d, body[1] - 0.2 - th / 2), ((body[0] + body[2]) / 2 + d, body[3] + 0.2 + th / 2),
                      (body[0] - 0.2 - tw / 2, (body[1] + body[3]) / 2 + d), (body[2] + 0.2 + tw / 2, (body[1] + body[3]) / 2 + d)]
        for (x, y) in cands:
            box = (x - tw / 2, y - th / 2, x + tw / 2, y + th / 2)
            if not (X0 + 0.4 <= box[0] and box[2] <= X0 + W - 0.4 and Y0 + 0.4 <= box[1] and box[3] <= Y0 + H - 0.4):
                continue
            if any(hits(box, o) for o in side_obst[bot] if o[4:] != (f.GetReference(),)) or any(hits(box, o) for o in placed if o[4] == bot):
                continue
            cost = math.dist((x, y), (cx, cyy)) + (0.3 if ang else 0)
            if best is None or cost < best[0]:
                best = (cost, ang, x, y, box)
    if best is None or best[0] > 2.0 + max(body[2] - body[0], body[3] - body[1]) / 2:   # farther reads as another part's ref
        r.SetVisible(False); print('silk ref hidden', f.GetReference()); continue
    _, ang, x, y, box = best
    r.SetTextAngleDegrees(ang); r.SetPosition(V(x, y))
    placed.append(box + (bot,))

# ------------------------------------------------------------ silkscreen
def text(s, x, y, size=0.8, layer=pcbnew.F_SilkS, mirror=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
    t.SetTextSize(V(size, size)); t.SetTextThickness(mm(size * 0.15)); t.SetMirrored(mirror); b.Add(t)
text('BLE EnvSensor', 108.0, 131.4, 0.8)
text('nRF54L15 + BME280', 108.3, 132.6, 0.6)
text('rev A  2026-12', 112.5, 101.0, 0.6, pcbnew.B_SilkS, True)
text('CR2032', 112.5, 129.5, 1.0, pcbnew.B_SilkS, True)

# ------------------------------------------------------------ link footprints to schematic symbols
# (path = sheet UUID / symbol UUID), so Update PCB from Schematic (F8) matches them instead of adding new ones
for c in find(first(NET, 'components'), 'comp'):
    ref = first(c, 'ref')[1]
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        print('MISSING footprint', ref); continue
    sheet = first(first(c, 'sheetpath'), 'tstamps')[1]
    fp.SetPath(pcbnew.KIID_PATH(sheet + first(c, 'tstamps')[1]))
    for p in find(c, 'property'):
        if first(p, 'name')[1] in ('Sheetname', 'Sheetfile'):
            fp.SetProperty(first(p, 'name')[1], first(p, 'value')[1])
    fp.SetValue(first(c, 'value')[1])
    want = first(c, 'footprint')[1]
    if fp.GetFPIDAsString() != want:
        print('FPID differs', ref, fp.GetFPIDAsString(), '->', want)
        fp.SetFPID(pcbnew.LIB_ID(*want.split(':', 1)))

# ------------------------------------------------------------ fill, DRC, save
save(b, OUT)
print('saved', os.path.abspath(OUT))
print('next: python3 finish_pcb.py  (fills zones, runs DRC)')

if 'pads' in sys.argv:
    for ref in list(PLACE) + ['BT1']:
        f = b.FindFootprintByReference(ref)
        print(ref, [(p.GetNumber(), tuple(round(v, 3) for v in xy(p.GetPosition())), p.GetNetname()) for p in f.Pads()])
    sys.exit(0)
