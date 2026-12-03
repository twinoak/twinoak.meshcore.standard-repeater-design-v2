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
GM_NAMES={1:'GND',2:'GPIO9/SPI_CLK',3:'GPIO7/SPI_SDI',4:'GPIO8/SPI_SDO',5:'GPIO10/SPI_CS1',6:'GND',7:'GPIO11/SPI_CS2',8:'1V8',9:'GPIO33/TX_IND',10:'GPIO34/ANT_TUNE0',11:'GPIO35/ANT_TUNE1',12:'GPIO1/STATUS_LED',13:'GPIO2/PS_STATUS',14:'GPIO28/DTR0',15:'RESERVED',16:'RING0',17:'RESERVED',18:'GPIO32/PWM1',19:'GPIO31/PWM0',20:'RES/FFF_FFH',21:'GPIO21/CTS3',22:'GPIO20/RXD3',23:'GPIO22/RTS3',24:'GPIO19/TXD3',25:'GPIO18/RTS2',26:'GPIO16/RXD2',27:'GPIO17/CTS2',28:'GPIO15/TXD2',29:'RTS1',30:'RXD1',31:'CTS1',32:'TXD1',33:'RTS0',34:'GPIO13/RXD0',35:'GPIO14/CTS0',36:'GPIO12/TXD0',37:'GND',38:'GND',39:'GPIO25/SIM1_IO',40:'GPIO26/SIM1_CLK',41:'GPIO27/SIM1_RSTN',42:'SIM0_CLK',43:'SIM0_RSTN',44:'SIM0_IO',45:'SIM0_DETECT',46:'RESETN',47:'WAKE1',48:'WAKE0',49:'WAKE2',50:'GND',51:'GND',52:'GND',53:'RESERVED',54:'GND',55:'WAKE3',56:'GND',57:'WAKE4',58:'GND',59:'GND',60:'VBAT',61:'GND',62:'VBAT',63:'VBAT',64:'GND',65:'GND',66:'JTAG_TMS',67:'JTAG_TDI',68:'JTAG_TDO',69:'JTAG_TCK',70:'JTAG_TRSTN',71:'GND',72:'ADC',73:'SIM0_VCC',74:'RESERVED',75:'RESERVED',76:'RESERVED',77:'RESERVED',90:'LTE_ANT',94:'GNSS_RF',95:'GPIO23/I2C_SDA',96:'GPIO4/PCM_CLK',97:'GPIO24/I2C_SCL',98:'GPIO3/PCM_RXD',99:'GPIO5/PCM_FS',100:'GPIO6/PCM_TXD'}
for n in list(range(78,90))+[91,92,93]+list(range(101,121)): GM_NAMES[n]='GND'
assert len(GM_NAMES)==120
gnd=[n for n in range(1,121) if GM_NAMES[n]=='GND']
left=[60,62,63,46,48,36,34,33,35,32,30,29,31,28,26,13,20,66,67,68,69,70]
right=[90,94,8,73,43,42,44,45,72,14]
rest=[n for n in range(1,121) if n not in gnd+left+right]
u1=dict(left=[(str(n),GM_NAMES[n]) for n in left]+[(str(n),GM_NAMES[n]) for n in rest[:len(rest)//2]],right=[(str(n),GM_NAMES[n]) for n in right]+[(str(n),GM_NAMES[n]) for n in rest[len(rest)//2:]])
u2=dict(left=[(str(n),'GND') for n in gnd[:25]],right=[(str(n),'GND') for n in gnd[25:]])
syms=[]
syms.append(box_symbol('GM02SP',[u1,u2],descr='Sequans Monarch 2 GM02SP LTE-M/NB-IoT module with GNSS, LGA-120 16.3x17 mm (pads as on the Walter schematic v1.6 and JLCPCB C48868554)',fp='TwinOak:Sequans_GM02SP_LGA-120_16.3x17.0mm',ds='https://sequans.com/products/monarch-2-gm02sp/'))
syms.append(box_symbol('NanoSIM_7P_CD',[dict(left=[('C1','VCC'),('C2','RST'),('C3','CLK'),('C7','I/O'),('C6','VPP')],right=[('C5','GND'),('CD','CD'),('8','SH'),('9','SH'),('10','SH'),('11','SH')])],ref='J',descr='Nano SIM holder with card-detect contact, SHOU HAN NANO SIM 7P H1.37 (JLCPCB C7529384)',fp='TwinOak:SIM_Nano_SHOUHAN_7P_H1.37'))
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
nm_txt+='\n\t'+sx.dump(usb,1)
syms.append(box_symbol('SW_DPDT_6P',[dict(left=[('1','A1'),('2','COM1'),('3','B1')],right=[('4','A2'),('5','COM2'),('6','B2')])],ref='SW',descr='DPDT toggle, six pins: 1-2-3 one pole (2 common), 4-5-6 the other (5 common)'))
src=open(P1+'/lib/TwinOak.kicad_sym',encoding='utf-8').read().replace('\r\n','\n').rstrip()
assert src.endswith(')')
body=src[:-1].rstrip()
keep_drop=['Platform_interface','Platform_LoRa','Platform_LTE','8-215570-0','DPT_Walter','WiFi_LoRa_32_V3','BatteryHolder_3x18650_1S3P','FS8205A_SOT-23-6','LM66100']
# drop P1-only symbols by parsing
root=sx.parse(src)
kept=[s for s in sx.find(root,'symbol') if s[1] not in keep_drop]
hdr=[x for x in root if not (isinstance(x,list) and x and x[0]=='symbol')]
txt='(kicad_symbol_lib\n'+''.join('\t'+sx.dump(x,1)+'\n' for x in hdr[1:])
txt+=''.join('\t'+sx.dump(s,1)+'\n' for s in kept)
txt+='\n'.join(syms)+'\n'+nm_txt+'\n)\n'
open(P2+'/lib/TwinOak.kicad_sym','w',encoding='utf-8').write(txt)
print('symbols kept from P1:',[s[1] for s in kept],'+ GM02SP NanoSIM_7P_CD NMOS_SOIC8')
# ---------------- footprints
for f in ['RAK4630','RV-3028-C7','CPH3225A','SW_Push_Kinghelm_KH-6X6X5H-STM','USB_C_Receptacle_XUNPU_TYPEC-303-ACP16_Vertical','Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm','SolderWire_Pigtail_1x02_P4.6mm_D1.0mm_Relief']:
    t=open(P1+'/lib/TwinOak.pretty/%s.kicad_mod'%f,encoding='utf-8').read().replace('\r\n','\n')
    open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%f,'w',encoding='utf-8').write(t)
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
N='Sequans_GM02SP_LGA-120_16.3x17.0mm'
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
# toggle switch, corrected
N='SW_Toggle_CAX_MTS202C3D1_RightAngle'
t=fp_head(N,'CAX MTS-202 C3D1 right-angle DPDT paddle toggle (JLCPCB/LCSC C55159901), through hole. P2 revision of the footprint: the six pins are as in P1 (2 x 3, 4.70 mm along a row, rows 3.80 mm apart); the two frame tabs are now slots at 12.65 mm from the inner pin row and 5.00 mm apart, as the data sheet has them (P1 had them 13.5 mm away and 10 mm apart, and the switch could not seat). Paddle towards -X. Check with a switch on a 1:1 print before ordering.','toggle switch DPDT right angle MTS-202 CAX C55159901','through_hole',-8.3,8.3)
for num,x,y,shape in [('1',0,-4.7,'rect'),('2',0,0,'circle'),('3',0,4.7,'circle'),('4',3.8,-4.7,'circle'),('5',3.8,0,'circle'),('6',3.8,4.7,'circle')]:
    t+='\t(pad "%s" thru_hole %s (at %.2f %.2f) (size 2.6 2.6) (drill 1.8) (layers "*.Cu" "*.Mask") (uuid "%s"))\n'%(num,shape,x,y,U(N+num))
for y in (-2.5,2.5):
    t+='\t(pad "MP" thru_hole oval (at -12.65 %.2f) (size 2.0 2.6) (drill oval 1.2 1.8) (layers "*.Cu" "*.Mask") (uuid "%s"))\n'%(y,U(N+'mp%s'%y))
t+=rect(-13.5,-6.4,-4.6,6.4,'F.Fab',0.1)+rect(-13.5,-6.4,-4.6,6.4,'F.SilkS')
t+=line(-13.5,-3.0,-24.0,-3.0,'F.Fab',0.1)+line(-24.0,-3.0,-24.0,3.0,'F.Fab',0.1)+line(-24.0,3.0,-13.5,3.0,'F.Fab',0.1)
t+=rect(-14.0,-7.0,5.6,7.0,'F.CrtYd',0.05)
t+='\t(embedded_fonts no)\n)\n'
open(P2+'/lib/TwinOak.pretty/%s.kicad_mod'%N,'w').write(t)
import mkfp_esp32; mkfp_esp32.build(P2+'/lib/TwinOak.pretty')
print(sorted(os.listdir(P2+'/lib/TwinOak.pretty')))
