"""Build model-p2/lib/TwinOak.3dshapes: 3D models (STEP) for the parts of P2 that have none in KiCad's library.

    python tools/mk3d.py [output folder [part of a model's name]]      needs CadQuery:  pip install cadquery

The models are drawn from the outline dimensions in the parts' data sheets and from the footprints of this library,
not from the makers' CAD data: the envelope (length, width, height, where the pins and openings are) is right to a
few tenths, the detail inside it is schematic. They are for the 3D view, for the board's STEP export and for
checking heights in the enclosure, not for tolerance work. Where a maker's model is at hand, save it under the same
file name and the board picks it up.

Frame of every model = frame of its footprint: same origin, same x, z = height above the board's front side.
KiCad's 3D y points up and the footprint's y points down, so a point (x, y) of the footprint is (x, -y) here.
The helpers below take FOOTPRINT coordinates and do that flip, so the numbers in this file can be compared with
the footprints directly. Lengths in mm.
"""
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'lib', 'TwinOak.3dshapes')
ONLY = sys.argv[2] if len(sys.argv) > 2 else ''          # build only the models whose name contains this
BOARD = 1.6          # board thickness, for what hangs under the board

COL = {
    'black':  (0.08, 0.08, 0.09),    # moulded packages, plastic housings
    'dark':   (0.17, 0.17, 0.19),
    'tin':    (0.70, 0.70, 0.68),    # tinned terminals
    'steel':  (0.58, 0.59, 0.61),    # shells, screws, shields
    'gold':   (0.83, 0.69, 0.22),
    'brass':  (0.76, 0.61, 0.28),
    'alu':    (0.66, 0.67, 0.69),
    'anod':   (0.05, 0.05, 0.06),    # black anodised aluminium (the cavity filter)
    'blackox': (0.11, 0.11, 0.12),   # black screws and nuts
    'ferrite': (0.27, 0.27, 0.29),
    'ptc':    (0.10, 0.28, 0.14),
    'green':  (0.10, 0.48, 0.20),    # terminal block
    'blue':   (0.10, 0.25, 0.62),    # toggle switch body
    'wrap':   (0.12, 0.42, 0.34),    # cell sleeve
    'white':  (0.88, 0.88, 0.86),
    'ptfe':   (0.90, 0.90, 0.88),
    'lcp':    (0.85, 0.82, 0.70),
    'modpcb': (0.05, 0.07, 0.09),    # module boards (black solder mask)
}


# ---------------------------------------------------------------- helpers (footprint coordinates in, solids out)
def box(x0, x1, y0, y1, z0, z1):
    """Box from footprint (x0, y0) to (x1, y1), from z0 to z1."""
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, -y1, z0))


def cylz(x, y, d, z0, z1):
    return cq.Solid.makeCylinder(d / 2, z1 - z0, cq.Vector(x, -y, z0), cq.Vector(0, 0, 1))


def cylx(x0, x1, y, z, d):
    return cq.Solid.makeCylinder(d / 2, x1 - x0, cq.Vector(x0, -y, z), cq.Vector(1, 0, 0))


def cyly(x, y0, y1, z, d):
    """Cylinder along the footprint's y, from y0 to y1."""
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(x, -y0, z), cq.Vector(0, -1, 0))


def rbox(x0, x1, y0, y1, z0, z1, r, sel='|Z'):
    """Box with rounded edges (default: the four upright ones)."""
    w = cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, -y1, z0))
    return w.edges(sel).fillet(r).val()


def hexz(x, y, af, z0, z1):
    """Hexagon prism, af across flats."""
    return cq.Workplane('XY').polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0).translate((x, -y, z0)).val()


def slotz(length, width, z0, z1):
    """Racetrack prism round the origin, long axis x."""
    return cq.Workplane('XY').slot2D(length, width).extrude(z1 - z0).translate((0, 0, z0)).val()


def cut(a, *bs):
    for b in bs:
        a = a.cut(b)
    return a


