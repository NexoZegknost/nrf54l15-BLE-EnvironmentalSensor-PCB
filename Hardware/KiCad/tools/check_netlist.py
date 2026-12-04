#!/usr/bin/env python3
"""Pin numbers of 2-pin parts in the Nordic block follow the Nordic layout pads (e.g. C1 pad 1 = GND).

Check an exported KiCad netlist against the intended connections (SCHEMATIC_WIRING.md section 4).

Usage: kicad-cli sch export netlist -o out.net BLE_EnvSensor.kicad_sch && python3 check_netlist.py out.net
"""
import sys
from sexpr import parse, find, first

EXPECTED = {
    'VDD': 'U1.11 U1.23 U1.39 U1.51 U1.52 C3.2 C4.1 C7.1 C8.1 C10.1 U2.2 U2.6 U2.8 C22.1 C23.1 R1.1 R2.1 BT1.1 J1.1',
    'GND': 'U1.48 U1.53 U1.35 C1.1 C3.1 C4.2 C5.1 C6.1 C7.2 C8.2 C9.1 C10.2 C11.1 C12.1 L20.2 U2.1 U2.5 U2.7 '
           'C22.2 C23.2 D1.1 BT1.2 J1.5 X2.2 X2.4',
    'DCC': 'U1.50 L1.1', 'DECD': 'U1.49 L1.2 C1.2 FB1.1', 'DECA': 'U1.47 U1.36 FB1.2 C12.2 C5.2',
    'XC1': 'U1.37 X2.1', 'XC2': 'U1.38 X2.3', 'XL1': 'U1.1 X1.2', 'XL2': 'U1.2 X1.1',
    'ANT': 'U1.34 L2.1', 'RF_N1': 'L2.2 C6.2 L3.1', 'RF_N2': 'L3.2 C9.2 L4.1', 'RF_50R': 'L4.2 C11.2 C20.1',
    'ANT_MATCH': 'C20.2 L20.1 L21.1', 'ANT_FEED': 'L21.2 ANT1.1',
    'I2C_SCL': 'U1.42 U2.4 R1.2', 'I2C_SDA': 'U1.43 U2.3 R2.2', 'LED': 'U1.41 R3.1', 'LED_A': 'R3.2 D1.2',
    'SWDIO': 'U1.27 J1.2', 'SWDCLK': 'U1.28 J1.4', 'NRESET': 'U1.33 J1.3', 'SWO': 'U1.19 J1.6',
}

net = parse(open(sys.argv[1]).read())
got = []
for n in find(first(net, 'nets'), 'net'):
    nodes = frozenset(f"{first(x, 'ref')[1]}.{first(x, 'pin')[1]}" for x in find(n, 'node'))
    got.append((first(n, 'name')[1], nodes))
gotsets = {nodes: name for name, nodes in got}
ok = True
for name, spec in EXPECTED.items():
    want = frozenset(spec.split())
    if want in gotsets:
        continue
    ok = False
    best = max(got, key=lambda t: len(t[1] & want))
    print(f'MISMATCH {name}: closest net {best[0]} missing={sorted(want - best[1])} extra={sorted(best[1] - want)}')
expected_nodes = set().union(*[set(v.split()) for v in EXPECTED.values()])
for name, nodes in got:
    if not nodes <= expected_nodes and not name.startswith('unconnected-'):
        print(f'UNEXPECTED net {name}: {sorted(nodes)}'); ok = False
comps = find(first(net, 'components'), 'comp')
print(f'{len(comps)} components, {len(got)} nets checked against {len(EXPECTED)} expected nets')
print('NETLIST OK' if ok else 'NETLIST HAS ERRORS')
sys.exit(0 if ok else 1)
