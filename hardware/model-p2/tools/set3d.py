"""Give the footprints of the P2 board and of the TwinOak library their 3D models.

    python tools/set3d.py            set them in the boards (p2-repeater and, where they exist, the three boards of the
                                     modular rev E) and in lib/TwinOak.pretty
    python tools/set3d.py --check    say what would change, write nothing (exit status 1 if anything would)

The one place where it is written down which model belongs to which footprint. It is needed because
  - the parts of the TwinOak library had no models (the models are in lib/TwinOak.3dshapes, made by tools/mk3d.py);
  - six of KiCad's own footprints point at a model that KiCad's library does not have (the footprint exists, the
    model was never drawn), so the part is missing in the 3D view: they get a model of ours, or the plain package
    model that KiCad does have;
  - the mounting holes get their screw, so that the heights in the enclosure can be seen.
A footprint's model list is replaced by the one given here; footprints not named here are left alone. Only the
(model ...) entries of the files change: nothing else in them is read or written, and the line ends stay as they
are. "Update footprints from library" in KiCad puts the library's model back: for KiCad's own footprints that is
the missing one, so run this script again afterwards. Do not run it while the board is open in KiCad.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = os.path.normpath(os.path.join(HERE, '..'))
BOARD = os.path.join(P2, 'p2-repeater', 'p2-repeater.kicad_pcb')
BOARDS = [os.path.join(P2, n, n + '.kicad_pcb') for n in ('p2-repeater', 'p2-mainboard', 'p2-module-lora', 'p2-module-lte')]
LIB = os.path.join(P2, 'lib', 'TwinOak.pretty')

OURS = '${KIPRJMOD}/../lib/TwinOak.3dshapes/'      # as the library tables: beside the project folder
KICAD = '${KICAD10_3DMODEL_DIR}/'

# footprint (library:name) -> its models, in the order KiCad lists them
MODELS = {
    # the TwinOak library
    'TwinOak:BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650': [OURS + 'BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650.step',
                                                              OURS + 'Cells_3x18650_in_BH-18650-B5BA016.step'],
    'TwinOak:ESP32-S3-WROOM-1_EdgeAntenna_NoVias': [KICAD + 'RF_Module.3dshapes/ESP32-S3-WROOM-1.step'],
    'TwinOak:RAK4630': [OURS + 'RAK4630.step'],
    'TwinOak:SIM_Nano_SHOUHAN_7P_H1.37': [OURS + 'SIM_Nano_SHOUHAN_7P_H1.37.step'],
    'TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM': [OURS + 'SW_Push_Kinghelm_KH-6X6X5H-STM.step'],
    'TwinOak:SW_Toggle_CAX_MTS202_DPDT': [OURS + 'SW_Toggle_CAX_MTS202_DPDT.step'],
    'TwinOak:Sequans_GM02S_LGA-120_16.3x17.0mm': [OURS + 'Sequans_GM02S_LGA-120_16.3x17.0mm.step'],
    'TwinOak:Sysmocom_cf866.5-kt30_Mount': [OURS + 'Sysmocom_cf866.5-kt30.step'],
    'TwinOak:Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm': [OURS + 'Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm.step'],
    'TwinOak:USB_C_Receptacle_HRO_TYPE-C-31-D-16_Vertical_THT': [OURS + 'USB_C_Receptacle_HRO_TYPE-C-31-D-16_Vertical_THT.step'],
    # the expansion port of rev E (tools/mkport.py writes the same entries into the footprints it makes)
    'TwinOak:XP_Port_Module_2x12': [OURS + 'XP_Header_2x12_Through_Board.step'],
    'TwinOak:XP_Port_Mainboard_2x12': [OURS + 'XP_Socket_2x12_H8.5.step'],
    'TwinOak:PEM_PFK-M3-40': [OURS + 'PEM_PFK-M3-40.step'],
    'TwinOak:XP_Standoff_M3x10_Guide': [OURS + 'XP_Standoff_M3x10_Guide.step'],
    'TwinOak:XP_Standoff_M3x10_Screw': [OURS + 'XP_Standoff_M3x10_Screw.step'],
    # KiCad's footprints whose own model does not exist in KiCad 10's library
    'Fuse:Fuse_1812_4532Metric': [OURS + 'Fuse_1812_4532Metric.step'],
    'Inductor_SMD:L_Coilcraft_LPS4018': [OURS + 'L_Coilcraft_LPS4018.step'],
    'Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad': [OURS + 'Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad.step'],
    'TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm': [OURS + 'TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm.step'],
    'Package_SON:Texas_DRC0010J': [KICAD + 'Package_SON.3dshapes/VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm.step'],
    'Package_DFN_QFN:Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm': [KICAD + 'Package_DFN_QFN.3dshapes/QFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm.step'],
    # mounting: screws into the enclosure's bosses (H1-H10), standoffs under the holders (H11-H13)
    'MountingHole:MountingHole_4.3mm_M4_Pad': [OURS + 'Screw_M3.5x6_PanHead.step'],
    'MountingHole:MountingHole_3.2mm_M3_Pad': [OURS + 'Standoff_M3x8_under_board_with_screw.step'],
}


def model_block(path, tab):
    """A model entry as KiCad 10 writes it, at the indentation tab."""
    t = '%s(model "%s"\n' % (tab, path)
    for key, val in (('offset', '0 0 0'), ('scale', '1 1 1'), ('rotate', '0 0 0')):
        t += '%s\t(%s\n%s\t\t(xyz %s)\n%s\t)\n' % (tab, key, tab, val, tab)
    return t + '%s)\n' % tab


def paths_of(block):
    return re.findall(r'^\t*\(model "([^"]*)"', block, re.M)


def set_models(block, paths, tab):
    """block: the text of one footprint, from its "(footprint" line to its closing line. Its model entries are
    taken out and the given ones put in before the closing line."""
    block = re.sub(r'^%s\(model "[^\n]*\n(?:(?!%s\)\n)[^\n]*\n)*%s\)\n' % (tab, tab, tab), '', block, flags=re.M)
    i = block.rindex('\n', 0, len(block) - 1) + 1            # start of the closing line
    return block[:i] + ''.join(model_block(p, tab) for p in paths) + block[i:]


def board(path=BOARD, check=False):
    raw = open(path, 'rb').read()
    crlf = b'\r\n' in raw
    t = raw.decode('utf-8').replace('\r\n', '\n')
    out, pos, changed = [], 0, []
    for m in re.finditer(r'^\t\(footprint "([^"]+)"\n(?:(?!\t\)\n)[^\n]*\n)*\t\)\n', t, re.M):
        want = MODELS.get(m.group(1))
        if want is None or paths_of(m.group(0)) == want:
            continue
        ref = re.search(r'\(property "Reference" "([^"]*)"', m.group(0)).group(1)
        changed.append((ref, m.group(1)))
        out.append(t[pos:m.start()] + set_models(m.group(0), want, '\t\t'))
        pos = m.end()
    out.append(t[pos:])
    new = ''.join(out)
    if changed and not check:
        open(path, 'wb').write((new.replace('\n', '\r\n') if crlf else new).encode('utf-8'))
    return changed


def library(folder=LIB, check=False):
    changed = []
    for f in sorted(os.listdir(folder)):
        want = MODELS.get('TwinOak:' + f[:-len('.kicad_mod')]) if f.endswith('.kicad_mod') else None
        if want is None:
            continue
        raw = open(os.path.join(folder, f), 'rb').read()
        crlf = b'\r\n' in raw
        t = raw.decode('utf-8').replace('\r\n', '\n')
        if paths_of(t) == want:
            continue
        changed.append(f)
        if not check:
            new = set_models(t, want, '\t')
            open(os.path.join(folder, f), 'wb').write((new.replace('\n', '\r\n') if crlf else new).encode('utf-8'))
    return changed


if __name__ == '__main__':
    check = '--check' in sys.argv
    boards = [p for p in BOARDS if os.path.exists(p)]
    for p in boards:
        lock = os.path.join(os.path.dirname(p), '~' + os.path.basename(p) + '.lck')
        if os.path.exists(lock) and not check:
            sys.exit('the board is open in KiCad (%s): close it first' % os.path.basename(lock))
    n = 0
    for p in boards:
        b = board(p, check=check)
        n += len(b)
        for ref, fp in sorted(b):
            print('%-16s %-5s %s' % (os.path.basename(os.path.dirname(p)), ref, fp))
    l = library(check=check)
    for f in l:
        print('library  %s' % f)
    print('%s: %d footprints of %d boards, %d of the library' % ('would change' if check else 'changed', n, len(boards), len(l)))
    sys.exit(1 if check and (n or l) else 0)
