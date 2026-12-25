"""Build model-p2/lib: the P1 TwinOak library plus the parts P2 adds."""
import sys,os,shutil,re,uuid
sys.path.insert(0,os.path.dirname(__file__))
import sx,symlib
W='/opt/kc/root/work'; P1=W+'/p1'; P2=W+'/p2'
def U(s): return str(uuid.uuid5(uuid.UUID('6f0b6f2e-0f5c-4f43-9a55-70d2a1b2c3d4'),s))
EFF='(effects (font (size 1.27 1.27)))'
def box_symbol(name,units,ref='U',descr='',fp='',ds=''):
    """units: list of dict(left=[(num,name)],right=[(num,name)]) -> symbol text"""
    out=['\t(symbol "%s"\n\t\t(pin_names (offset 1.016))\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)'%name]
    out.append('\t\t(property "Reference" "%s" (at 0 2.54 0) %s)'%(ref,EFF))
    out.append('\t\t(property "Value" "%s" (at 0 0 0) %s)'%(name,EFF))
    out.append('\t\t(property "Footprint" "%s" (at 0 0 0) (hide yes) %s)'%(fp,EFF))
    out.append('\t\t(property "Datasheet" "%s" (at 0 0 0) (hide yes) %s)'%(ds,EFF))
    out.append('\t\t(property "Description" "%s" (at 0 0 0) (hide yes) %s)'%(descr,EFF))
    for ui,u in enumerate(units,1):
        L=u.get('left',[]); R=u.get('right',[])
        n=max(len(L),len(R)); h=(n+1)*2.54
        wl=max([len(x[1]) for x in L]+[1]); wr=max([len(x[1]) for x in R]+[1])
        w=round(((wl+wr)*1.27*0.75+7.62)/2.54+0.5)*2.54
        w=max(w,15.24); hw=round(w/2/2.54)*2.54
        top=round(h/2/2.54)*2.54
        out.append('\t\t(symbol "%s_%d_1"'%(name,ui))
        out.append('\t\t\t(rectangle (start %.2f %.2f) (end %.2f %.2f) (stroke (width 0.254) (type default)) (fill (type background)))'%(-hw,top,hw,top-h))
        for i,(num,nm) in enumerate(L):
            y=top-2.54*(i+1)
            out.append('\t\t\t(pin passive line (at %.2f %.2f 0) (length 2.54) (name "%s" %s) (number "%s" %s))'%(-hw-2.54,y,nm,EFF,num,EFF))
        for i,(num,nm) in enumerate(R):
            y=top-2.54*(i+1)
            out.append('\t\t\t(pin passive line (at %.2f %.2f 180) (length 2.54) (name "%s" %s) (number "%s" %s))'%(hw+2.54,y,nm,EFF,num,EFF))
        out.append('\t\t)')
    out.append('\t\t(embedded_fonts no)\n\t)')
    return '\n'.join(out)