def save(name, parts):
    """parts: [(solid, colour name)] -> one STEP file with one coloured body per colour."""
    by = {}
    for s, c in parts:
        by.setdefault(c, []).append(s)
    a = cq.Assembly(name=name)
    for c, ss in by.items():
        a.add(ss[0] if len(ss) == 1 else cq.Compound.makeCompound(ss), name='%s_%s' % (name, c), color=cq.Color(*COL[c]))
    if ONLY not in name:
        return
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + '.step')
    a.export(path) if hasattr(a, 'export') else a.save(path)
    print('%-58s %7.1f kB' % (name + '.step', os.path.getsize(path) / 1024))


# ---------------------------------------------------------------- small parts
def fuse_1812():
    """F1-F7: polymer PTC 1812 (RUILON SMD1812P300TF/16, LCSC C702820). 4.5 x 3.2 mm; 1.2 mm high is the usual
    figure for a 3 A part of this size (the maker's sheet was not at hand)."""
    L, W, H, cap = 4.5, 3.2, 1.2, 0.55
    save('Fuse_1812_4532Metric', [
        (box(-L / 2 + cap, L / 2 - cap, -W / 2 + 0.03, W / 2 - 0.03, 0.03, H - 0.03), 'ptc'),
        (box(-L / 2, -L / 2 + cap, -W / 2, W / 2, 0, H), 'tin'),
        (box(L / 2 - cap, L / 2, -W / 2, W / 2, 0, H), 'tin')])


def inductor_lps4018():
    """L2, L3: Coilcraft LPS4018, 3.9 x 3.9 x 1.7 mm, shielded; terminals under the two x ends
    (footprint pads 0.87 x 2.79 at x = -/+1.765)."""
    body = cq.Workplane('XY').rect(3.9, 3.9).extrude(1.65).translate((0, 0, 0.05)).edges('|Z').chamfer(0.7).val()
    top = cylz(0, 0, 3.3, 1.65, 1.70)
    parts = [(body, 'ferrite'), (top, 'dark')]
    for s in (-1, 1):
        parts.append((box(min(s * 1.33, s * 1.95), max(s * 1.33, s * 1.95), -1.39, 1.39, 0, 0.3), 'tin'))
    save('L_Coilcraft_LPS4018', parts)


def qfn(name, size, height, n_side, pitch, lead_w, lead_l, dot=True):
    """Square no-lead package, pin 1 at the upper left of the footprint (the left side's top pad)."""
    h = size / 2
    parts = [(box(-h + 0.01, h - 0.01, -h + 0.01, h - 0.01, 0.02, height), 'black')]
    for i in range(n_side):
        o = (i - (n_side - 1) / 2) * pitch
        parts += [(box(-h, -h + lead_l, o - lead_w / 2, o + lead_w / 2, 0, 0.2), 'tin'),
                  (box(h - lead_l, h, o - lead_w / 2, o + lead_w / 2, 0, 0.2), 'tin'),
                  (box(o - lead_w / 2, o + lead_w / 2, -h, -h + lead_l, 0, 0.2), 'tin'),
                  (box(o - lead_w / 2, o + lead_w / 2, h - lead_l, h, 0, 0.2), 'tin')]
    if dot:
        parts.append((cylz(-h + 0.55, -h + 0.55, 0.35, height, height + 0.01), 'white'))
    save(name, parts)


def sht4x():
    """U9: Sensirion SHT4x, DFN-4 1.5 x 1.5 x 0.5 mm, pads 0.3 x 0.5 at (-/+0.7, -/+0.4), opening in the top."""
    body = cut(box(-0.74, 0.74, -0.74, 0.74, 0.02, 0.5), cylz(0, 0, 0.7, 0.42, 0.6))
    parts = [(body, 'black'), (cylz(0, 0, 0.7, 0.40, 0.42), 'white')]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append((box(min(sx * 0.45, sx * 0.75), max(sx * 0.45, sx * 0.75), sy * 0.4 - 0.15, sy * 0.4 + 0.15, 0, 0.12), 'tin'))
    save('Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad', parts)


