"""p2m_sch.py <model-p2 folder>: the schematics of the modular P2 (rev E), made from the saved sheets of the one-board
P2 (p2-repeater/, rev C). Nothing is drawn afresh that rev C already has: each new sheet is a copy of a rev C sheet
with the parts that live on another board taken out and the expansion port ("XP", mkport.py) put in.

  p2-mainboard/     power.kicad_sch   rev C's power sheet, unchanged
                    ports.kicad_sch   from lora.kicad_sch: telemetry and sensor stay; two XP ports, STATUS button
  p2-module-lora/   lora.kicad_sch    from lora.kicad_sch: RAK4630, its rail, USB; XP port, I2C switch, rail LED
  p2-module-lte/    mcu.kicad_sch     from mcu.kicad_sch: ESP32-S3, its rails, USB; XP port, I2C switch, series resistors
                    modem.kicad_sch   rev C's modem sheet, unchanged

Symbols keep their identifiers, so a footprint of rev C's board still belongs to its symbol. Works on LF text and
writes LF; p2m_check.py compares the result, pin by pin, with what p2m_expect.py derives from rev C's netlist."""
import os,re,sys,json,uuid
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sheetkit import Sheet,U,num
import mkport
P2=sys.argv[1]; SRC=os.path.join(P2,'p2-repeater'); DATE='2026-12-25'; REV='P2-E'
OLD_ROOT='1652bb2f-b6d3-5bcf-b4aa-3dccce4bb3f5'
SID={'power':'74534f0b-8404-5757-b00d-33f5d4622dc0','lora':'063bc80e-d534-5fd0-a2be-f918da984191',
     'mcu':'aa0c69a1-363d-5274-837b-e9e4e723c587','modem':'67d75680-bace-5868-a616-6ac6a2fb9a7c'}
LIBTXT=open(os.path.join(P2,'lib','TwinOak.kicad_sym'),'rb').read().decode().replace('\r\n','\n')
def src(name): return open(os.path.join(SRC,name+'.kicad_sch'),'rb').read().decode().replace('\r\n','\n')
LORA0=src('lora')
PWR0=1+max(int(v) for k in ('power','lora','mcu','modem') for v in re.findall(r'"#(?:PWR|FLG)0*(\d+)"',src(k)))
# parts new in rev E: value, LCSC number
R470=('470R','C17710'); R10K=('10k','C17414'); R1K=('1k','C17513'); R4K7=('4k7','C17673'); AMB=('AMB','C2296'); FET=('BSS138','C78284')
FP_MOD='TwinOak:XP_Port_Module_2x12'; FP_MB='TwinOak:XP_Port_Mainboard_2x12'
def port(S,ref,x,y,nets,value,footprint,lcsc,fn,desc):
    """the XP symbol at x, y with a label, a power symbol or a no-connect mark on every pin. nets: pin -> net or None"""
    S.cache('TwinOak:XP_Port',LIBTXT)
    S.place('TwinOak:XP_Port',ref,x,y,value,footprint,[str(i) for i in range(1,25)],fields=(('LCSC Part #',lcsc),),
            shown=(('Reference',ref,-12.7,-24.13,'left'),('Value',value,-12.7,-21.59,'left'),('Function',fn,-12.7,-19.05,'left')),desc=desc)
    xl,xr=x-20.32,x+20.32
    for p in range(1,25):
        px,py=mkport.pin_at(p,x,y); name=mkport.PINS[p]
        if name in ('VLOAD','GND'): continue
        net=nets.get(p)
        if net is None: S.nc(px,py)
        elif px<x: S.wire((px,py),(xl,py)); S.glabel(net,xl,py,180)
        else: S.wire((px,py),(xr,py)); S.glabel(net,xr,py,0)
    (x1,y1),(x2,y2)=mkport.pin_at(1,x,y),mkport.pin_at(2,x,y)                 # VLOAD: both pins to one symbol
    S.wire((x1,y1),(xl,y1)); S.wire((x2,y2),(xl,y2),(xl,y1),(xl,y1-2.54)); S.junction(xl,y1); S.power('VLOAD',xl,y1-2.54)
    g=sorted(mkport.pin_at(p,x,y) for p in (3,4,8,12,24)); yb=g[0][1]+2.54     # GND: five pins to one symbol
    for gx,gy in g: S.wire((gx,gy),(gx,yb))
    S.wire(*[(gx,yb) for gx,gy in g])
    for gx,gy in g[1:-1]: S.junction(gx,yb)
    S.wire((x,yb),(x,yb+2.54)); S.power('GND',x,yb+2.54)