# ---------------- symbols
GM_NAMES={1:'GND',2:'GPIO9/SPI_CLK',3:'GPIO7/SPI_SDI',4:'GPIO8/SPI_SDO',5:'GPIO10/SPI_CS1',6:'GND',7:'GPIO11/SPI_CS2',8:'1V8',9:'GPIO33/TX_IND',10:'GPIO34/ANT_TUNE0',11:'GPIO35/ANT_TUNE1',12:'GPIO1/STATUS_LED',13:'GPIO2/PS_STATUS',14:'GPIO28/DTR0',15:'RESERVED',16:'RING0',17:'RESERVED',18:'GPIO32/PWM1',19:'GPIO31/PWM0',20:'RES/FFF_FFH',21:'GPIO21/CTS3',22:'GPIO20/RXD3',23:'GPIO22/RTS3',24:'GPIO19/TXD3',25:'GPIO18/RTS2',26:'GPIO16/RXD2',27:'GPIO17/CTS2',28:'GPIO15/TXD2',29:'RTS1',30:'RXD1',31:'CTS1',32:'TXD1',33:'RTS0',34:'GPIO13/RXD0',35:'GPIO14/CTS0',36:'GPIO12/TXD0',37:'GND',38:'GND',39:'GPIO25/SIM1_IO',40:'GPIO26/SIM1_CLK',41:'GPIO27/SIM1_RSTN',42:'SIM0_CLK',43:'SIM0_RSTN',44:'SIM0_IO',45:'SIM0_DETECT',46:'RESETN',47:'WAKE1',48:'WAKE0',49:'WAKE2',50:'GND',51:'GND',52:'GND',53:'RESERVED',54:'GND',55:'WAKE3',56:'GND',57:'WAKE4',58:'GND',59:'GND',60:'VBAT',61:'GND',62:'VBAT',63:'VBAT',64:'GND',65:'GND',66:'JTAG_TMS',67:'JTAG_TDI',68:'JTAG_TDO',69:'JTAG_TCK',70:'JTAG_TRSTN',71:'GND',72:'ADC',73:'SIM0_VCC',74:'RESERVED',75:'RESERVED',76:'RESERVED',77:'RESERVED',90:'LTE_ANT',94:'GNSS_RF(SP)',95:'GPIO23/I2C_SDA',96:'GPIO4/PCM_CLK',97:'GPIO24/I2C_SCL',98:'GPIO3/PCM_RXD',99:'GPIO5/PCM_FS',100:'GPIO6/PCM_TXD'}
for n in list(range(78,90))+[91,92,93]+list(range(101,121)): GM_NAMES[n]='GND'
assert len(GM_NAMES)==120
gnd=[n for n in range(1,121) if GM_NAMES[n]=='GND']
left=[60,62,63,46,48,36,34,33,35,32,30,29,31,28,26,13,20,66,67,68,69,70]
right=[90,94,8,73,43,42,44,45,72,14]
rest=[n for n in range(1,121) if n not in gnd+left+right]
u1=dict(left=[(str(n),GM_NAMES[n]) for n in left]+[(str(n),GM_NAMES[n]) for n in rest[:len(rest)//2]],right=[(str(n),GM_NAMES[n]) for n in right]+[(str(n),GM_NAMES[n]) for n in rest[len(rest)//2:]])
u2=dict(left=[(str(n),'GND') for n in gnd[:25]],right=[(str(n),'GND') for n in gnd[25:]])
syms=[]
syms.append(box_symbol('GM02S',[u1,u2],descr='Sequans Monarch 2 GM02S LTE-M/NB-IoT module, LGA-120 16.3x17 mm. Pin compatible with the GM02SP (pad 94 is the GNSS input on the SP; left open here). Pads as on the Walter schematic v1.6 and JLCPCB C48868554',fp='TwinOak:Sequans_GM02S_LGA-120_16.3x17.0mm',ds='https://sequans.com/products/monarch-2-gm02s/'))
syms.append(box_symbol('NanoSIM_7P_CD',[dict(left=[('C1','VCC'),('C2','RST'),('C3','CLK'),('C7','I/O'),('C6','VPP')],right=[('C5','GND'),('CD','CD'),('8','SH'),('9','SH'),('10','SH'),('11','SH')])],ref='J',descr='Nano SIM holder with card-detect contact, SHOU HAN NANO SIM 7P H1.37 (JLCPCB C7529384)',fp='TwinOak:SIM_Nano_SHOUHAN_7P_H1.37'))
# master switch SW4 (20 Dec 2026): DPDT toggle switch, used as a double-pole on/off switch. Pins 1, 2, 4, 5 on the left
# in the order of the connector J2 it replaces (so that the sheet's wires meet them), 3 and 6 (the open throws) on the
# right and of the type "not connected"
_sw=box_symbol('SW_DPDT_Toggle',[dict(left=[('1','ON A'),('2','COM A'),('4','ON B'),('5','COM B')],right=[('3','OFF A'),('6','OFF B')])],ref='SW',
               descr='DPDT toggle switch used as a double-pole on/off switch: COM A to ON A and COM B to ON B in the ON position; the OFF throws are not connected. CAX MTS202YB-10.8 (LCSC C56132233)',
               fp='TwinOak:SW_Toggle_CAX_MTS202_DPDT')
_sw,_k=re.subn(r'\(pin passive line (\(at [-0-9.]+ [-0-9.]+ 180\) \(length 2.54\) \(name "OFF [AB]")',r'(pin no_connect line \1',_sw); assert _k==2
syms.append(_sw)
# NMOS SO-8 from connector board B's cached symbols
nm=symlib.get('solar_charger:NMOS_SOIC8',{'solar_charger':P1+'/connector-board-b/connector-board-b.kicad_sch'})
nm[1]=sx.Q('NMOS_SOIC8')
for sub in sx.find(nm,'symbol'):
    sub[1]=sx.Q(sub[1].replace('solar_charger:','')) 
nm_txt='\t'+sx.dump(nm,1)
usb=symlib.get('adapter:USB_C_Receptacle_USB2.0',{'adapter':P1+'/adapter-rak4630/rak4630-adapter.kicad_sch'})
usb[1]=sx.Q('USB_C_Receptacle_USB2.0_S1')
for sub in sx.find(usb,'symbol'):
    sub[1]=sx.Q(sub[1].replace('adapter:','').replace('USB_C_Receptacle_USB2.0','USB_C_Receptacle_USB2.0_S1'))
src=open(P1+'/lib/TwinOak.kicad_sym',encoding='utf-8').read().replace('\r\n','\n').rstrip()
assert src.endswith(')')
body=src[:-1].rstrip()
keep_drop=['Platform_interface','Platform_LoRa','Platform_LTE','8-215570-0','DPT_Walter','WiFi_LoRa_32_V3','LM66100','RV-3028-C7']
# drop P1-only symbols by parsing
root=sx.parse(src)
kept=[s for s in sx.find(root,'symbol') if s[1] not in keep_drop]
hdr=[x for x in root if not (isinstance(x,list) and x and x[0]=='symbol')]
txt='(kicad_symbol_lib\n'+''.join('\t'+sx.dump(x,1)+'\n' for x in hdr[1:])
txt+=''.join('\t'+sx.dump(s,1)+'\n' for s in kept)
txt+='\n'.join(syms)+'\n'+nm_txt+'\n)\n'
# Symbols edited by hand in KiCad's symbol editor (20 Dec 2026: SW_DPDT_Toggle redrawn; BQ24650 copied from KiCad's
# Battery_Management library and redrawn; 21 Dec: BQ297xy and the USB-C receptacle the same way) are taken from the library as it stands, not built here, so that running
# this script does not undo the edits. A symbol listed here and missing from the library is an error.
HAND_EDITED=['SW_DPDT_Toggle','BQ24650','BQ297xy','USB_C_Receptacle_USB2.0_16P','GM02S']
def _block(t,name):
    m=re.search(r'\n\t\(symbol "%s"\n'%re.escape(name),t)
    if not m: return None
    e=t.index('\n\t)\n',m.start()+1)+4; return m.start()+1,e
_old=open(P2+'/lib/TwinOak.kicad_sym',encoding='utf-8').read().replace('\r\n','\n') if os.path.exists(P2+'/lib/TwinOak.kicad_sym') else ''
for _n in HAND_EDITED:
    _o=_block(_old,_n); assert _o,('hand-edited symbol missing from lib/TwinOak.kicad_sym',_n)
    _b=_old[_o[0]:_o[1]]; _p=_block(txt,_n)
    if _p: txt=txt[:_p[0]]+_b+txt[_p[1]:]
    else: _e=txt.rindex('\n)'); txt=txt[:_e+1]+_b+txt[_e+1:]
open(P2+'/lib/TwinOak.kicad_sym','w',encoding='utf-8').write(txt)
print('symbols kept from P1:',[s[1] for s in kept],'+ GM02S NanoSIM_7P_CD NMOS_SOIC8')
# ---------------- footprints
for f in ['RAK4630','SW_Push_Kinghelm_KH-6X6X5H-STM','Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm','BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650']:
    t=open(P1+'/lib/TwinOak.pretty/%s.kicad_mod'%f,encoding='utf-8').read().replace('\r\n','\n')
    if f.startswith('BatteryHolder'):
        # P2: no optional M2.5 screw holes under the holder floor (rev B: they would have landed under the parts on the
        # other side; rev C: the screw heads would sit under the board, against the enclosure floor)
        t=re.sub(r'\t\(pad "" np_thru_hole circle\s*\(at [-0-9.]+ [-0-9.]+\)\s*\(size 3 3\)[^\n]*\n(?:\t\t[^\n]*\n)*?\t\)\n','',t)
        # P2 from 20 Dec 2026: ONE peg hole, where the holder has its one locating peg, so that the holder goes on one way
        # only and the assembler is not left to choose (P1's battery module has holes at all four mirror positions, and
        # JLCPCB held that order to ask which way round). The peg, from MYOUNG's data sheet (third-angle views:
        # bottom view, end view and front view agree): 1.5 mm, 36.00 mm from the centre along the cells and 25.85 mm
        # across, at the upper left when the holder is seen from above as this footprint is drawn = beside pad 1.
        # JLCPCB's own footprint for C19184086 has its hole at the same corner, and this footprint has its origin, pad
        # numbers and 0 degree orientation, so no rotation offset.
        PEG=(-36.0,-25.85)
        n0=t.count('np_thru_hole')
        for (hx,hy) in ((-36,25.85),(36,-25.85),(36,25.85)):
            t,k=re.subn(r'\t\(pad "" np_thru_hole circle\s*\(at %s %s\)\s*\(size 1\.8 1\.8\)[^\n]*\n(?:\t\t[^\n]*\n)*?\t\)\n'%(re.escape('%g'%hx),re.escape('%g'%hy)),'',t)
            assert k==1,(hx,hy,k)
        assert t.count('np_thru_hole')==1 and n0==4 and '(at -36 -25.85)' in t
        d0=t[t.index('(descr "')+8:t.index('")',t.index('(descr "'))]
        d1=('MYOUNG BH-18650-B5BA016 (LCSC C19184086): SMT holder for three 18650 cells, 18.5 mm pitch, one pair of contacts per cell. '
            'Body 77.6 x 56.8 mm, 14.8 mm high; a fitted cell stands about 20 mm above the board. Odd pads = left ends, even pads = right ends. '
            'Origin, pad numbers and 0 degree orientation as in the LCSC/EasyEDA footprint. One 1.8 mm hole for the holder\'s one locating peg '
            '(1.5 mm, 36.00 / 25.85 mm from the centre, beside pad 1): the holder fits one way round only. No screw holes under the holder floor.')
        t=t.replace(d0,d1); assert d1 in t
        def circ(layer,r,w,tag,fill='no'):
            return ('\t(fp_circle\n\t\t(center %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width %g)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill %s)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)\n'
                    %(PEG[0],PEG[1],PEG[0]+r,PEG[1],w,fill,layer,U('holder-peg '+tag)))
        # where the peg is: a ring round its hole on the silkscreen (seen before the holder is on), a dot outside the
        # body at that corner (seen with the holder on), and the peg itself on the fabrication layer
        mark=circ('F.SilkS',1.6,0.15,'ring')+circ('F.Fab',0.75,0.1,'peg')
        mark+=('\t(fp_circle\n\t\t(center -40.2 -27.6)\n\t\t(end -39.85 -27.6)\n\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.SilkS")\n\t\t(uuid "%s")\n\t)\n'%U('holder-peg dot'))
        i=t.index('\t(pad "" np_thru_hole'); t=t[:i]+mark+t[i:]
    open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%f,'w',encoding='utf-8').write(t)
# test pad without courtyard: rev B's modem service pads sat on the back under the (unfitted) holder BT2, flat under its
# floor. Rev C has them on the front; the footprint stays because the schematic names it.
_t=open('/opt/kc/root/usr/share/kicad/footprints/TestPoint.pretty/TestPoint_Pad_D1.5mm.kicad_mod' if os.path.exists('/opt/kc/root/usr') else '/usr/share/kicad/footprints/TestPoint.pretty/TestPoint_Pad_D1.5mm.kicad_mod',encoding='utf-8').read()
_t=re.sub(r'\t\(fp_circle\s*\(center[^\n]*\n(?:\t\t[^\n]*\n)*?\t\t\(layer "F.CrtYd"\)\n(?:\t\t[^\n]*\n)*?\t\)\n','',_t)
assert 'CrtYd' not in _t
_t=_t.replace('"TestPoint_Pad_D1.5mm"','"TestPoint_Pad_D1.5mm_NoCourtyard"',1).replace('(descr "','(descr "No courtyard (P2: may lie under the battery holder). ',1)
open(P2+'/lib/TwinOak.pretty/TestPoint_Pad_D1.5mm_NoCourtyard.kicad_mod','w',encoding='utf-8').write(_t)
def fp_head(name,descr,tags,attr,refy,valy):
    return ('(footprint "%s"\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(layer "F.Cu")\n\t(descr "%s")\n\t(tags "%s")\n'
     '\t(property "Reference" "REF**" (at 0 %.2f 0) (layer "F.SilkS") (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n'
     '\t(property "Value" "%s" (at 0 %.2f 0) (layer "F.Fab") (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n'
     '\t(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n'
     '\t(property "Description" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n'
     '\t(attr %s)\n')%(name,descr,tags,refy,U(name+'r'),name,valy,U(name+'v'),U(name+'d'),U(name+'e'),attr)
def line(x1,y1,x2,y2,layer,w=0.12): return '\t(fp_line (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (layer "%s") (uuid "%s"))\n'%(x1,y1,x2,y2,w,layer,U('%s%s%s%s%s'%(x1,y1,x2,y2,layer)))
def rect(x1,y1,x2,y2,layer,w=0.12): return '\t(fp_rect (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n'%(x1,y1,x2,y2,w,layer,U('r%s%s%s%s%s'%(x1,y1,x2,y2,layer)))
def circ(x,y,r,layer,w=0.12,fill='yes'): return '\t(fp_circle (center %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (fill %s) (layer "%s") (uuid "%s"))\n'%(x,y,x+r,y,w,fill,layer,U('c%s%s%s%s'%(x,y,r,layer)))
def smd(num,x,y,w,h,name): return '\t(pad "%s" smd rect (at %.3f %.3f) (size %.3f %.3f) (layers "F.Cu" "F.Mask" "F.Paste") (uuid "%s"))\n'%(num,x,y,w,h,U(name+'p%s%s%s'%(num,x,y)))
# GM02SP
N='Sequans_GM02S_LGA-120_16.3x17.0mm'
t=fp_head(N,'Sequans Monarch 2 GM02S/GM02SP LGA-120, body 16.3 x 17.0 x 1.85 mm, 0.8 mm pitch staggered double row, pads 0.5 x 0.7 mm, 20 centre ground pads 0.8 x 0.8 mm. Pad positions from the JLCPCB/EasyEDA footprint LGA-120_L17.0-W16.3_GM02SP-GP02RBAQRF (C48868554), agreeing with the pad and pitch values of Sequans data sheet rev 12, table 26. Check against the land pattern of the current data sheet before ordering.','LTE-M NB-IoT modem LGA Sequans GM02S GM02SP','smd',-9.6,9.6)
pads=[]
for i,n in enumerate([1,2,3,4,6,8,10,12,14,16,18,19,20]): pads.append((n,-4.8+0.8*i,-6.7,0.5,0.7))
for i,n in enumerate([5,7,9,11,13,15,17]): pads.append((n,-2.4+0.8*i,-5.7,0.5,0.7))
pads.append((21,5.8,-6.0,0.7,0.5)); pads.append((50,5.8,6.0,0.7,0.5))
for k in range(14): pads.append((22+2*k,5.8,-5.2+0.8*k,0.7,0.5)); pads.append((23+2*k,4.8,-5.2+0.8*k,0.7,0.5))
for i,n in enumerate([51,52,53,54,56,58,60,62,64,66,68,69,70]): pads.append((n,4.8-0.8*i,6.7,0.5,0.7))
for i,n in enumerate([55,57,59,61,63,65,67]): pads.append((n,2.4-0.8*i,5.7,0.5,0.7))
pads.append((71,-5.8,6.0,0.7,0.5)); pads.append((100,-5.8,-6.0,0.7,0.5))
for k in range(14): pads.append((72+2*k,-5.8,5.2-0.8*k,0.7,0.5)); pads.append((73+2*k,-4.8,5.2-0.8*k,0.7,0.5))
for r in range(5):
    for c in range(4): pads.append((101+r*4+c,-1.85+1.2*c,-2.25+1.2*r,0.8,0.8))
assert sorted(p[0] for p in pads)==list(range(1,121))
for p in sorted(pads): t+=smd(p[0],p[1],p[2],p[3],p[4],N)
bx,by=8.15,8.5
t+=rect(-bx,-by,bx,by,'F.Fab',0.1)+rect(-bx-0.25,-by-0.25,bx+0.25,by+0.25,'F.CrtYd',0.05)
for sx_,sy_ in [(-1,-1),(1,-1),(-1,1),(1,1)]:
    t+=line(sx_*(bx+0.12),sy_*(by+0.12),sx_*(bx-1.2),sy_*(by+0.12),'F.SilkS')+line(sx_*(bx+0.12),sy_*(by+0.12),sx_*(bx+0.12),sy_*(by-1.2),'F.SilkS')
t+=circ(-bx-0.7,-by-0.1,0.2,'F.SilkS')+circ(-bx+0.8,-by+0.8,0.3,'F.Fab',0.1,'no')
t+='\t(embedded_fonts no)\n)\n'
open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%N,'w').write(t)
# Nano SIM
N='SIM_Nano_SHOUHAN_7P_H1.37'
t=fp_head(N,'Nano SIM holder with card-detect contact, SHOU HAN NANO SIM 7P H1.37, JLCPCB C7529384. Pads and peg holes from the JLCPCB/EasyEDA footprint SIM-SMD_NANO-SIM-7P-H1.37; not checked against a part.','nano SIM card holder detect','smd',-8.6,9.0)
for num,x,w in [('C3',-4.83,0.8),('C7',-3.56,0.8),('C2',-2.29,0.8),('C6',-1.02,0.8),('C1',0.25,0.8),('C5',1.52,0.7),('CD',2.47,0.7)]: t+=smd(num,x,-6.74,w,1.138,N)
for num,x,y in [('8',6.5,-5.26),('9',-6.5,-5.26),('10',-6.5,6.74),('11',6.5,6.74)]: t+=smd(num,x,y,0.7,2.4,N)
for x in (-5.0,3.5): t+='\t(pad "" np_thru_hole circle (at %.3f 5.49) (size 0.8 0.8) (drill 0.8) (layers "*.Cu" "*.Mask") (uuid "%s"))\n'%(x,U(N+'h%s'%x))
t+=rect(-6.15,-6.23,6.15,7.49,'F.Fab',0.1)+rect(-7.1,-7.6,7.1,8.2,'F.CrtYd',0.05)
t+=line(-6.15,-3.8,-6.15,5.3,'F.SilkS')+line(6.15,-3.8,6.15,5.3,'F.SilkS')+line(-5.6,7.6,5.6,7.6,'F.SilkS')
t+='\t(embedded_fonts no)\n)\n'
open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%N,'w').write(t)
import mkfp_esp32; mkfp_esp32.build(P2+'/lib/TwinOak.pretty')
print(sorted(os.listdir(P2+'/lib/TwinOak.pretty')))
# ---------------- vertical USB-C, through-hole (P2 rev B, 12 Dec 2026)
# Korean Hroparts TYPE-C-31-D-16 series (D-16B: 10.0 mm above the board), LCSC C22464500. All 12 contacts and the 4 shell
# legs are through-hole with 1.5-2.2 mm long legs, so the part suits a 1.6 mm board (the 6.4 mm SMD types used on P1
# have 0.95 mm legs and are drawn for 0.8 mm boards). Land pattern from the HRO drawing (2023-10-27), top view:
# 8 round pins hole 0.50 / pad 0.80 at x -1.5..1.5 (1.0 pitch), y -/+0.825 (rows 1.65 apart, measured off the drawing);
# 4 oval pins hole 0.50 x 0.70 / pad 0.80 x 1.00 at x -3.5, -2.5, 2.5, 3.5, y 0; 4 shell slots hole 1.30 x 0.60 /
# pad 1.80 x 1.00 at x -/+4.225, y -/+1.43. A combined contact (A1/B12, A4/B9, A9/B4, A12/B1) gets two stacked pads.
def tht(num,x,y,w,h,dw,dh,name,shape='oval'):
    drill=('(drill %.3f)'%dw) if abs(dw-dh)<1e-6 else ('(drill oval %.3f %.3f)'%(dw,dh))
    return '\t(pad "%s" thru_hole %s (at %.3f %.3f) (size %.3f %.3f) %s (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "%s"))\n'%(num,shape,x,y,w,h,drill,U(name+'t%s%s%s'%(num,x,y)))