def tact_6x6x5():
    """SW1-SW3, SW5: Kinghelm KH-6X6X5H-STM, 6 x 6 mm, 5.0 mm to the top of the button, four gull-wing legs on
    the footprint's pads (2.0 x 1.0 at -/+4.0, -/+2.25)."""
    base = cq.Workplane('XY').rect(6.0, 6.0).extrude(3.3).translate((0, 0, 0.1)).edges('|Z').chamfer(0.5).val()
    cover = cut(cq.Workplane('XY').rect(6.0, 6.0).extrude(0.2).translate((0, 0, 3.4)).edges('|Z').chamfer(0.8).val(),
                cylz(0, 0, 3.7, 3.3, 3.7))
    button = cq.Workplane('XY').circle(1.7).extrude(1.5).translate((0, 0, 3.5)).faces('>Z').edges().fillet(0.25).val()
    parts = [(base, 'black'), (cover, 'steel'), (button, 'dark')]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append((box(min(sx * 2.9, sx * 4.6), max(sx * 2.9, sx * 4.6), sy * 2.25 - 0.35, sy * 2.25 + 0.35, 0, 0.25), 'tin'))
            parts.append((box(min(sx * 2.9, sx * 3.15), max(sx * 2.9, sx * 3.15), sy * 2.25 - 0.35, sy * 2.25 + 0.35, 0.25, 1.4), 'tin'))
    save('SW_Push_Kinghelm_KH-6X6X5H-STM', parts)


def terminal_mx126():
    """J1: MaiXu MX126-5.0-02P (the 126 type of 5.0 mm screw terminal). Origin at pin 1, pin 2 at x = 5; body
    10.5 x 7.8 mm as KiCad's footprint draws it (x -3.0...7.5, y -4.0...3.8), 10 mm high. The wires enter at the
    footprint's +y face, the screws are on top."""
    prof = [(4.0, 0.0), (4.0, 10.0), (-0.4, 10.0), (-3.8, 6.4), (-3.8, 0.0)]        # (model y, z)
    body = cq.Workplane('YZ').polyline(prof).close().extrude(10.5).translate((-3.0, 0, 0)).val()
    parts = []
    for px in (0.0, 5.0):
        body = cut(body, cylz(px, 0, 3.7, 6.6, 10.1), box(px - 1.7, px + 1.7, 0.6, 3.9, 0.9, 4.8))
        screw = cut(cylz(px, 0, 3.4, 5.0, 8.4), box(px - 1.8, px + 1.8, -0.3, 0.3, 7.8, 8.5))
        cage = cut(box(px - 1.6, px + 1.6, -1.9, 1.6, 1.0, 4.7), box(px - 1.2, px + 1.2, -1.0, 1.7, 1.5, 4.2))
        parts += [(screw, 'steel'), (cage, 'steel'), (box(px - 0.5, px + 0.5, -0.3, 0.3, -3.5, 1.0), 'tin')]
    save('TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm', [(body, 'green')] + parts)