def i2c_switch(S,q,r,x,y,rail,bus,local,tq,tr,pull=R10K):
    """One line of the mainboard's I2C bus through an n-channel FET (gate on the module's own 3.3 V, source on the
    module's side with its pull-up, drain on the bus): the usual two-rail level shifter. With the module's rail off
    the FET is off and its body diode blocks, so the bus is not pulled down and nothing flows into the dead rail."""
    S.cache('Transistor_FET:2N7002',LORA0)
    S.clone(tq,'Q7',q,x,y,FET[0],FET[1]); S.clone(tr,'R23',r,x-17.78,y+5.08,pull[0],pull[1])
    gx,gy=x-5.08,y; dx,dy=x+2.54,y-5.08; sx,sy=x+2.54,y+5.08; rx=x-17.78; n=(x-10.16,y)
    S.wire((gx,gy),n,(n[0],y-5.08)); S.power(rail,n[0],y-5.08)                 # gate to the rail
    S.wire((rx,y+1.27),(rx,y),n); S.junction(*n)                               # pull-up's top to the rail
    S.wire((rx,y+8.89),(rx,y+10.16),(sx,y+10.16)); S.wire((sx,sy),(sx,y+10.16)); S.wire((sx,y+10.16),(x+7.62,y+10.16)); S.junction(sx,y+10.16)
    S.glabel(local,x+7.62,y+10.16,0)
    S.wire((dx,dy),(dx,y-7.62),(x+7.62,y-7.62)); S.glabel(bus,x+7.62,y-7.62,0)
def finish(S,project,root,sid,title,comments):
    S.retarget(project,'/%s/%s'%(root,sid)); S.title_block(title,DATE,REV,comments)