N='USB_C_Receptacle_HRO_TYPE-C-31-D-16_Vertical_THT'
t=fp_head(N,'USB-C receptacle, USB 2.0, vertical (plug from above), all through-hole: Korean Hroparts TYPE-C-31-D-16 series (D-16B 10.0 mm high, LCSC C22464500; D-16A 9.3 mm). Land pattern from the HRO drawing of 2023-10-27; row spacing measured off the drawing. Suits 1.6 mm boards (legs 1.5-2.2 mm).','USB C Type-C receptacle vertical through-hole HRO TYPE-C-31-D-16','through_hole',-3.6,3.6)
P=[]
for i,(a,b) in enumerate([('A5','B8'),('A6','B7'),('A7','B6'),('A8','B5')]):
    x=-1.5+i
    P.append(tht(a,x,-0.825,0.8,0.8,0.5,0.5,N,'circle')); P.append(tht(b,x,0.825,0.8,0.8,0.5,0.5,N,'circle'))
for x,nums in [(-3.5,('A1','B12')),(-2.5,('A4','B9')),(2.5,('A9','B4')),(3.5,('A12','B1'))]:
    for n in nums: P.append(tht(n,x,0,0.8,1.0,0.5,0.7,N))
for sx_ in (-1,1):
    for sy_ in (-1,1): P.append(tht('SH',sx_*4.225,sy_*1.43,1.8,1.0,1.3,0.6,N))
