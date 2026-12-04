#!/usr/bin/env python3
"""Generate the BLE_EnvSensor KiCad schematic (KiCad 7 file format, opens in KiCad 7/8/9).

Usage: python3 gen_schematic.py [KICAD_SYMBOL_DIR]
Re-running overwrites the .kicad_sch files and the project symbol library.
Wiring follows Hardware/SCHEMATIC_WIRING.md.
"""
import copy, math, os, sys, uuid
from sexpr import Sym as S, parse, dump, find, first

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SYMDIR = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/kicad/symbols'
PROJECT = 'BLE_EnvSensor'
NS = uuid.UUID('6a1f0c52-54a1-4b15-9e2a-000000000000')
_ctr = {}

def uid(tag):
    n = _ctr.get(tag, 0); _ctr[tag] = n + 1
    return str(uuid.uuid5(NS, f'{tag}#{n}'))

FONT = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
def eff(*extra):
    e = copy.deepcopy(FONT)
    for x in extra:
        e.append(x)
    return e
HIDE = S('hide')

def g(v):  # snap to 0.01 to avoid float noise
    return round(v, 2)

# ---------------------------------------------------------------- libraries
_libs = {}
def libfile(nick):
    if nick not in _libs:
        _libs[nick] = parse(open(os.path.join(SYMDIR, nick + '.kicad_sym')).read())
    return _libs[nick]

def lib_symbol(nick, name):
    lib = libfile(nick)
    node = next(s for s in find(lib, 'symbol') if s[1] == name)
    node = copy.deepcopy(node)
    ext = first(node, 'extends')
    if ext:
        parent = lib_symbol(nick, ext[1])
        parent[1] = name
        for sub in find(parent, 'symbol'):
            sub[1] = name + sub[1][len(ext[1]):]
        for prop in find(node, 'property'):
            for i, pp in enumerate(parent):
                if isinstance(pp, list) and pp[:1] == ['property'] and pp[1] == prop[1]:
                    parent[i] = prop; break
            else:
                parent.append(prop)
        node = parent
    return node

def symbol_pins(sym):
    pins = {}
    for sub in find(sym, 'symbol'):
        unit = int(sub[1].rsplit('_', 2)[-2])
        if unit not in (0, 1):
            continue
        for p in find(sub, 'pin'):
            at = first(p, 'at'); num = first(p, 'number')[1]; name = first(p, 'name')[1]
            pins[num] = dict(x=float(at[1]), y=float(at[2]), a=float(at[3]) if len(at) > 3 else 0.0,
                             name=name, type=str(p[1]))
    return pins

# ---------------------------------------------------------------- custom symbol
NRF_LEFT = [('51', 'VDD', 'power_in'), ('52', 'VDD', 'power_in'), ('11', 'VDD', 'power_in'),
            ('23', 'VDD', 'power_in'), ('39', 'VDD', 'power_in'), None,
            ('50', 'DCC', 'passive'), ('49', 'DECD', 'passive'), ('47', 'DECA', 'passive'),
            ('36', 'DECRF', 'passive'), None,
            ('37', 'XC1', 'passive'), ('38', 'XC2', 'passive'), None,
            ('34', 'ANT', 'passive'), ('35', 'VSS_PA', 'passive'), None,
            ('33', 'nRESET', 'bidirectional'), ('27', 'SWDIO', 'bidirectional'), ('28', 'SWDCLK', 'bidirectional'), None,
            ('48', 'VSS', 'power_in'), ('53', 'VSS_EP', 'power_in')]
NRF_RIGHT = ([(n, f'P0.0{i}', 'bidirectional') for i, n in enumerate(['25', '26', '29', '30', '31', '32', '24'])]
             + [None]
             + [(n, nm, 'bidirectional') for n, nm in [
                 ('1', 'P1.00/XL1'), ('2', 'P1.01/XL2'), ('3', 'P1.02/NFC1'), ('4', 'P1.03/NFC2'),
                 ('5', 'P1.04/AIN0'), ('7', 'P1.05/AIN1'), ('8', 'P1.06/AIN2'), ('9', 'P1.07/AIN3'),
                 ('10', 'P1.08/EXTREF'), ('40', 'P1.09'), ('41', 'P1.10'), ('42', 'P1.11/AIN4'),
                 ('43', 'P1.12/AIN5'), ('44', 'P1.13/AIN6'), ('45', 'P1.14/AIN7'), ('46', 'P1.15'),
                 ('6', 'P1.16')]]
             + [None]
             + [(str(12 + i), f'P2.{i:02d}' + ('/SWO' if i == 7 else ''), 'bidirectional') for i in range(11)])