# ---------------------------------------------------------------- connectors
def usbc_vertical():
    """J5, J9: Korean Hroparts TYPE-C-31-D-16B, vertical, all through-hole, 10.0 mm above the board (the plug
    goes in from above). Receptacle opening 8.34 x 2.56 mm in a 0.3 mm shell; the lower part and the four shell
    legs are drawn as a plain bracket round the footprint's leg positions (-/+4.225, -/+1.43)."""
    shell = cut(slotz(8.94, 3.16, 0, 10.0), slotz(8.34, 2.56, -0.1, 10.1))
    bracket = cut(rbox(-4.95, 4.95, -1.75, 1.75, 0, 4.2, 0.5), slotz(8.94, 3.16, -0.1, 4.3))
    insert = slotz(8.34, 2.56, 0, 3.4)
    tongue = box(-3.35, 3.35, -0.35, 0.35, 3.4, 9.0)
    parts = [(shell, 'steel'), (bracket, 'steel'), (insert, 'black'), (tongue, 'black')]
    for sy in (-1, 1):
        parts.append((box(-3.0, 3.0, sy * 0.36 - 0.02, sy * 0.36 + 0.02, 5.0, 8.8), 'gold'))
        for i in range(4):
            parts.append((cylz(-1.5 + i, sy * 0.825, 0.3, -2.0, 0.05), 'tin'))
        for sx in (-1, 1):
            parts.append((box(sx * 4.225 - 0.5, sx * 4.225 + 0.5, sy * 1.43 - 0.13, sy * 1.43 + 0.13, -2.0, 0.05), 'steel'))
    for x in (-3.5, -2.5, 2.5, 3.5):
        parts.append((box(x - 0.15, x + 0.15, -0.25, 0.25, -2.0, 0.05), 'tin'))
    save('USB_C_Receptacle_HRO_TYPE-C-31-D-16_Vertical_THT', parts)


def sim_nano():
    """J11: SHOU HAN nano SIM holder, 7 contacts, 1.37 mm high. Body as the footprint draws it (12.3 x 13.72 mm,
    x -/+6.15, y -6.23...7.49); the solder tails are at the -y end, the card goes in at the +y end."""
    x0, x1, y0, y1, H = -6.15, 6.15, -6.23, 7.49, 1.37
    base = box(x0 + 0.3, x1 - 0.3, y0, y1 - 0.8, 0.02, 0.32)
    lid = cut(box(x0, x1, y0, y1, 0.05, H),
              box(x0 + 0.25, x1 - 0.25, y0 + 0.3, y1 + 0.1, -0.1, H - 0.22),      # the card's room, open at +y
              box(-4.2, -0.9, -3.0, 1.2, H - 0.3, H + 0.1), box(0.9, 4.2, -3.0, 1.2, H - 0.3, H + 0.1))   # two windows
    parts = [(base, 'black'), (lid, 'steel')]
    for x, w in ((-4.83, 0.8), (-3.56, 0.8), (-2.29, 0.8), (-1.02, 0.8), (0.25, 0.8), (1.52, 0.7), (2.47, 0.7)):
        parts.append((box(x - 0.2, x + 0.2, -7.25, y0 + 0.1, 0, 0.15), 'gold'))
    for x, y in ((6.5, -5.26), (-6.5, -5.26), (-6.5, 6.74), (6.5, 6.74)):
        parts.append((box(-6.85 if x < 0 else 6.1, -6.1 if x < 0 else 6.85, y - 1.0, y + 1.0, 0, 0.25), 'steel'))
    for x in (-5.0, 3.5):
        parts.append((cylz(x, 5.49, 0.7, -0.8, 0.05), 'black'))
    save('SIM_Nano_SHOUHAN_7P_H1.37', parts)