t+=''.join(P)
t+=rect(-6.0,-2.5,6.0,2.5,'F.Fab',0.1)+rect(-4.17,-1.58,4.17,1.58,'F.Fab',0.1)+rect(-6.25,-2.75,6.25,2.75,'F.CrtYd',0.05)
t+=line(-6.12,-2.62,6.12,-2.62,'F.SilkS')+line(-6.12,2.62,6.12,2.62,'F.SilkS')+line(-6.12,-2.62,-6.12,-2.0,'F.SilkS')+line(6.12,-2.62,6.12,-2.0,'F.SilkS')+line(-6.12,2.62,-6.12,2.0,'F.SilkS')+line(6.12,2.62,6.12,2.0,'F.SilkS')
t+=circ(-4.3,-0.2,0.15,'F.SilkS')
t+='\t(embedded_fonts no)\n)\n'
open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%N,'w').write(t)
# ---------------- master switch SW4: CAX MTS202YB-10.8 toggle switch, DPDT ON-ON (LCSC C56132233; 20 Dec 2026)
# From CAX's drawing (C56132233.pdf on LCSC): body 12.8 x 11.5 mm, 8.9 mm high, bushing 6 mm, lever 3 mm across and
# 28.4 mm above the board; six flat PC pins 0.7 x 2.0 mm in two rows: 4.7 mm apart along a row (9.4 mm over three),
# rows 4.8 mm apart, the 2.0 mm side across the rows. Circuit diagram: pins 1-2-3 one pole, 4-5-6 the other, 2 and 5
# the commons. The lever moves along the rows (the 24 degree view is the one with three pins in a row). Slotted
# holes 1.1 x 2.5 mm across the rows. JLCPCB solders it as a wave-soldered through-hole part.
N='SW_Toggle_CAX_MTS202_DPDT'
t=fp_head(N,'Toggle switch DPDT ON-ON, CAX MTS202YB-10.8 (LCSC C56132233): body 12.8 x 11.5 mm, lever 28.4 mm above the board, moving along the pin rows. Pins 4.7 mm apart in a row, rows 4.8 mm apart, 0.7 x 2.0 mm flat pins in 1.1 x 2.5 mm slots. 1-2-3 and 4-5-6 are the poles, 2 and 5 the commons. Pin 1 upper left.',
          'switch toggle DPDT MTS-202 CAX','through_hole',-7.0,7.0)