NRF_FP = 'BLE_EnvSensor:QFN53P40_600x600x90L35x20T470N'
# Footprints of the Nordic reference block are copied from the Nordic layout (Altium -> KiCad import)
N_C0201 = 'BLE_EnvSensor:CAPC0603X03L_C'
N_L0201 = 'BLE_EnvSensor:INDC0603X03L_C'

def make_nrf_symbol():
    name = 'nRF54L15-QGAA'
    rows = max(len(NRF_LEFT), len(NRF_RIGHT))
    top = g(math.ceil(rows / 2) * 2.54)
    bot = g(top - (rows + 1) * 2.54)
    w = 15.24
    pins = []
    for side, lst in ((-1, NRF_LEFT), (1, NRF_RIGHT)):
        for i, p in enumerate(lst):
            if not p:
                continue
            num, nm, typ = p
            y = g(top - 2.54 * (i + 1))
            pins.append([S('pin'), S(typ), S('line'), [S('at'), side * (w + 2.54), y, 0 if side < 0 else 180],
                         [S('length'), 2.54], [S('name'), nm, eff()], [S('number'), num, eff()]])
    return [S('symbol'), name, [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            [S('property'), 'Reference', 'U', [S('at'), -w, top + 1.27, 0], eff([S('justify'), S('left')])],
            [S('property'), 'Value', name, [S('at'), -w, bot - 1.27, 0], eff([S('justify'), S('left')])],
            [S('property'), 'Footprint', NRF_FP, [S('at'), 0, 0, 0], eff(HIDE)],
            [S('property'), 'Datasheet', 'https://docs.nordicsemi.com/bundle/ps_nrf54L15/page/keyfeatures_html5.html', [S('at'), 0, 0, 0], eff(HIDE)],
            [S('property'), 'ki_description', 'Nordic nRF54L15 BLE SoC, QFN52 6x6 mm (QGAA)', [S('at'), 0, 0, 0], eff(HIDE)],
            [S('symbol'), name + '_0_1', [S('rectangle'), [S('start'), -w, top], [S('end'), w, bot],
                                         [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]],
                                         [S('fill'), [S('type'), S('background')]]]],
            [S('symbol'), name + '_1_1'] + pins]

CUSTOM = {'nRF54L15-QGAA': make_nrf_symbol()}

# Project copies of stock symbols, so ERC does not depend on the KiCad version's Device/Sensor library.
def project_copy(nick, name, pin_types=None, props=None):
    sym = lib_symbol(nick, name)
    for sub in find(sym, 'symbol'):
        for p in find(sub, 'pin'):
            num = first(p, 'number')[1]
            if pin_types and num in pin_types:
                p[1] = S(pin_types[num])
    for k, v in (props or {}).items():
        for pp in find(sym, 'property'):
            if pp[1] == k:
                pp[2] = v
    CUSTOM[name] = sym

project_copy('Device', 'Crystal_GND24')
project_copy('Device', 'LED')
project_copy('Device', 'Battery_Cell', props={'Footprint': 'BLE_EnvSensor:BatteryHolder_LianXin_BS-CR2032-8'})
# SDO is only an address strap in I2C mode (tied to GND): passive avoids a bidirectional/power-output warning
project_copy('Sensor', 'BME280', pin_types={'5': 'passive'})

def get_symbol(lib_id):
    nick, name = lib_id.split(':')
    if nick == 'BLE_EnvSensor':
        s = copy.deepcopy(CUSTOM[name])
    else:
        s = lib_symbol(nick, name)
    return s

# ---------------------------------------------------------------- sheet builder
OUT_DIRS = {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}  # pin angle -> outward on screen