def root_sheet(folder,project,title,lines,sheets):
    r=str(uuid.uuid5(uuid.UUID(OLD_ROOT),project))
    t=('(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "A4")\n\t(title_block\n\t\t(title "%s")\n'
       '\t\t(date "%s")\n\t\t(rev "%s")\n\t\t(company "TwinOak")\n'%(r,title,DATE,REV))
    for i,l in enumerate(lines[:4]): t+='\t\t(comment %d "%s")\n'%(i+1,l)
    t+='\t)\n\t(lib_symbols)\n'
    def text(s,x,y,size,bold=False):
        return ('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n%s\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                %(s,num(x),num(y),num(size),num(size),'\t\t\t\t(bold yes)\n' if bold else '',U(project,'roottext',y)))
    t+=text(title,25.4,30.48,2.5,True)
    for i,l in enumerate(lines): t+=text(l,25.4,38.1+5.08*i,1.5)
    for i,(sid,fn,name) in enumerate(sheets):
        x=25.4+81.28*i; y=86.36
        t+=('\t(sheet\n\t\t(at %s %s)\n\t\t(size 66.04 25.4)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n\t\t(fields_autoplaced yes)\n'
            '\t\t(stroke\n\t\t\t(width 0.1524)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill\n\t\t\t(color 0 0 0 0)\n\t\t)\n\t\t(uuid "%s")\n'%(num(x),num(y),sid))
        for k,v,yy,j in (('Sheetname',name,y-0.7,'bottom'),('Sheetfile',fn,y+26.2,'top')):
            t+=('\t\t(property "%s" "%s"\n\t\t\t(at %s %s 0)\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n'
                '\t\t\t\t(justify left %s)\n\t\t\t)\n\t\t)\n'%(k,v,num(x),num(yy),j))
        t+='\t\t(instances\n\t\t\t(project "%s"\n\t\t\t\t(path "/%s"\n\t\t\t\t\t(page "%d")\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n'%(project,r,i+2)
    t+='\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
    os.makedirs(folder,exist_ok=True); open(os.path.join(folder,project+'.kicad_sch'),'w',newline='\n').write(t)
    for f in ('fp-lib-table','sym-lib-table'):
        open(os.path.join(folder,f),'wb').write(open(os.path.join(SRC,f),'rb').read().replace(b'\r\n',b'\n'))
    return r
def project_file(folder,project,root,sheets):
    d=json.load(open(os.path.join(SRC,'p2-repeater.kicad_pro')))
    d['meta']['filename']=project+'.kicad_pro'; d['sheets']=[[root,project]]+[[sid,name] for sid,fn,name in sheets]
    if 'top_level_sheets' in d.get('schematic',{}): d['schematic']['top_level_sheets']=[{'filename':project+'.kicad_sch','name':project,'uuid':root}]
    json.dump(d,open(os.path.join(folder,project+'.kicad_pro'),'w',newline='\n'),indent=2); open(os.path.join(folder,project+'.kicad_pro'),'a',newline='\n').write('\n')
def copy_sheet(name,folder,project,root,title,comments,out=None):
    S=Sheet(os.path.join(SRC,name+'.kicad_sch'),tag=project+'/'+(out or name)); S.t=S.t  # LF text
    finish(S,project,root,SID[name],title,comments); S.save(os.path.join(folder,(out or name)+'.kicad_sch')); return S

# ======================================================================================= LoRa module
def lora_module():
    project='p2-module-lora'; folder=os.path.join(P2,project)
    sheets=[(SID['lora'],'lora.kicad_sch','LoRa module: RAK4630, its rail, expansion port')]
    com=['XP module: plugs into either expansion port of the P2 mainboard','RAK4630 with its own 3.3 V buck-boost (kill input), USB-C, status LEDs','Port and mechanics: ../XP-PORT.md']
    root=root_sheet(folder,project,'TwinOak P2 module: LoRa (RAK4630)',com+['Made from the one-board P2 (rev C) by tools/p2m_sch.py: the same circuit, the port instead of tracks to the ESP32.'],sheets)
    S=Sheet(os.path.join(SRC,'lora.kicad_sch'),tag=project+'/lora')
    S.npwr=PWR0
    tR,tD,tQ=S.template('R23'),S.template('D7'),S.template('Q7')
    # what stays on the mainboard, and the two series resistors and the pull-ups of the shared I2C bus
    S.remove(['U4','U5','C19','C20','C21','U9','C34','J7','TP15','R32','R33','R21','R22'])
    S.del_text('Telemetry INA3221'); S.del_text('Environment sensor')
    S.set_text('Lines between the ESP32','Lines to the port (series resistors)')
    S.rename_labels({'MGMT_nRESET':'XP_TGT_nRST','MGMT_UART_RX':'XP_TX','MGMT_UART_TX':'XP_RX','MGMT_SWDCLK':'XP_TGT_SWCLK','MGMT_SWDIO':'XP_TGT_SWDIO',
                     'MGMT_AUX':'XP_AUX','LORA_PWR_KILL':'XP_TGT_KILL','I2C_SDA':'LORA_SDA','I2C_SCL':'LORA_SCL'})
    for r,y0,y1 in (('R29',252.73,245.11),('R30',267.97,252.73),('R34',275.59,260.35)):      # close the rows up where R32, R33 were
        S.shift(r,0,y1-y0); S.move_label(146.05,y0,0,y1-y0); S.move_label(153.67,y0,0,y1-y0)
    # ---- the port: a LoRa module is a target (reset, kill and SWD come in on TGT), it controls nobody
    S.title('Expansion port (XP)',20.32,22.86)
    S.text('Pin names as a module sees them. The mainboard joins TX to the other port\'s RX and CTL to its TGT,\\n'
           'so this module works in either port. CTL (controlling the neighbour) and the spares are not used here.',20.32,30.48)
    port(S,'J20',63.5,76.2,{5:'XP_SDA',6:'XP_SCL',7:'XP_STATUS_K',9:'XP_TX',10:'XP_RX',11:'XP_AUX',14:'XP_TGT_nRST',16:'XP_TGT_KILL',18:'XP_TGT_SWDIO',20:'XP_TGT_SWCLK'},
         'XP header 2x12',FP_MOD,'','PORT','Expansion port: 2 x 12 pin header 2.54 mm, gold, posts 8.5 mm (total 14 mm), fitted from the front with the posts down through the board')
    # ---- rail LED: lit from the module's rail, sunk by the STATUS button on the mainboard
    S.title('Rail LED',20.32,115.57)
    S.text('Amber = 3V3_LORA has power. Its cathode goes to the STATUS button\\non the mainboard: dark, and drawing nothing, until that is held.',20.32,153.67)
    x=33.02
    S.power('3V3_LORA',x,124.46); S.clone(tR,'R23','R57',x,128.27,*R1K); S.clone(tD,'D7','D15',x,135.89,AMB[0],AMB[1],'PWR LORA')
    S.wire((x,139.7),(x,143.51),(45.72,143.51)); S.glabel('XP_STATUS_K',45.72,143.51,0)
    # ---- I2C
    S.title('I2C switch to the mainboard',21.59,215.9)
    S.text('Bus of the INA3221 and the SHT40, pulled up on the mainboard\\nto its always-on 3.3 V. Cut off while 3V3_LORA is off.',21.59,224.79)
    i2c_switch(S,'Q8','R62',45.72,241.3,'3V3_LORA','XP_SDA','LORA_SDA',tQ,tR)
    i2c_switch(S,'Q9','R63',96.52,241.3,'3V3_LORA','XP_SCL','LORA_SCL',tQ,tR)
    # ---- the supply comes in through the port: tell the rule check
    S.flag('VLOAD',355.6,220.98); S.flag('GND',369.57,220.98)
    finish(S,project,root,SID['lora'],'TwinOak P2 module LoRa - RAK4630',com); S.save(os.path.join(folder,'lora.kicad_sch'))
    project_file(folder,project,root,sheets)

# ======================================================================================= LTE / management module
def lte_module():
    project='p2-module-lte'; folder=os.path.join(P2,project)
    sheets=[(SID['mcu'],'mcu.kicad_sch','Management MCU ESP32-S3, expansion port'),(SID['modem'],'modem.kicad_sch','Modem GM02S and SIM')]
    com=['XP module: plugs into either expansion port of the P2 mainboard','ESP32-S3 + GM02S with their own 3.3 V buck-boost, USB power path, 1.8 V','Port and mechanics: ../XP-PORT.md']
    root=root_sheet(folder,project,'TwinOak P2 module: LTE and management (ESP32-S3, GM02S)',com+['Made from the one-board P2 (rev C) by tools/p2m_sch.py: the same circuit, the port instead of tracks to the RAK4630.'],sheets)
    copy_sheet('modem',folder,project,root,'TwinOak P2 module LTE - modem and SIM',com)
    S=Sheet(os.path.join(SRC,'mcu.kicad_sch'),tag=project+'/mcu')
    S.npwr=PWR0
    L=Sheet(os.path.join(SRC,'lora.kicad_sch')); tQ,tRh=L.template('Q7'),L.template('R28')
    # ---- STATUS: the button and the LoRa rail's LED are not on this board
    S.remove(['SW5','D15','R57'])
    S.wire((68.58,140.97),(81.28,140.97)); S.junction(68.58,140.97); S.glabel('XP_STATUS_K',81.28,140.97,0)
    S.set_text('Status: rail LEDs behind the STATUS button','Rail LEDs')
    S.set_text('Hardware only: hold STATUS','Amber = the rail has power. The cathodes go to the STATUS button on the mainboard: dark, and drawing nothing,\\n'
               'until that is held. Hardware only, so also with blank or hung firmware. Firmware LEDs: green = alive, blue = activity, red = fault code.')
    # ---- I2C: pull-ups to the rail (the switch below keeps them off the bus), IO11 free
    for y in (138.43,158.75): S.del_at('global_label',264.16,y); S.power('3V3_MGMT',264.16,y,180)
    S.del_at('global_label',293.37,134.62); S.nc(293.37,134.62)
    S.title('I2C to the mainboard\'s sensors',20.32,201.93)
    for q,x,bus,loc in (('Q10',40.64,'XP_SDA','MGMT_SDA'),('Q11',86.36,'XP_SCL','MGMT_SCL')):
        S.cache('Transistor_FET:2N7002',LORA0); y=215.9
        S.clone(tQ,'Q7',q,x,y,FET[0],FET[1])
        S.wire((x-5.08,y),(x-10.16,y),(x-10.16,y-5.08)); S.power('3V3_MGMT',x-10.16,y-5.08)
        S.wire((x+2.54,y+5.08),(x+2.54,y+7.62),(x+7.62,y+7.62)); S.glabel(loc,x+7.62,y+7.62,0)
        S.wire((x+2.54,y-5.08),(x+2.54,y-7.62),(x+7.62,y-7.62)); S.glabel(bus,x+7.62,y-7.62,0)
    S.text('Gate on 3V3_MGMT, source on the ESP32\'s side (pull-ups R38, R39),\\n'
           'drain on the bus, which the mainboard pulls up to its always-on 3.3 V:\\n'
           'the two-rail level shifter. It keeps the two rails apart.',20.32,234.95)
    # ---- the port: this module is the controller (reset, kill and SWD of the neighbour go out on CTL)
    S.title('Expansion port (XP)',118.11,205.74)
    port(S,'J20',152.4,242.57,{5:'XP_SDA',6:'XP_SCL',7:'XP_STATUS_K',9:'XP_TX',10:'XP_RX',11:'XP_AUX',13:'XP_CTL_nRST',15:'XP_CTL_KILL',17:'XP_CTL_SWDIO',19:'XP_CTL_SWCLK'},
         'XP header 2x12',FP_MOD,'','PORT','Expansion port: 2 x 12 pin header 2.54 mm, gold, posts 8.5 mm (total 14 mm), fitted from the front with the posts down through the board')
    S.text('This module controls its neighbour (CTL). TGT and the spares are not used.',118.11,211.455)
    # ---- one series resistor in each line, on this side too
    S.title('Lines to the port',199.39,205.74)
    rows=(('R64','MGMT_UART_TX','XP_TX'),('R65','MGMT_UART_RX','XP_RX'),('R66','MGMT_AUX','XP_AUX'),('R67','MGMT_nRESET','XP_CTL_nRST'),
          ('R68','LORA_PWR_KILL','XP_CTL_KILL'),('R69','MGMT_SWDIO','XP_CTL_SWDIO'),('R70','MGMT_SWDCLK','XP_CTL_SWCLK'))
    for i,(r,a,b) in enumerate(rows):
        y=214.63+7.62*i; x=223.52
        S.clone(tRh,'R28',r,x,y,*R470); S.glabel(a,x-3.81,y,180); S.glabel(b,x+3.81,y,0)
    S.flag('VLOAD',38.1,251.46); S.flag('GND',53.34,251.46)
    finish(S,project,root,SID['mcu'],'TwinOak P2 module LTE - ESP32-S3',com); S.save(os.path.join(folder,'mcu.kicad_sch'))
    project_file(folder,project,root,sheets)

# ======================================================================================= mainboard
def mainboard():
    project='p2-mainboard'; folder=os.path.join(P2,project)
    sheets=[(SID['power'],'power.kicad_sch','Power: panel, charger, battery'),(SID['lora'],'ports.kicad_sch','Telemetry, sensor and expansion ports')]
    com=['Mainboard: panel input, charger, 1S6P 18650 cells, telemetry, cavity filter','Two expansion ports (XP), cross-wired: any module in either port','Port and mechanics: ../XP-PORT.md']
    root=root_sheet(folder,project,'TwinOak Repeater P2 mainboard',com+['Made from the one-board P2 (rev C) by tools/p2m_sch.py: the radio and the ESP32 with the modem are modules now.'],sheets)
    copy_sheet('power',folder,project,root,'TwinOak P2 mainboard - power',com)
    S=Sheet(os.path.join(SRC,'lora.kicad_sch'),tag=project+'/ports')
    S.npwr=PWR0
    tR,tD,tSW,tTP=S.template('R23'),S.template('D7'),S.template('SW1'),S.template('TP15')
    keep={'U4','U5','C19','C20','C21','U9','C34','J7'}
    import sheetedit
    q=sheetedit.Sheet(os.path.join(SRC,'lora.kicad_sch'))
    allrefs=[x['ref'] for x in q.symbols() if not x['ref'].startswith('#')]
    for x,y in ((341.63,220.98),(341.63,223.52)): S.del_at('symbol',x,y)       # the PWR_FLAG of VUSB_LORA and its rail
    S.del_wire(341.63,220.98,341.63,223.52)
    S.remove([r for r in allrefs if r not in keep])
    for t in ('RAK4630','LoRa rail 3V3_LORA','Lines between the ESP32','Power flags'): S.del_text(t)
    S.set_text('Environment sensor and I2C expansion','Environment sensor and I2C header: on the always-on 3.3 V')
    # the sensor and the header ran from the LoRa rail; that rail is on a module now
    for x,y in ((41.91,227.33),(97.79,227.33)):
        a=[(a,b) for a,b in S.blocks('symbol') if '(at %s %s '%(num(x),num(y)) in S.t[a:b] and '"Value" "3V3_LORA"' in S.t[a:b]]; assert len(a)==1,(x,y)
        S.t=S.t[:a[0][0]]+S.t[a[0][0]:a[0][1]].replace('"Value" "3V3_LORA"','"Value" "3V3_AON"')+S.t[a[0][1]:]
    assert '3V3_LORA' not in S.t.split('(lib_symbols')[1].split('\n\t)\n',1)[1]
    for lib in ('Device:R','Device:LED','Switch:SW_Push','Connector:TestPoint'): S.cache(lib,LORA0)   # taken out with their last user
    # test pad of the always-on rail, at the regulator
    S.wire((45.72,107.95),(55.88,107.95)); S.clone(tTP,'TP15','TP15',55.88,107.95); S.junction(45.72,107.95)
    # ---- bus pull-ups (were R21/R22 at the RAK4630, to its rail)
    for r,x,net in (('R22',67.31,'I2C_SDA'),('R21',81.28,'I2C_SCL')):
        S.clone(tR,'R23',r,x,247.65,*R4K7); S.power('3V3_AON',x,243.84); S.glabel(net,x,251.46,270)
    S.text('Bus pull-ups. Each module joins the bus\\nthrough its own switch (XP-PORT.md).',62.23,273.05)
    # ---- the two ports
    def nets(me,other):
        d={5:'I2C_SDA',6:'I2C_SCL',7:'STATUS_K',9:me+'_TX',10:other+'_TX',11:'XP_AUX',21:'XP_SP1',22:'XP_SP2',23:'XP_SP3'}
        for p,sig in ((13,'nRST'),(15,'KILL'),(17,'SWDIO'),(19,'SWCLK')): d[p]=me+other+'_'+sig; d[p+1]=other+me+'_'+sig
        return d
    desc='Expansion port: 2 x 12 socket 2.54 mm, 8.5 mm high, gold; numbered like the module\'s header because the module is not turned over'
    S.title('Expansion port A',132.08,22.86); port(S,'J21',165.1,76.2,nets('A','B'),'XP socket 2x12',FP_MB,'C7499347','PORT A',desc)
    S.title('Expansion port B',246.38,22.86); port(S,'J22',279.4,76.2,nets('B','A'),'XP socket 2x12',FP_MB,'C7499347','PORT B',desc)
    S.text('The two ports are the same and any module goes in either. Between them the mainboard joins:\\n'
           '  TX of one to RX of the other (A_TX, B_TX);\\n'
           '  CTL of one to TGT of the other: reset, power kill and SWD. AB_... is A controlling B, BA_... is B controlling A;\\n'
           '  AUX and the three spares straight across.\\n'
           'To both: VLOAD (switched battery rail, behind the load shunt), the I2C bus of the sensors, the STATUS sink.',132.08,134.62)
    # ---- STATUS
    S.title('STATUS: the button sinks the rail LEDs of the mainboard and of both modules',132.08,147.32)
    S.text('Hardware only: hold STATUS to see which rails have power. Each module shows its own rails; these two are the mainboard\'s.\\n'
           'Released, the cathodes float and nothing flows (an LED of a dead rail is reverse biased).',132.08,153.67)
    ky=186.69
    for r,d,x,rail,fn in (('R60','D17',144.78,'VLOAD','PWR VLOAD'),('R61','D18',160.02,'3V3_AON','PWR AON')):
        S.power(rail,x,ky-20.32); S.clone(tR,'R23',r,x,ky-16.51,*R1K); S.clone(tD,'D7',d,x,ky-8.89,AMB[0],AMB[1],fn); S.wire((x,ky-5.08),(x,ky))
    S.wire((144.78,ky),(160.02,ky),(190.5,ky),(203.2,ky)); S.junction(160.02,ky); S.junction(190.5,ky); S.glabel('STATUS_K',203.2,ky,0)
    S.clone(tSW,'SW1','SW5',190.5,ky+5.08,fn='STATUS'); S.power('GND',190.5,ky+10.16)
    finish(S,project,root,SID['lora'],'TwinOak P2 mainboard - telemetry and ports',com); S.save(os.path.join(folder,'ports.kicad_sch'))
    project_file(folder,project,root,sheets)
lora_module(); lte_module(); mainboard(); print('sheets written')