for i,x in enumerate((-4.7,0.0,4.7)):
    t+=tht(str(i+1),x,-2.4,1.8,3.2,1.1,2.5,N)+tht(str(i+4),x,2.4,1.8,3.2,1.1,2.5,N)
t+=rect(-6.4,-5.75,6.4,5.75,'F.Fab',0.1)+circ(0,0,3.0,'F.Fab',0.1,'no')+circ(0,0,1.5,'F.Fab',0.1,'no')+rect(-6.65,-6.0,6.65,6.0,'F.CrtYd',0.05)
t+=rect(-6.52,-5.87,6.52,5.87,'F.SilkS')+circ(-7.2,-2.4,0.25,'F.SilkS')
t+='\t(embedded_fonts no)\n)\n'
open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%N,'w').write(t)
# ---------------- cavity filter on the board (P2 rev C, 20 Dec 2026)
# sysmocom cf866.5-kt30, 863-870 MHz, from its data sheet ("Dimensions"): body 54 x 54 mm, 40 mm high (45 mm with the
# tuning screws), four M3 threads in the base on a 48 x 48 mm square, two SMA sockets on one face, 32 mm apart and
# 11 mm from the corners, their centres 26 mm above the base. The footprint is the body and the four screw holes
# (screws from the back of the board into the filter); the SMA face is the footprint's +y side. The sockets and what
# plugs into them are 26 mm above the board, so only the body is courtyard. Under the body, and for 1.5 mm around it
# (the body sits where its screws let it, and solder mask is no insulation against its edge), the front copper may
# only be a pour: no tracks and no vias against the metal base.
N='Sysmocom_cf866.5-kt30_Mount'
t=fp_head(N,'Mounting pattern for the sysmocom cf866.5-kt30 cavity filter (863-870 MHz): body 54 x 54 mm, four M3 threads in the base on 48 x 48 mm, screwed on from the back of the board. SMA sockets on the +y face, 32 mm apart, 26 mm above the board. Dimensions from the sysmocom data sheet; thread depth not given there.',
          'cavity filter 868 MHz sysmocom mount','through_hole board_only exclude_from_pos_files exclude_from_bom',-28.6,0)