class Sheet:
    def __init__(self, fname, title, paper='A3'):
        self.fname, self.title, self.paper = fname, title, paper
        self.uuid = uid('sheet:' + fname)
        self.items, self.libs = [], {}
        self.path = None  # set by project

    def lib(self, lib_id):
        if lib_id not in self.libs:
            s = get_symbol(lib_id)
            s[1] = lib_id
            self.libs[lib_id] = s
        return self.libs[lib_id]

    # --- primitives
    def wire(self, a, b):
        if a == b:
            return
        self.items.append([S('wire'), [S('pts'), [S('xy'), g(a[0]), g(a[1])], [S('xy'), g(b[0]), g(b[1])]],
                           [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), uid('w')]])

    def junction(self, p):
        self.items.append([S('junction'), [S('at'), g(p[0]), g(p[1])], [S('diameter'), 0],
                           [S('color'), 0, 0, 0, 0], [S('uuid'), uid('j')]])

    def nc(self, p):
        self.items.append([S('no_connect'), [S('at'), g(p[0]), g(p[1])], [S('uuid'), uid('nc')]])

    def text(self, p, s, size=1.27):
        self.items.append([S('text'), s, [S('at'), p[0], p[1], 0],
                           [S('effects'), [S('font'), [S('size'), size, size]], [S('justify'), S('left'), S('bottom')]],
                           [S('uuid'), uid('t')]])

    def label(self, p, name, d, glob=False):
        ang = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[d]
        just = S('right') if ang in (180, 270) else S('left')
        if glob:
            self.items.append([S('global_label'), name, [S('shape'), S('bidirectional')],
                               [S('at'), g(p[0]), g(p[1]), ang], [S('fields_autoplaced')],
                               eff([S('justify'), just]), [S('uuid'), uid('gl')],
                               [S('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [S('at'), g(p[0]), g(p[1]), 0],
                                eff(HIDE)]])
        else:
            self.items.append([S('label'), name, [S('at'), g(p[0]), g(p[1]), ang], [S('fields_autoplaced')],
                               eff([S('justify'), just, S('bottom')]), [S('uuid'), uid('l')]])

    # --- symbols
    def place(self, lib_id, ref, value, at, rot=0, fp='', fields=None, conn=None, hide_val=False, dnp=False, tb=False, fpos=None):
        sym = self.lib(lib_id)
        pins = symbol_pins(sym)
        x, y = at
        r = math.radians(rot)
        inst = {'ref': ref, 'pins': {}}
        for n, p in pins.items():
            rx = p['x'] * math.cos(r) - p['y'] * math.sin(r)
            ry = p['x'] * math.sin(r) + p['y'] * math.cos(r)
            a = int(round(p['a'] + rot)) % 360
            inst['pins'][n] = ((g(x + rx), g(y - ry)), OUT_DIRS[a])
        power = ref.startswith('#')
        fang = 0
        if rot in (90, 270):
            rpos, vpos, j = (x, y - 2.8), (x, y + 2.8), None
            fang = rot
        elif tb:
            rpos, vpos, j = (x, y - 6.35), (x, y + 6.35), None
        elif power:
            below = (lib_id == 'power:GND') == (rot == 0)
            rpos, vpos, j = (x, y), (x, y + 5.08 if below else y - 3.81), None
            fang = rot if rot in (90, 270) else 0
        else:
            rpos, vpos, j = (x + 2.54, y - 1.27), (x + 2.54, y + 1.27), S('left')
        if fpos:
            rpos, vpos, j = (x + fpos[0][0], y + fpos[0][1]), (x + fpos[1][0], y + fpos[1][1]), S('left')
        def peff(hidden=False):
            e = eff()
            if j is not None: e.append([S('justify'), j])
            if hidden: e.append(HIDE)
            return e
        node = [S('symbol'), [S('lib_id'), lib_id], [S('at'), g(x), g(y), rot], [S('unit'), 1],
                [S('in_bom'), S('no') if power else S('yes')], [S('on_board'), S('no') if power else S('yes')],
                [S('dnp'), S('yes') if dnp else S('no')], [S('uuid'), uid('sym:' + ref)],
                [S('property'), 'Reference', ref, [S('at'), g(rpos[0]), g(rpos[1]), fang], peff(power)],
                [S('property'), 'Value', value, [S('at'), g(vpos[0]), g(vpos[1]), fang], peff(hide_val)],
                [S('property'), 'Footprint', fp, [S('at'), x, y, 0], eff(HIDE)],
                [S('property'), 'Datasheet', '', [S('at'), x, y, 0], eff(HIDE)]]
        for k, v in (fields or {}).items():
            node.append([S('property'), k, v, [S('at'), x, y, 0], eff(HIDE)])
        for n in pins:
            node.append([S('pin'), n, [S('uuid'), uid('pin:' + ref + n)]])
        node.append(('INSTANCES', ref))
        self.items.append(node)
        for n, c in (conn or {}).items():
            self.connect(inst, n, c)
        return inst

    def connect(self, inst, n, c, stub=2.54):
        (px, py), d = inst['pins'][n]
        if c is None:
            return
        if c == 'NC':
            self.nc((px, py)); return
        end = (g(px + d[0] * stub), g(py + d[1] * stub))
        if c in ('VDD', 'GND'):
            self.wire((px, py), end)
            self.power(c, end, d)
            return
        kind, name = c
        self.wire((px, py), end)
        self.label(end, name, d, glob=(kind == 'G'))

    def power(self, net, at, d):
        if net == 'GND':
            rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
        else:
            rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
        self.project.pwr += 1
        self.place('power:' + net, '#PWR%03d' % self.project.pwr, net, at, rot)

    def pin(self, inst, n):
        return inst['pins'][n][0]

    def render(self, root_uuid):
        def fix(node, path):
            out = []
            for it in node:
                if isinstance(it, tuple) and it[0] == 'INSTANCES':
                    ref = it[1]
                    out.append([S('instances'), [S('project'), PROJECT,
                                [S('path'), path, [S('reference'), ref], [S('unit'), 1]]]])
                else:
                    out.append(it)
            return out
        path = '/' + root_uuid + ('/' + self.uuid if self.path else '')
        body = [S('kicad_sch'), [S('version'), 20230121], [S('generator'), S('eeschema')],
                [S('uuid'), self.uuid if self.path else root_uuid], [S('paper'), self.paper],
                [S('title_block'), [S('title'), self.title], [S('date'), '2026-12-04'], [S('rev'), 'A'],
                 [S('company'), 'CO2103 PCB class project']],
                [S('lib_symbols')] + list(self.libs.values())]
        body += [fix(i, path) if i and i[0] == 'symbol' else i for i in self.items]
        return body

class Project:
    def __init__(self):
        self.pwr = 0
        self.root_uuid = uid('root')

P = Project()

# Common field sets
def flds(mfr='', mpn='', lcsc=''):
    d = {}
    if mfr: d['Manufacturer'] = mfr
    if mpn: d['MPN'] = mpn
    if lcsc: d['LCSC'] = lcsc
    return d

C0201 = 'Capacitor_SMD:C_0201_0603Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
L0201 = 'Inductor_SMD:L_0201_0603Metric'
L0402 = 'Inductor_SMD:L_0402_1005Metric'
R0402 = 'Resistor_SMD:R_0402_1005Metric'

# ================================================================ Sheet 1: MCU + RF
s1 = Sheet('01_MCU_RF.kicad_sch', 'nRF54L15 SoC, DC/DC, crystals, RF matching, antenna'); s1.project = P
U1 = s1.place('BLE_EnvSensor:nRF54L15-QGAA', 'U1', 'nRF54L15-QGAA', (160.02, 160.02), fp=NRF_FP,
              fields=flds('Nordic Semiconductor', 'nRF54L15-QGAA-R7'))
# VDD pins: join stubs with a vertical bus, one VDD symbol on top
vdd_x = None; prev = None
for n in ['51', '52', '11', '23', '39']:
    (px, py), d = U1['pins'][n]
    e = (g(px - 5.08), py); s1.wire((px, py), e)
    if prev: s1.wire(prev, e); s1.junction(prev) if n != '51' and prev != e else None
    prev = e
top = U1['pins']['51'][0]; top = (g(top[0] - 5.08), top[1])
s1.wire(top, (top[0], g(top[1] - 2.54))); s1.power('VDD', (top[0], g(top[1] - 2.54)), (0, -1))
# junctions at inner bus points (pins 52, 11, 23)
s1.items = [i for i in s1.items if i[0] != 'junction']
for n in ['51', '52', '11', '23']:
    (px, py), _ = U1['pins'][n]; s1.junction((g(px - 5.08), py))
# DECA + DECRF tied together, labelled DECA
pa, _ = U1['pins']['47']; pb, _ = U1['pins']['36']
ea, eb = (g(pa[0] - 5.08), pa[1]), (g(pb[0] - 5.08), pb[1])
s1.wire(pa, ea); s1.wire(pb, eb); s1.wire(ea, eb); s1.junction(ea)
s1.wire(ea, (g(ea[0] - 2.54), ea[1])); s1.label((g(ea[0] - 2.54), ea[1]), 'DECA', (-1, 0))
for n, c in {'50': ('L', 'DCC'), '49': ('L', 'DECD'), '37': ('L', 'XC1'), '38': ('L', 'XC2'),
             '34': ('L', 'ANT'), '35': 'GND', '33': ('G', 'NRESET'), '27': ('G', 'SWDIO'),
             '28': ('G', 'SWDCLK')}.items():
    s1.connect(U1, n, c, stub=5.08)
# VSS pins joined, one GND
pa, _ = U1['pins']['48']; pb, _ = U1['pins']['53']
ea, eb = (g(pa[0] - 5.08), pa[1]), (g(pb[0] - 5.08), pb[1])
s1.wire(pa, ea); s1.wire(pb, eb); s1.wire(ea, eb); s1.junction(ea)
s1.wire(eb, (eb[0], g(eb[1] + 2.54))); s1.power('GND', (eb[0], g(eb[1] + 2.54)), (0, 1))
# Right side GPIOs
right = {'1': ('L', 'XL1'), '2': ('L', 'XL2'), '41': ('G', 'LED'), '42': ('G', 'I2C_SCL'),
         '43': ('G', 'I2C_SDA'), '19': ('G', 'SWO')}
for p in NRF_RIGHT:
    if p:
        s1.connect(U1, p[0], right.get(p[0], 'NC'), stub=5.08)
s1.text((115, 268), 'Unused GPIOs left open (no-connect). NFC not used. SWDIO pull-up, SWDCLK pull-down and nRESET pull-up are internal.')

# Decoupling (top-left block)
s1.text((20, 30), 'Supply decoupling (Nordic reference, Config 1: VDD 1.8-3.6 V, DC/DC on)', 1.5)
x0 = 25.4
for i, (ref, val, fp, flip) in enumerate([('C3', '10uF', 'BLE_EnvSensor:CAPC1005X04L', True),
                                          ('C10', '100nF', N_C0201, False), ('C4', '100nF', N_C0201, False),
                                          ('C7', '100nF', N_C0201, False), ('C8', '100nF', N_C0201, False)]):
    # pin numbers follow the Nordic layout pads (C3 pad 1 = GND), so the symbol is rotated instead
    conn = {'1': 'GND', '2': 'VDD'} if flip else {'1': 'VDD', '2': 'GND'}
    s1.place('Device:C', ref, val, (g(x0 + i * 12.7), 50.8), rot=180 if flip else 0, fp=fp, conn=conn)
s1.text((20, 66), 'C3+C10 at pins 51/52, C4 pin 11, C7 pin 23, C8 pin 39')
# DC/DC
s1.text((100, 30), 'DC/DC and internal regulator decoupling', 1.5)
s1.place('Device:L', 'L1', '4.7uH', (106.68, 45.72), rot=90, fp='BLE_EnvSensor:INDC1608X06L',
         fields=flds('TDK', 'MLZ1608M4R7WT000'), conn={'1': ('L', 'DCC'), '2': ('L', 'DECD')})
s1.place('Device:C', 'C1', '2.2uF', (127, 50.8), rot=180, fp=N_C0201, fields=flds('Murata', 'GRM033R61A225KE47'),
         conn={'1': 'GND', '2': ('L', 'DECD')})
s1.place('Device:FerriteBead_Small', 'FB1', '120R@100MHz', (142.24, 45.72), rot=90, fp=N_L0201,
         fields=flds('Murata', 'BLM03AG121SN1D'), conn={'1': ('L', 'DECD'), '2': ('L', 'DECA')})
s1.place('Device:C', 'C12', '2.2uF', (160.02, 50.8), rot=180, fp=N_C0201, fields=flds('Murata', 'GRM033R61A225KE47'),
         conn={'1': 'GND', '2': ('L', 'DECA')})
s1.place('Device:C', 'C5', '2.2nF', (172.72, 50.8), rot=180, fp=N_C0201, conn={'1': 'GND', '2': ('L', 'DECA')})
# Crystals
s1.text((200, 30), 'Crystals (load caps internal, INTCAP: CL 8 pF X2 / 9 pF X1)', 1.5)
X2 = s1.place('BLE_EnvSensor:Crystal_GND24', 'X2', '32MHz', (215.9, 50.8), tb=True, fp='BLE_EnvSensor:BT-XTAL_2016',
              fields=flds('Kyocera AVX', 'CX2016DB32000D0FLJCC', 'C1985268'),
              conn={'1': ('L', 'XC1'), '3': ('L', 'XC2'), '2': 'GND', '4': 'GND'})
s1.place('Device:Crystal', 'X1', '32.768kHz', (248.92, 50.8), rot=180, tb=True, fp='BLE_EnvSensor:XTAL_2012',
         fields=flds('TXC', '9HT11-32.768KDZC-T', 'C2450167'), conn={'1': ('L', 'XL2'), '2': ('L', 'XL1')})

# RF chain, drawn with real wires: ANT -L2- N1 -L3- N2 -L4- RF_50R -C20- AM -L21- ANT1
s1.text((215, 120), 'RF: Nordic matching network (keep values), then Johanson antenna tee match', 1.5)
s1.text((215, 125), 'Place matching network as close as possible to U1. RF_50R..ANT_FEED: 50 ohm CPWG, net class RF_50R')
y = 142.24; xs = 220.98; step = 17.78
series = [('L2', 'Device:L', '2.7nH', N_L0201, flds('Murata', 'LQP03HQ2N7B02')),
          ('L3', 'Device:L', '3.5nH', N_L0201, flds('Murata', 'LQP03HQ3N5B02')),
          ('L4', 'Device:L', '3.5nH', N_L0201, flds('Murata', 'LQP03HQ3N5B02')),
          ('C20', 'Device:C', '1.0pF tune', C0402,
           flds('Johanson', 'QSCF500Q1R0B1GV001T')),
          ('L21', 'Device:L', '3.9nH tune', L0402, flds('Johanson', 'LRC0402CS3N9GV001T'))]
shunts = [('C6', 'Device:C', '1.5pF', N_C0201, flds('Murata', 'GJM0335C1E1R5WB01'), 180),
          ('C9', 'Device:C', '2.0pF', N_C0201, flds('Murata', 'GJM0335C1E2R0WB01'), 180),
          ('C11', 'Device:C', '0.3pF', N_C0201, flds('Murata', 'GRM0335C1HR30BA01'), 180),
          ('L20', 'Device:L', '2.7nH tune', L0402, flds('Johanson', 'LRC0402CS2N7GV001T'), 0)]
node_names = ['RF_N1', 'RF_N2', 'RF_50R', 'ANT_MATCH']
prev_out = None
for i, (ref, lid, val, fp, f) in enumerate(series):
    inst = s1.place(lid, ref, val, (g(xs + i * step), y), rot=90, fp=fp, fields=f)
    pin_in, pin_out = s1.pin(inst, '1'), s1.pin(inst, '2')
    if pin_in[0] > pin_out[0]:
        pin_in, pin_out = pin_out, pin_in
    if i == 0:
        s1.wire(pin_in, (g(pin_in[0] - 2.54), y)); s1.label((g(pin_in[0] - 2.54), y), 'ANT', (-1, 0))
    else:
        node = (g(xs + (i - 0.5) * step), y)
        s1.wire(prev_out, node); s1.wire(node, pin_in); s1.junction(node)
        sref, slid, sval, sfp, sf, srot = shunts[i - 1]
        sh = s1.place(slid, sref, sval, (node[0], g(y + 3.81 + 2.54)), rot=srot, fp=sfp, fields=sf)
        top_pin = min((sh['pins'][k][0] for k in sh['pins']), key=lambda p: p[1])
        bot_key = max(sh['pins'], key=lambda k: sh['pins'][k][0][1])
        s1.wire(node, top_pin)
        s1.connect(sh, bot_key, 'GND')
        s1.label((node[0], g(y - 2.54)), node_names[i - 1], (0, -1)); s1.wire(node, (node[0], g(y - 2.54)))
    prev_out = pin_out
# last shunt (C11 is between L4 and C20: handled above). Antenna after L21
ANT1 = s1.place('Device:Antenna_Chip', 'ANT1', '2450AT18A100E', (g(xs + 5 * step + 2.54), g(y - 2.54)),
                fp='RF_Antenna:Johanson_2450AT18x100', fields=flds('Johanson', '2450AT18A100E', 'C89334'))
feed = s1.pin(ANT1, '1')
s1.wire(prev_out, (feed[0], y)); s1.wire((feed[0], y), feed)
s1.connect(ANT1, '2', 'NC')
s1.text((215, 165), 'C6 GND connects ONLY to pin 35 (VSS_PA) on TOP; pin 35 connects only to the centre pad (pin 53) under U1.')
s1.text((215, 170), 'C9 GND is isolated from all GND layers except BOTTOM.')
s1.text((215, 175), 'C20/L20/L21: Johanson eval-board values, tune with a VNA. ANT1 pin 2 is mechanical only: do NOT connect to GND.')

# ================================================================ Sheet 2: sensor + LED
s2 = Sheet('02_Sensor.kicad_sch', 'BME280 environmental sensor (I2C) and status LED'); s2.project = P
U2 = s2.place('BLE_EnvSensor:BME280', 'U2', 'BME280', (101.6, 101.6),
              fp='Package_LGA:Bosch_LGA-8_2.5x2.5mm_P0.65mm_ClockwisePinNumbering',
              fpos=((-10.16, -19.05), (-10.16, -16.51)), fields=flds('Bosch', 'BME280'),
              conn={'1': 'GND', '7': 'GND', '6': 'VDD', '8': 'VDD', '2': 'VDD', '5': 'GND',
                    '3': ('G', 'I2C_SDA'), '4': ('G', 'I2C_SCL')})
s2.place('Device:C', 'C22', '100nF', (55.88, 101.6), fp=C0402, conn={'1': 'VDD', '2': 'GND'})
s2.place('Device:C', 'C23', '100nF', (68.58, 101.6), fp=C0402, conn={'1': 'VDD', '2': 'GND'})
s2.text((30, 132), 'C22 next to U2 pin 8 (VDD), C23 next to pin 6 (VDDIO)')
s2.place('Device:R', 'R1', '4.7k', (152.4, 88.9), fp=R0402, conn={'1': 'VDD', '2': ('G', 'I2C_SCL')})
s2.place('Device:R', 'R2', '4.7k', (165.1, 88.9), fp=R0402, conn={'1': 'VDD', '2': ('G', 'I2C_SDA')})
s2.text((70, 142), 'BME280 I2C address 0x76 (SDO = GND). CSB = VDDIO selects I2C. SCL on P1.11 (clock pin, TWIM2x), SDA on P1.12.')
R3 = s2.place('Device:R', 'R3', '1k', (68.58, 165.1), rot=90, fp=R0402, conn={'1': ('G', 'LED')})
D1 = s2.place('BLE_EnvSensor:LED', 'D1', 'LED', (88.9, 165.1), rot=180, tb=True, fp='LED_SMD:LED_0402_1005Metric',
              conn={'1': 'GND'})
s2.wire(s2.pin(R3, '2'), s2.pin(D1, '2'))
s2.text((55, 175), 'Status LED on P1.10: I = (3.0 - 1.9) V / 1 k = about 1 mA')

# ================================================================ Sheet 3: power + debug
s3 = Sheet('03_Power_Debug.kicad_sch', 'CR2032 supply and Tag-Connect SWD'); s3.project = P
BT1 = s3.place('BLE_EnvSensor:Battery_Cell', 'BT1', 'CR2032', (76.2, 101.6),
               fp='BLE_EnvSensor:BatteryHolder_LianXin_BS-CR2032-8', fields=flds('Lian Xin', 'BS-CR2032-8', 'C7498149'),
               conn={'1': 'VDD', '2': 'GND'})
s3.text((55, 125), 'CR2032 3.0 V straight to VDD (nRF54L15 1.8-3.6 V, BME280 1.71-3.6 V). No regulator.')
pf1 = s3.place('power:PWR_FLAG', '#FLG01', 'PWR_FLAG', (96.52, 88.9), conn={'1': 'VDD'})
pf2 = s3.place('power:PWR_FLAG', '#FLG02', 'PWR_FLAG', (109.22, 88.9), conn={'1': 'GND'})
J1 = s3.place('Connector:Conn_ARM_SWD_TagConnect_TC2030-NL', 'J1', 'TC2030-IDC-NL', (182.88, 101.6),
              fp='Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical', dnp=True,
              fpos=((-12.7, -16.51), (-12.7, -13.97)),
              fields=flds('Tag-Connect', 'TC2030-IDC-NL'))
s3.text((160, 125), 'J1: footprint only (DNP), no solder paste. Cable TC2030-IDC-NL to J-Link / nRF54L15 DK Debug out.')
s3.connect(J1, '1', 'VDD'); s3.connect(J1, '5', 'GND')
for n, net in {'2': 'SWDIO', '3': 'NRESET', '4': 'SWDCLK', '6': 'SWO'}.items():
    s3.connect(J1, n, ('G', net), stub=5.08)

# ================================================================ write files
SHEETS = [(s1, 'MCU_RF'), (s2, 'Sensor'), (s3, 'Power_Debug')]
for s, _ in SHEETS:
    s.path = True

def write(name, node):
    with open(os.path.join(OUT, name), 'w', newline='\n') as f:
        f.write(dump(node) + '\n')

root_items = []
for i, (s, nm) in enumerate(SHEETS):
    x, y, w, h = 50.8 + i * 63.5, 76.2, 50.8, 25.4
    root_items.append([S('sheet'), [S('at'), x, y], [S('size'), w, h], [S('fields_autoplaced')],
                       [S('stroke'), [S('width'), 0.1524], [S('type'), S('solid')]],
                       [S('fill'), [S('color'), 0, 0, 0, 0.0]], [S('uuid'), s.uuid],
                       [S('property'), 'Sheetname', nm, [S('at'), x, g(y - 0.71), 0],
                        eff([S('justify'), S('left'), S('bottom')])],
                       [S('property'), 'Sheetfile', s.fname, [S('at'), x, g(y + h + 0.59), 0],
                        eff([S('justify'), S('left'), S('top')])],
                       [S('instances'), [S('project'), PROJECT, [S('path'), '/' + P.root_uuid, [S('page'), str(i + 2)]]]]])
root = [S('kicad_sch'), [S('version'), 20230121], [S('generator'), S('eeschema')], [S('uuid'), P.root_uuid],
        [S('paper'), 'A4'],
        [S('title_block'), [S('title'), 'BLE Environmental Sensor (nRF54L15 + BME280)'], [S('date'), '2026-12-04'],
         [S('rev'), 'A'], [S('company'), 'CO2103 PCB class project']],
        [S('lib_symbols')]] + root_items + [
        [S('text'), 'Power: CR2032 -> VDD (3.0 V). Radio: nRF54L15 + Johanson 2450AT18A100 chip antenna. Sensor: BME280 on I2C (0x76).',
         [S('at'), 50.8, 127, 0], eff([S('justify'), S('left'), S('bottom')]), [S('uuid'), uid('t')]],
        [S('sheet_instances'), [S('path'), '/', [S('page'), '1']]]]
write(PROJECT + '.kicad_sch', root)
for s, _ in SHEETS:
    write(s.fname, s.render(P.root_uuid))

# project symbol library
lib = [S('kicad_symbol_lib'), [S('version'), 20220914], [S('generator'), S('kicad_symbol_editor')]] + list(CUSTOM.values())
write('BLE_EnvSensor.kicad_sym', lib)
print('written', [s.fname for s, _ in SHEETS])