# ---------------------------------------------------------------- modules
def rak4630():
    """U7: RAK4630-8-SM-I stamp module, 23 x 15 x 3 mm, 44 castellated pads, shield, and the two U.FL sockets of
    the -I version: Bluetooth at the -x end beside pin 15 (RF_BT), LoRa at the +x end beside pin 37 (RF_L)."""
    parts = [(box(-11.5, 11.5, -7.5, 7.5, 0.0, 0.8), 'modpcb'),
             (rbox(-7.6, 7.6, -6.4, 6.4, 0.8, 3.0, 0.4, '|Z or >Z'), 'steel')]
    for i in range(13):
        parts.append((box(8.2 - 1.2 * i - 0.3, 8.2 - 1.2 * i + 0.3, -7.52, -7.05, -0.01, 0.81), 'gold'))      # pins 1-13
        parts.append((box(-8.7 + 1.2 * i - 0.3, -8.7 + 1.2 * i + 0.3, 7.05, 7.52, -0.01, 0.81), 'gold'))     # pins 23-35
    for y in (-5.41, -4.21, -1.81, -0.61, 0.59, 1.79, 2.99, 4.19, 5.39):                                    # pins 14-22
        parts.append((box(-11.52, -11.05, y - 0.3, y + 0.3, -0.01, 0.81), 'gold'))
    for y in (5.45, 4.25, 1.85, 0.65, -0.55, -1.75, -2.95, -4.15, -5.35):                                   # pins 36-44
        parts.append((box(11.05, 11.52, y - 0.3, y + 0.3, -0.01, 0.81), 'gold'))
    for x, y in ((-9.4, -4.2), (9.4, 4.25)):                                                                # U.FL
        parts += [(box(x - 1.3, x + 1.3, y - 1.3, y + 1.3, 0.8, 1.15), 'lcp'),
                  (cut(cylz(x, y, 2.0, 1.15, 2.05), cylz(x, y, 1.5, 1.3, 2.1)), 'gold'),
                  (cylz(x, y, 0.5, 1.15, 1.9), 'gold')]
    save('RAK4630', parts)


def gm02s():
    """U15: Sequans GM02S, LGA module 16.3 x 17.0 mm. Height 2.2 mm, the typical figure of Sequans' product brief
    of 2025 (data sheet rev 12 said 1.85 mm). Pin 1 at the upper left of the footprint."""
    save('Sequans_GM02S_LGA-120_16.3x17.0mm', [
        (box(-8.15, 8.15, -8.5, 8.5, 0.02, 0.62), 'modpcb'),
        (rbox(-7.75, 7.75, -8.1, 8.1, 0.62, 2.2, 0.35, '|Z or >Z'), 'steel'),
        (cylz(-6.9, -7.25, 0.7, 2.2, 2.21), 'black')])


# ---------------------------------------------------------------- battery
CELL_Z = 10.8        # axis of a fitted cell: its top is then about 20 mm above the board (MYOUNG's drawing)


def holder_3x18650():
    """BT1, BT2: MYOUNG BH-18650-B5BA016, SMT holder for three 18650 cells: body 77.6 x 56.8 mm, 14.8 mm high,
    cells 18.5 mm apart lying along x, one solder tab per cell end on the footprint's pads (5.2 x 7.4 at
    x = -/+41.15), one locating peg (1.5 mm) at (-36.0, -25.85). The cells are a model of their own."""
    body = box(-38.8, 38.8, -28.4, 28.4, 0, 14.8)
    body = cut(body, box(-32.5, 32.5, -28.5, 28.5, 9.3, 14.9))                 # between the end walls: cradle height
    parts = []
    for y in (-18.5, 0.0, 18.5):
        body = cut(body, cylx(-32.5, 32.5, y, CELL_Z, 18.9))
        for s in (-1, 1):
            body = cut(body, box(min(s * 32.5, s * 38.9), max(s * 32.5, s * 38.9), y - 3.0, y + 3.0, 6.0, 14.9))   # slot for the contact
            parts.append((box(min(s * 32.1, s * 32.5), max(s * 32.1, s * 32.5), y - 5.5, y + 5.5, 3.5, 14.0), 'steel'))
            parts.append((box(min(s * 32.4, s * 38.9), max(s * 32.4, s * 38.9), y - 2.5, y + 2.5, 6.2, 6.6), 'steel'))
            parts.append((box(min(s * 38.6, s * 38.9), max(s * 38.6, s * 38.9), y - 2.5, y + 2.5, 0.0, 6.6), 'steel'))
            parts.append((box(min(s * 38.6, s * 43.75), max(s * 38.6, s * 43.75), y - 3.7, y + 3.7, 0.0, 0.4), 'tin'))
    peg = cylz(-36.0, -25.85, 1.5, -1.5, 0.05)
    save('BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650', [(body, 'black'), (peg, 'black')] + parts)