for sx_ in (-1,1):
    for sy_ in (-1,1):
        t+='\t(pad "1" thru_hole circle (at %.3f %.3f) (size 6.4 6.4) (drill 3.2) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (zone_connect 2) (uuid "%s"))\n'%(sx_*24,sy_*24,U(N+'m%s%s'%(sx_,sy_)))
t+=rect(-27,-27,27,27,'F.Fab',0.1)+rect(-27.25,-27.25,27.25,27.25,'F.CrtYd',0.05)
for x in (-16,16): t+=rect(x-3.2,27,x+3.2,40,'F.Fab',0.1)
# silkscreen: the body's outline between the screw pads
for s_ in (-1,1):
    t+=line(-19.5,s_*27.12,19.5,s_*27.12,'F.SilkS')+line(s_*27.12,-19.5,s_*27.12,19.5,'F.SilkS')
for x in (-16,16): t+=line(x-3.2,27.5,x+3.2,27.5,'F.SilkS',0.3)
def ftext(s,x,y,layer,size=1.0):
    return '\t(fp_text user "%s" (at %.2f %.2f 0) (layer "%s") (uuid "%s") (effects (font (size %.2f %.2f) (thickness %.2f))))\n'%(s,x,y,layer,U(N+s+layer),size,size,size*0.15)