def cells_3x18650():
    """Three 18650 cells (18.3 x 65 mm) as they lie in the holder: + ends (the button) at the footprint's +x end,
    which is where the board has the fuses."""
    parts = []
    for y in (-18.5, 0.0, 18.5):
        parts += [(cylx(-32.2, 31.4, y, CELL_Z, 18.3), 'wrap'),
                  (cylx(-32.5, -32.2, y, CELL_Z, 17.0), 'steel'),
                  (cylx(31.4, 31.7, y, CELL_Z, 18.3), 'white'),
                  (cylx(31.7, 32.5, y, CELL_Z, 7.5), 'steel')]
    save('Cells_3x18650_in_BH-18650-B5BA016', parts)


# ---------------------------------------------------------------- master switch
def toggle_mts202():
    """SW4: CAX MTS202YB-10.8, DPDT toggle switch: body 12.8 x 11.5 mm, 8.9 mm high, 6 mm bushing, 3 mm lever
    with its tip 28.4 mm above the board, six flat pins 0.7 x 2.0 mm (4.7 mm apart along x, rows -/+2.4 in y).
    The lever moves along x and is drawn leaning to +x: on this board that is up, the position marked ON."""
    parts = [(box(-6.4, 6.4, -5.75, 5.75, 0.2, 8.3), 'blue'),
             (box(-6.4, 6.4, -5.75, 5.75, 8.3, 8.9), 'steel'),
             (cylz(0, 0, 6.0, 8.9, 17.6), 'steel'),
             (hexz(0, 0, 8.0, 8.9, 10.9), 'steel')]
    a = math.radians(12)
    pivot, tip = 13.0, 28.4
    length = (tip - 1.5 - pivot) / math.cos(a)
    d = cq.Vector(math.sin(a), 0, math.cos(a))
    lever = cq.Solid.makeCylinder(1.5, length, cq.Vector(0, 0, pivot), d)
    end = cq.Solid.makeSphere(1.5, cq.Vector(0, 0, pivot) + d * length)
    parts += [(lever.fuse(end), 'steel')]
    for x in (-4.7, 0.0, 4.7):
        for y in (-2.4, 2.4):
            parts.append((box(x - 0.35, x + 0.35, y - 1.0, y + 1.0, -3.5, 0.25), 'tin'))
    save('SW_Toggle_CAX_MTS202_DPDT', parts)