t+=ftext('cf866.5-kt30',0,-4,'F.SilkS',2.0)+ftext('868 MHz cavity filter, 4 x M3 from the back',0,0,'F.SilkS',1.2)+ftext('SMA',-16,25,'F.SilkS',1.2)+ftext('SMA',16,25,'F.SilkS',1.2)
t+=ftext('SMA sockets 26 mm above the board',0,42,'F.Fab',1.0)
t+=('\t(zone (layers "F.Cu") (uuid "%s") (hatch full 0.508) (connect_pads (clearance 0)) (min_thickness 0.254)\n'
    '\t\t(keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour allowed) (footprints allowed))\n'
    '\t\t(placement (enabled no) (sheetname ""))\n'
    '\t\t(fill (thermal_gap 0.508) (thermal_bridge_width 0.508) (island_removal_mode 0))\n'
    '\t\t(polygon (pts (xy -28.5 -28.5) (xy 28.5 -28.5) (xy 28.5 28.5) (xy -28.5 28.5)))\n\t)\n')%U(N+'keepout')
t+='\t(embedded_fonts no)\n)\n'
open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%N,'w').write(t)
# ---------------- expansion port of the modular rev E (25 Dec 2026): the symbol XP_Port and its six footprints.
# This script writes TwinOak.kicad_sym anew, so they are put back here (tools/mkport.py holds their definition).
import mkport; print('expansion port:',mkport.library(P2+'/lib'))
# ---------------- 3D models (25 Dec 2026)
# Every footprint of the library gets its model entry from tools/set3d.py, the one place where it is written down
# which model belongs to which footprint (the board gets its entries from there too). The models themselves are in
# lib/TwinOak.3dshapes and are built by tools/mk3d.py.
import set3d; print('3D models set in',set3d.library(P2+'/lib/TwinOak.pretty'))