# ---------------------------------------------------------------- cavity filter
def filter_cf866():
    """FL1: sysmocom cf866.5-kt30, black anodised, 54 x 54 x 40 mm (45 mm over the tuning screws), two gold SMA
    sockets on the footprint's +y face, 32 mm apart, centres 26 mm above the base, ending 13 mm from the face;
    four M3 screws from the back of the board into the base, on 48 x 48 mm. Looks after the photo and the drawing
    in sysmocom's data sheet (v14): black lid screws round the edge, six tuning screws with nuts in two rows of
    three and three smaller ones between them, the white type label on the face to the left of the sockets
    (the -x face). That drawing is not to scale (its sockets are drawn 27 mm apart and dimensioned 32), so the
    screws' places are approximate; the dimensioned figures are the ones used."""
    body = cq.Workplane('XY').rect(54, 54).extrude(40).edges('|Z').chamfer(0.8).val()
    seam = box(-27, 27, -27, 27, 36.9, 37.1).cut(box(-26.8, 26.8, -26.8, 26.8, 36.8, 37.2))
    parts = [(cut(body, seam), 'anod')]
    for x in (-12.5, 12.5):                                                        # tuning screws with nuts
        for y in (-15.0, 1.5, 16.0):
            parts += [(cut(cylz(x, y, 4.0, 40.0, 45.0), box(x - 2.1, x + 2.1, y - 0.4, y + 0.4, 44.0, 45.1)), 'blackox'),
                      (hexz(x, y, 7.0, 40.0, 43.0), 'blackox')]
    for y in (-9.0, 3.0, 14.5):
        parts += [(cylz(0, y, 3.0, 40.0, 43.5), 'blackox'), (hexz(0, y, 5.5, 40.0, 42.2), 'blackox')]
    edge = (-23.0, -11.5, 0.0, 11.5, 23.0)                                         # lid screws, socket heads
    for x in edge:
        for y in edge:
            if abs(x) == 23.0 or abs(y) == 23.0:
                parts.append((cut(cylz(x, y, 5.0, 40.0, 42.8), hexz(x, y, 2.5, 41.2, 42.9)), 'blackox'))
    for x in (-16.0, 16.0):                                                        # SMA sockets
        parts += [(box(x - 6.35, x + 6.35, 27.0, 28.6, 26 - 6.35, 26 + 6.35), 'gold'),
                  (cut(cyly(x, 28.6, 40.0, 26.0, 6.3), cyly(x, 38.0, 40.1, 26.0, 4.6)), 'gold'),
                  (cyly(x, 37.0, 38.6, 26.0, 4.6), 'ptfe'),
                  (cut(cyly(x, 37.0, 39.3, 26.0, 1.4), cyly(x, 38.3, 39.4, 26.0, 0.9)), 'gold')]
        for dx in (-4.3, 4.3):
            for dz in (-4.3, 4.3):
                parts.append((cyly(x + dx, 28.6, 29.6, 26.0 + dz, 2.6), 'blackox'))
    parts.append((box(-27.06, -27.0, -21.0, 21.0, 9.0, 31.0), 'white'))               # type label
    for x in (-24.0, 24.0):                                                        # M3 screws from the back
        for y in (-24.0, 24.0):
            parts += [(cylz(x, y, 5.6, -BOARD - 2.2, -BOARD), 'steel'), (cylz(x, y, 2.9, -BOARD, 0.0), 'steel')]
    save('Sysmocom_cf866.5-kt30', parts)


# ---------------------------------------------------------------- mounting hardware
def screw_boss():
    """H1-H10: M3.5 x 6 screw into an enclosure boss (HQ011: "accept M3.5 x 6 mm"), pan head on the front."""
    head = cq.Workplane('XY').circle(3.4).extrude(2.5).faces('>Z').edges().fillet(0.9).val()
    save('Screw_M3.5x6_PanHead', [(cut(head, box(-0.5, 0.5, -2.2, 2.2, 1.5, 2.6), box(-2.2, 2.2, -0.5, 0.5, 1.5, 2.6)), 'steel'),
                                  (cylz(0, 0, 3.4, -6.0, 0.0), 'steel')])


def standoff_m3x8():
    """H11-H13: 8 mm M3 standoff under the board, standing on the enclosure floor, with its screw from the front."""
    head = cq.Workplane('XY').circle(2.8).extrude(2.2).faces('>Z').edges().fillet(0.7).val()
    save('Standoff_M3x8_under_board_with_screw', [
        (cut(head, box(-0.4, 0.4, -1.8, 1.8, 1.3, 2.3), box(-1.8, 1.8, -0.4, 0.4, 1.3, 2.3)), 'steel'),
        (cylz(0, 0, 2.9, -BOARD, 0.0), 'steel'),
        (hexz(0, 0, 5.5, -BOARD - 8.0, -BOARD), 'brass')])


# ---------------------------------------------------------------- expansion port XP (rev E: mainboard + modules)
XP_COLS = 12
XP_LIFT = 10.0       # a module's underside above the mainboard's front: the standoffs' length


def _xp_pins():
    """Pad positions of the 2 x 12 pattern, as tools/mkport.py: origin in the middle, 2.54 mm."""
    return [(-13.97 + 2.54 * c, y) for c in range(XP_COLS) for y in (-1.27, 1.27)]


def xp_header():
    """Module side: body on the front, posts 8.5 mm down through the board (6.9 mm below it), 3 mm tails up."""
    parts = [(rbox(-15.24, 15.24, -2.54, 2.54, 0.0, 2.54, 0.2), 'black')]
    for x, y in _xp_pins():
        parts.append((box(x - 0.32, x + 0.32, y - 0.32, y + 0.32, -8.5, 2.54 + 3.0), 'gold'))
    save('XP_Header_2x12_Through_Board', parts)


def xp_socket():
    """Mainboard side: 2 x 12 socket, 8.5 mm high, tails 3 mm through the board."""
    body = rbox(-15.24, 15.24, -2.54, 2.54, 0.0, 8.5, 0.2)
    for x, y in _xp_pins():
        body = body.cut(box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, 2.5, 8.6))
    parts = [(body, 'black')]
    for x, y in _xp_pins():
        parts.append((box(x - 0.32, x + 0.32, y - 0.32, y + 0.32, -3.0, 0.0), 'gold'))
        parts.append((box(x - 0.45, x + 0.45, y - 0.2, y + 0.2, 2.5, 7.9), 'gold'))
    save('XP_Socket_2x12_H8.5', parts)


def pem_pfk():
    """PEM PFK-M3-40 captive panel screw, drawn screwed in: retainer pressed into the 6.73 mm hole, knurled head
    7.92 mm, its top 9.1 mm above the board; M3 thread 6.4 mm below the board, into the standoff of the mainboard."""
    knurl = cq.Workplane('XY').polygon(24, 7.92).extrude(4.4).translate((0, 0, 4.7)).val()
    slot = box(-0.6, 0.6, -3.0, 3.0, 8.3, 9.2)
    save('PEM_PFK-M3-40', [(cylz(0, 0, 6.7, -BOARD, 0.6), 'steel'), (cylz(0, 0, 7.3, 0.0, 0.9), 'steel'), (cylz(0, 0, 4.6, 0.9, 4.7), 'steel'),
                           (cut(knurl, slot), 'steel'), (cylz(0, 0, 2.9, -BOARD - 6.4, -BOARD), 'steel')])


def _pan_under(parts, length):
    """An M3 pan head screw from the back of the mainboard, length under the head."""
    head = cq.Workplane('XY').circle(2.8).extrude(2.2).faces('<Z').edges().fillet(0.7).val().translate(cq.Vector(0, 0, -BOARD - 2.2))
    parts += [(head, 'steel'), (cylz(0, 0, 2.9, -BOARD, -BOARD + length), 'steel')]


def xp_standoff_guide():
    """Mainboard: M3 x 10 hexagonal standoff with an M3 x 25 screw from the back; 13.4 mm of thread stand out of it
    as the guide pin a module is threaded onto before its header reaches the socket."""
    parts = [(cut(hexz(0, 0, 5.5, 0.0, XP_LIFT), cylz(0, 0, 2.5, -0.1, XP_LIFT + 0.1)), 'brass')]
    _pan_under(parts, 25.0)
    save('XP_Standoff_M3x10_Guide', parts)


def xp_standoff_screw():
    """Mainboard: M3 x 10 hexagonal standoff held by an M3 x 4 screw from the back; the module's captive screw goes in
    from above and takes up to 6.8 mm of the thread."""
    parts = [(cut(hexz(0, 0, 5.5, 0.0, XP_LIFT), cylz(0, 0, 2.5, 3.0, XP_LIFT + 0.1)), 'brass')]
    _pan_under(parts, 4.0)
    save('XP_Standoff_M3x10_Screw', parts)


MODELS = [fuse_1812, inductor_lps4018, sht4x, tact_6x6x5, terminal_mx126, usbc_vertical, sim_nano, rak4630, gm02s,
          holder_3x18650, cells_3x18650, toggle_mts202, filter_cf866, screw_boss, standoff_m3x8,
          lambda: qfn('Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm', 3.5, 0.9, 4, 0.5, 0.25, 0.4),
          xp_header, xp_socket, pem_pfk, xp_standoff_guide, xp_standoff_screw]

if __name__ == '__main__':
    for m in MODELS:
        m()
