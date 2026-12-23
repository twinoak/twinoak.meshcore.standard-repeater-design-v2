"""TwinOak Standard Repeater, model P2: the single board as data. One source for the schematic and the board.

P2 rev B (12 December 2026): one board instead of a baseboard with two cards. The circuits are those of the
three-board P2 (rev A, git history) joined, with these changes:
- the card slots, the card headers and the per-line 100 pF / ferrite at the card header are gone;
- BME280 -> SHT40 (temperature and humidity, I2C 0x44);
- the RTC (RV-3028, its supercapacitor and pull-up) is gone: time comes from the network through the ESP32;
- GM02SP -> GM02S (no GNSS; same footprint and pinout);
- two 3 x 18650 holders on the back (not fitted), each with the battery module's protection (BQ29700, FS8205A x 2,
  a 3 A PTC per cell), in parallel with the external battery connector;
- the master switch is no longer on the board (it does not fit beside the holders): J2 takes an external DPDT switch,
  and two 0R links close the circuit when no switch is used;
- the modem service header is replaced by test pads TP18-TP24 on the back, behind the modem (21 Dec 2026: by the
  not-fitted 2.54 mm headers J12 LTE UART and J13 LTE JTAG);
- no NTC connector: the charger's NTC RT1 is fitted on the board (front, between the holders);
- the battery wire pads W1, the modem's DNP reset capacitor, the 0R/DNP pi footprint in the LTE feed and the
  DNP 'SIM present' link are left out (12 Dec 2026);
- an I2C expansion connector (Qwiic / STEMMA QT) and a 2.54 mm footprint beside it (21 Dec 2026: Qwiic removed,
  J7 is a through-hole 2.54 mm header, not fitted);
- USB-C receptacles are vertical and fully through-hole: HRO TYPE-C-31-D-16B (10 mm high), made for 1.6 mm boards;
- the bulk capacitor on VLOAD+ is a 6.3 x 7.7 mm polymer part (was 8 x 10.5 mm electrolytic).

P2 rev C (20 December 2026): the same circuit on a board made for the floor of a Gainta HQ011EMS (248 x 147 mm, ten
holes on the enclosure's M3.5 bosses). Nothing changes in the netlist or the parts list; what moves is on the board
(tools/boards.py): the holders are on the front, because the back lies on the enclosure floor, the modem service pads
TP18-TP24 are on the front too, and a sysmocom cf866.5-kt30 cavity filter is screwed onto the board beside the
RAK4630 (a mechanical footprint, FL1, not in the schematic: the radio reaches it by a U.FL to SMA lead).

20 December 2026, on rev C: the two holders BT1 and BT2 are fitted by the assembler (LCSC C19184086; they were DNP),
and their footprint has one hole for the holder's one locating peg instead of four (tools/mklib.py), so that it has
one orientation. The same evening: one value text per part number (see BUTTON below), and three M3 holes for
8 mm standoffs at the left ends of the holders (tools/boards.py, SUPPORT); the external battery connector J3 is
gone (the onboard cells are the only battery), and the master switch is on the board: SW4, a DPDT toggle switch in
the place of the connector J2 (the links R1, R2 are not fitted any more).

21 December 2026, later: the rails carry the names of the sheets (tools/rails.py renamed them there): PANEL_IN, PANEL_RAW,
PANEL+ are VPANEL_IN, VPANEL_RAW, VPANEL; VIN is VCHG_IN; VCC is VMAIN; BAT+ is VBAT; BAT_RAW is VCELL; VLOAD+ is VLOAD;
+3V3 and +1V8 are 3V3_MGMT and 1V8_MGMT; VBUS and VBUS_L are VUSB_ESP and VUSB_LORA. The two nodes between a shunt and
what follows it have no name on the sheets (here PANEL_SHUNT and VBAT_SHUNT). Text above this note uses the old names.
R1, R2, R6, C8 and JP1 are no longer drawn; J12 and J13 are 1x8 with UART1's RTS/CTS and the modem's boot mode pin.
"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from design import *
WROOT='/work' if os.path.exists('/work/p2') else '/opt/kc/root/work'
LIB={'TwinOak':WROOT+'/p2/lib/TwinOak.kicad_sym'}
TP='TestPoint:TestPoint_Pad_D1.5mm'
USBC='TwinOak:USB_C_Receptacle_HRO_TYPE-C-31-D-16_Vertical_THT'   # HRO TYPE-C-31-D-16B, 10 mm high, LCSC C22464500
RES['0R/2512']=('Resistor_SMD:R_2512_6332Metric','C25469'); RES['330R']=(R0805,'C17630')
CAP['470u 10V']=('Capacitor_SMD:CP_Elec_6.3x7.7','C46550459'); CAP['220n/0603']=(C0603,'C21120')
NAME='p2-repeater'
class Refs:
    def __init__(s): s.n={}
    def __call__(s,p):
        s.n[p]=s.n.get(p,0)+1; return '%s%d'%(p,s.n[p])
def tp(d,ref,net,val=None,fp=TP):
    d.add(ref,'Connector:TestPoint',val or net,fp,{'1':net},in_bom=False)
# One value text per part number (20 Dec 2026). The production BOM has one line per value, footprint and part
# number, and JLCPCB stops at every part number that stands on more than one line ("multiple lines matched to the
# same part"). So a part's value says what the part is, and what it is for goes into the field "Function", which is
# shown where the value was (on the sheet beside the value, on the board's fabrication layer in its place).
BUTTON='KH-6X6X5H-STM'
def usb_c(d,n,j,vbus,cc1,cc2,dp,dn,p,m):
    """USB-C receptacle, 5k1 on CC, ESD array, VBUS capacitor."""
    J=n('J'); d.add(J,'TwinOak:USB_C_Receptacle_USB2.0_16P','USB-C',USBC,{'VBUS':vbus,'GND':'GND','SHIELD':'GND','CC1':cc1,'CC2':cc2,'D+':dp,'D-':dn,'SBU1':NC,'SBU2':NC},lcsc='C22464500',fields={'Function':'USB-C '+j})
    R(d,n('R'),'5k1',cc1,'GND'); R(d,n('R'),'5k1',cc2,'GND'); C(d,n('C'),'4u7',vbus)
    d.add(n('U'),'Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{'1':dp,'6':p,'3':dn,'4':m,'2':'GND','5':vbus},lcsc='C7519',fields={'FT Rotation Offset':'90'})
    return J
def pack(d,n,k):
    """One 3 x 18650 holder with the battery module's protection (P1 battery-module rev 1.2). PACK+ is VCELL, PACK- is GND.
    From 20 Dec 2026 the holder is fitted by the assembler (it was DNP) and its footprint has one peg hole (tools/mklib.py)."""
    bm='B%d-'%k
    d.add(n('BT'),'TwinOak:BatteryHolder_3x18650_1S3P','3x 18650','TwinOak:BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650',
          {'1-':bm,'2-':bm,'3-':bm,'1+':'CELL%d_1'%k,'2+':'CELL%d_2'%k,'3+':'CELL%d_3'%k},lcsc='C19184086',fields={'Note':'One locating peg, beside pad 1: fits one way round only. JLCPCB hand-soldered this holder on the battery module (model-p1/BATTERY-MODULE.md, section 7)'})
    for i in (1,2,3):
        d.add(n('F'),'Device:Polyfuse','3A PTC','Fuse:Fuse_1812_4532Metric',{'1':'VCELL','2':'CELL%d_%d'%(k,i)},lcsc='C702820')
    d.add(n('U'),'TwinOak:BQ297xy','BQ29700DSER','Package_SON:WSON-6_1.5x1.5mm_P0.5mm',{'NC':NC,'Cout':'CHG%d'%k,'Dout':'DSG%d'%k,'VSS':bm,'BAT':'PVDD%d'%k,'V-':'PVM%d'%k},lcsc='C183096')
    R(d,n('R'),'330R','VCELL','PVDD%d'%k); C(d,n('C'),'100n','PVDD%d'%k,bm)
    R(d,n('R'),'2k2','PVM%d'%k,'GND'); C(d,n('C'),'100n','VCELL','GND')
    for _ in (1,2):
        d.add(n('Q'),'TwinOak:FS8205A_SOT-23-6','FS8205A','Package_TO_SOT_SMD:SOT-23-6',{'1':bm,'2':'PFET%d'%k,'5':'PFET%d'%k,'6':'DSG%d'%k,'3':'GND','4':'CHG%d'%k},lcsc='C2830320')

def repeater():
    d=Design(NAME,'TwinOak Repeater P2','P2-C',LIB,
        ['Single board: charger, telemetry, RAK4630 LoRa,',
         'ESP32-S3 + GM02S management, optional 1S6P 18650 cells',
         'P1 + P2 rev A on one board; changes in README.md'])
    d.date='2026-12-20'
    n=Refs()
    # ================================================================== power
    d.block='Panel input and master switch'
    d.add(n('J'),'Connector:Screw_Terminal_01x02','PANEL 18V','TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm',{'1':'VPANEL_IN','2':'GND'},lcsc='C5188434')
    # Master switch on the board (20 Dec 2026; was the connector J2 for an external switch): a DPDT toggle switch,
    # CAX MTS202YB-10.8 (LCSC C56132233, ON-ON, 5 A 125 VAC, PC pins), one pole in the panel path and one in the
    # battery path. Pins 1/2/3 and 4/5/6 are the two poles, 2 and 5 the commons; 3 and 6 stay open, so the switch's
    # second position is "off". The number J2 is left unused, so the other connectors keep theirs.
    n('J')
    d.add('SW4','TwinOak:SW_DPDT_Toggle','CAX-MTS202YB-10.8','TwinOak:SW_Toggle_CAX_MTS202_DPDT',{'1':'VPANEL_RAW','2':'VPANEL','3':NC,'4':'VCELL','5':'VBAT','6':NC},lcsc='C56132233',fields={'Function':'MASTER'})
    n('R'); n('R')   # R1, R2 were the 0R links across the switch poles (not fitted since 20 Dec); taken out of the schematic 21 Dec 2026
    d.add(n('D'),'Device:D_Zener','SMBJ26A','Diode_SMD:D_SMB',{'K':'VPANEL_IN','A':'GND'},lcsc='C123820')
    d.add(n('D'),'Device:D_Schottky','SS54','Diode_SMD:D_SMA',{'A':'VPANEL_IN','K':'VPANEL_RAW'},lcsc='C22452')
    R(d,'RS1','0R10 1%','VPANEL','PANEL_SHUNT')
    d.add(n('D'),'Device:D_Schottky','SS54','Diode_SMD:D_SMA',{'A':'PANEL_SHUNT','K':'VCHG_IN'},lcsc='C22452')
    R(d,n('R'),'100k','PANEL_SHUNT','GND')
    d.block='MPPT charger BQ24650 (1S Li-ion, 4.20 V, 2 A)'
    d.add(n('U'),'TwinOak:BQ24650','BQ24650RVA','TwinOak:Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm',
        {'VCC':'VCHG_IN','MPPSET':'MPPSET','STAT1':'STAT1','TS':'TS','STAT2':'STAT2','VREF':'VREF','TERM_EN':'VREF','VFB':'VFB','SRN':'SENSE_CHG_N','SRP':'SENSE_CHG_P','GND':'GND','REGN':'REGN','LODRV':'LODRV','PH':'PH','HIDRV':'HIDRV','BTST':'BTST'},lcsc='C53712',fields={'FT Rotation Offset':'-90'})
    C(d,n('C'),'10u 50V','VCHG_IN'); C(d,n('C'),'10u 50V','VCHG_IN'); C(d,n('C'),'100n','VCHG_IN'); C(d,n('C'),'1u','VCHG_IN')
    R(d,n('R'),'499k 1%','VCHG_IN','MPPSET'); R(d,n('R'),'36k 1%','MPPSET','GND')
    d.add(n('Q'),'TwinOak:NMOS_SOIC8','Si4840BDY','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'D':'VCHG_IN','S':'PH','G':'HIDRV'},lcsc='C558269')
    d.add(n('Q'),'TwinOak:NMOS_SOIC8','Si4840BDY','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'D':'PH','S':'GND','G':'LODRV'},lcsc='C558269')
    d.add(n('D'),'Device:D_Schottky','BAT42W','Diode_SMD:D_SOD-123',{'K':'BTST','A':'REGN'},lcsc='C134396')
    C(d,n('C'),'100n','BTST','PH'); C(d,n('C'),'1u','REGN'); C(d,n('C'),'1u','VREF')
    d.add(n('L'),'Device:L','10u','Inductor_SMD:L_Vishay_IHLP-4040',{'1':'PH','2':'SRP'},lcsc='C845066')
    n('R'); n('C')   # R6, C8 were the not-fitted snubber footprints on PH; taken out of the schematic 21 Dec 2026
    C(d,n('C'),'10u/1206','SRP'); C(d,n('C'),'10u/1206','SRP'); C(d,n('C'),'100n','SENSE_CHG_P','SENSE_CHG_N')   # SRP-SRN filter, at U1's pins
    R(d,'RS2','0R02 1%','SRP','VMAIN'); C(d,n('C'),'10u/1206','VMAIN')
    R(d,n('R'),'499k 1%','SENSE_CHG_N','VFB'); R(d,n('R'),'499k 1%','VFB','GND')
    R(d,n('R'),'5k23 1%','VREF','TS'); R(d,n('R'),'30k1 1%','TS','GND')
    R(d,n('R'),'2k','VREF','LED_CHG'); d.add(n('D'),'Device:LED','AMB','LED_SMD:LED_0805_2012Metric',{'A':'LED_CHG','K':'STAT1'},lcsc='C2296',fields={'Function':'CHG'})   # amber since 23 Dec 2026: red means fault
    R(d,n('R'),'2k','VREF','LED_DONE'); d.add(n('D'),'Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED_DONE','K':'STAT2'},lcsc='C2297',fields={'Function':'DONE'})
    d.block='Battery: external pack, onboard cells and NTC'
    n('J')      # J3 was the external battery connector; removed 20 Dec 2026 (the onboard cells are the only battery)
    n('J')      # J4 was the NTC connector; removed 12 Dec 2026, the number is left unused so the other connectors keep theirs
    d.add('RT1','Device:Thermistor_NTC','10k B3450','Resistor_SMD:R_0805_2012Metric',{'1':'TS','2':'GND'},lcsc='C316395',
          fields={'MPN':'Sunlord SDNT2012X103F3450FTF','Note':'Charger NTC on the board, front, between the two holders'})
    pack(d,n,1); pack(d,n,2)
    d.add(n('F'),'Device:Polyfuse','3A PTC','Fuse:Fuse_1812_4532Metric',{'1':'VBAT_SHUNT','2':'VBAT'},lcsc='C702820')
    R(d,'RS3','0R02 1%','VMAIN','VBAT_SHUNT'); R(d,'RS4','0R05 1%','VMAIN','VLOAD')
    # Kelvin taps (21 Dec 2026): a net tie on each shunt pad gives every sense line a net of its own, so it leaves the pad
    # on its own trace and no load current flows in it. _P is the side the current comes from.
    for rail,sense in (('VPANEL','SENSE_PANEL_P'),('PANEL_SHUNT','SENSE_PANEL_N'),('SRP','SENSE_CHG_P'),('VMAIN','SENSE_CHG_N'),
                       ('VMAIN','SENSE_BAT_P'),('VBAT_SHUNT','SENSE_BAT_N'),('VMAIN','SENSE_LOAD_P'),('VLOAD','SENSE_LOAD_N')):
        d.add(n('NT'),'Device:NetTie_2','NetTie_2','NetTie:NetTie-2_SMD_Pad0.5mm',{'1':rail,'2':sense},in_bom=False)
    C(d,n('C'),'470u 10V','VLOAD'); C(d,n('C'),'100n','VLOAD')
    # ================================================================== telemetry, LoRa
    d.block='Telemetry INA3221 (0x42) and always-on 3.3 V'
    d.add(n('U'),'Power_Management:INA3221','INA3221','Package_DFN_QFN:Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm',
        {'IN+1':'SENSE_PANEL_P','IN-1':'SENSE_PANEL_N','IN+2':'SENSE_BAT_P','IN-2':'SENSE_BAT_N','IN+3':'SENSE_LOAD_P','IN-3':'SENSE_LOAD_N','GND':'GND','EP':'GND','VS':'3V3_AON','VPU':'3V3_AON','A0':'I2C_SDA','SCL':'I2C_SCL','SDA':'I2C_SDA','WARNING':NC,'CRITICAL':NC,'PV':NC,'TC':NC},lcsc='C181255')
    d.add(n('U'),'Regulator_Linear:MCP1700x-330xxTT','MCP1700-3.3','Package_TO_SOT_SMD:SOT-23',{'VI':'VMAIN','VO':'3V3_AON','GND':'GND'},lcsc='C39051')
    C(d,n('C'),'1u','VMAIN'); C(d,n('C'),'1u','3V3_AON'); C(d,n('C'),'100n','3V3_AON')
    d.block='LoRa rail 3V3_LORA with kill'
    d.add(n('U'),'TwinOak:TPS63001','TPS63001','Package_SON:Texas_DRC0010J',{'VIN':'VLOAD','VINA':'VLOAD','EN':'LORA_EN','PS/SYNC':'PS_SYNC','L1':'LXL1','L2':'LXL2','VOUT':'3V3_LORA','FB':'3V3_LORA','PGND':'GND','GND':'GND','PAD':'GND'},lcsc='C28060')
    d.add(n('L'),'Device:L','2u2','Inductor_SMD:L_Coilcraft_LPS4018',{'1':'LXL1','2':'LXL2'},lcsc='C4354938')
    C(d,n('C'),'10u','VLOAD'); C(d,n('C'),'100n/0603','VLOAD'); C(d,n('C'),'22u','3V3_LORA'); C(d,n('C'),'22u','3V3_LORA'); C(d,n('C'),'100n/0603','3V3_LORA')
    R(d,n('R'),'10k','LORA_PWR_KILL','KILL_G'); R(d,n('R'),'100k','KILL_G','GND'); C(d,n('C'),'1u/0603','KILL_G')
    d.add(n('Q'),'Transistor_FET:2N7002','2N7002','Package_TO_SOT_SMD:SOT-23',{'G':'KILL_G','S':'GND','D':'LORA_EN'},lcsc='C8545')
    R(d,n('R'),'100k','VLOAD','LORA_EN'); R(d,n('R'),'100k','PS_SYNC','GND')
    n('JP')          # JP1 (PS/SYNC to the rail = forced PWM) taken out 21 Dec 2026: R20 holds PS/SYNC low, U6 runs in power-save mode
    d.block='RAK4630'
    rk={'VBUS':'VUSB_LORA','USB-':'USB_L_N','USB+':'USB_L_P','P0.13/I2C_SDA':'I2C_SDA','P0.14/I2C_SCL':'I2C_SCL','P0.15/UART2_RX':'LORA_UART_RX','P0.16/UART2_TX':'LORA_UART_TX','P0.17/UART2_DE':'LORA_AUX',
        'NRF_RESET':'LORA_nRESET','SWDCLK':'LORA_SWDCLK','SWDIO':'LORA_SWDIO','VBAT_SX':'3V3_LORA','VBAT_IO_SX':'3V3_LORA','VDD_NRF':'3V3_LORA','VBAT_NRF':'3V3_LORA','P1.03/LED1':'LED1','P1.04/LED2':'LED2','P1.01/SW1':'LED3','GND':'GND'}
    d.add(n('U'),'TwinOak:RAK4630','RAK4630-8-SM-I','TwinOak:RAK4630',rk,lcsc='C32315253',rest=NC)
    C(d,n('C'),'100n','3V3_LORA'); C(d,n('C'),'10u','3V3_LORA'); C(d,n('C'),'100u 6.3V','3V3_LORA'); C(d,n('C'),'100u 6.3V','3V3_LORA')
    R(d,n('R'),'2k2','3V3_LORA','I2C_SCL'); R(d,n('R'),'2k2','3V3_LORA','I2C_SDA')
    C(d,n('C'),'220n/0603','LORA_nRESET')
    d.add(n('SW'),'Switch:SW_Push',BUTTON,'TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'LORA_nRESET'},lcsc='C2837531',fields={'Function':'RESET LoRa'})
    # Status LEDs (23 Dec 2026), the same three on each MCU: green = alive, blue = activity, red = fault code (README,
    # 'Status LEDs'). The red one is on P1.01 (Arduino pin 33, stamp pin 25): MeshCore's RAK4631 board leaves that pin alone
    # unless PIN_USER_BTN is defined; P1.02 beside it is driven high at boot (WB_IO2) and the QSPI pins belong to the flash.
    R(d,n('R'),'1k','LED1','LED1_A'); d.add(n('D'),'Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED1_A','K':'GND'},lcsc='C2297',fields={'Function':'ALIVE'})
    R(d,n('R'),'1k','LED2','LED2_A'); d.add(n('D'),'Device:LED','BLU','LED_SMD:LED_0805_2012Metric',{'A':'LED2_A','K':'GND'},lcsc='C2293',fields={'Function':'ACT'})
    R(d,'R53','1k','LED3','LED3_A'); d.add('D11','Device:LED','RED','LED_SMD:LED_0805_2012Metric',{'A':'LED3_A','K':'GND'},lcsc='C84256',fields={'Function':'FAULT'})
    usb_c(d,n,'LoRa','VUSB_LORA','CC1_L','CC2_L','USB_L_DP','USB_L_DN','USB_L_P','USB_L_N')
    d.block='Environment sensor and I2C expansion'
    d.add(n('U'),'Sensor_Humidity:SHT4x','SHT40-AD1B','Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad',{'VDD':'3V3_LORA','VSS':'GND','SDA':'I2C_SDA','SCL':'I2C_SCL'},lcsc='C2909890')
    C(d,n('C'),'100n/0603','3V3_LORA')
    n('J')      # J6 was the Qwiic I2C connector; removed 21 Dec 2026, J7 (2.54 mm through-hole, not fitted) is the I2C header
    d.add(n('J'),'Connector_Generic:Conn_01x04','I2C 2.54','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',{'1':'GND','2':'3V3_LORA','3':'I2C_SDA','4':'I2C_SCL'},in_bom=False,dnp=True)
    # SWD to the nRF52 for a J-Link, on the RAK side of the series resistors (21 Dec 2026; not fitted)
    d.add('J14','Connector_Generic:Conn_01x05','nRF SWD','Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical',{'1':'3V3_LORA','2':'LORA_SWDIO','3':'LORA_SWDCLK','4':'LORA_nRESET','5':'GND'},in_bom=False,dnp=True)
    d.block='Lines between the ESP32 and the RAK4630'
    R(d,n('R'),'2k2','MGMT_nRESET','LORA_nRESET'); R(d,n('R'),'470R','MGMT_SWDCLK','LORA_SWDCLK'); R(d,n('R'),'470R','MGMT_SWDIO','LORA_SWDIO')
    R(d,n('R'),'470R','MGMT_UART_TX','LORA_UART_RX'); R(d,n('R'),'470R','LORA_UART_TX','MGMT_UART_RX')
    R(d,n('R'),'470R','MGMT_SDA','I2C_SDA'); R(d,n('R'),'470R','MGMT_SCL','I2C_SCL'); R(d,n('R'),'470R','MGMT_AUX','LORA_AUX')
    # ================================================================== management MCU
    d.block='ESP32 supply: VSYS, 3.3 V buck-boost and 1.8 V'
    # U10 is switched by the USB input (22 Dec 2026), not by back-feed: CE is on the USB socket's VBUS, so the battery path
    # is off whenever USB is higher than the battery rail by 80 mV, at any current, and VSYS then runs from D9. With
    # CE on VSYS (TI's 'always-on reverse current blocking', as on P1's Walter adapter) the part only opens once 0.5 A
    # (typical) to 1 A flows back; a source that gives less charges the battery without limit. R52 holds CE at ground
    # when no USB is plugged in. CE has no series resistor on purpose: nothing in the blocking path can go open.
    d.add(n('U'),'Power_Management:LM66100DCK','LM66100','Package_TO_SOT_SMD:SOT-363_SC-70-6',{'VIN':'VLOAD','GND':'GND','~{CE}':'VUSB_ESP','NC':NC,'ST':NC,'VOUT':'VSYS'},lcsc='C2869734',fields={'FT Rotation Offset':'90'})
    R(d,'R52','10k/0603','VUSB_ESP','GND')
    d.add(n('D'),'Device:D_Schottky','B5819W','Diode_SMD:D_SOD-123',{'A':'VUSB_ESP','K':'VSYS'},lcsc='C8598')
    C(d,n('C'),'100u 6.3V','VSYS'); C(d,n('C'),'22u','VSYS'); C(d,n('C'),'22u','VSYS')
    d.add(n('U'),'TwinOak:TPS63001','TPS63001','Package_SON:Texas_DRC0010J',{'VIN':'VSYS','VINA':'VSYS','EN':'VSYS','PS/SYNC':'PS_SYNC_E','L1':'LXE1','L2':'LXE2','VOUT':'3V3_MGMT','FB':'3V3_MGMT','PGND':'GND','GND':'GND','PAD':'GND'},lcsc='C28060')
    d.add(n('L'),'Device:L','2u2','Inductor_SMD:L_Coilcraft_LPS4018',{'1':'LXE1','2':'LXE2'},lcsc='C4354938')
    R(d,n('R'),'100k','PS_SYNC_E','GND'); C(d,n('C'),'10u','VSYS'); C(d,n('C'),'100n/0603','VSYS'); C(d,n('C'),'22u','3V3_MGMT'); C(d,n('C'),'22u','3V3_MGMT'); C(d,n('C'),'100n/0603','3V3_MGMT')
    d.add(n('U'),'Regulator_Linear:XC6206PxxxMR','XC6206P182MR','Package_TO_SOT_SMD:SOT-23',{'VI':'3V3_MGMT','VO':'1V8_MGMT','GND':'GND'},lcsc='C21659')
    C(d,n('C'),'1u/0603','3V3_MGMT'); C(d,n('C'),'1u/0603','1V8_MGMT')
    d.block='ESP32-S3'
    e={'3V3':'3V3_MGMT','GND':'GND','EN':'ESP_EN','IO0':'ESP_IO0','IO1':'MGMT_nRESET','IO2':'MGMT_SWDCLK','IO4':'MGMT_SWDIO','IO5':'LORA_PWR_KILL','IO6':'MGMT_AUX','IO7':'MGMT_UART_TX','IO8':'MGMT_UART_RX',
       'IO9':'MGMT_SDA','IO10':'MGMT_SCL','IO11':'I2C_PU','IO3':'ESP_IO3','IO46':'LTE_WAKE','IO45':'LTE_RST','IO14':'LTE_RX0','IO21':'LTE_RTS0','IO47':'LTE_CTS0','IO48':'LTE_TX0',
       'USB_D-':'USB_N','USB_D+':'USB_P','TXD0':'ESP_TXD0','RXD0':'ESP_RXD0','IO39':'LED','IO40':'LED_ACT','IO41':'LED_FAULT'}
    d.add(n('U'),'RF_Module:ESP32-S3-WROOM-1','ESP32-S3-WROOM-1-N16R2','TwinOak:ESP32-S3-WROOM-1_EdgeAntenna_NoVias',e,lcsc='C2913205',rest=NC)
    C(d,n('C'),'10u','3V3_MGMT'); C(d,n('C'),'100n/0603','3V3_MGMT')
    R(d,n('R'),'10k/0603','3V3_MGMT','ESP_EN'); C(d,n('C'),'1u/0603','ESP_EN'); d.add(n('SW'),'Switch:SW_Push',BUTTON,'TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'ESP_EN'},lcsc='C2837531',fields={'Function':'RESET ESP'})
    R(d,n('R'),'10k/0603','3V3_MGMT','ESP_IO0'); d.add(n('SW'),'Switch:SW_Push',BUTTON,'TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'ESP_IO0'},lcsc='C2837531',fields={'Function':'BOOT'})
    R(d,n('R'),'10k/0603','I2C_PU','MGMT_SDA'); R(d,n('R'),'10k/0603','I2C_PU','MGMT_SCL')
    # green IO39 = alive, blue IO40 = activity, red IO41 = fault code; none of the three is an RTC pin, so all are dark in deep sleep
    R(d,n('R'),'1k','LED','LED_A'); d.add(n('D'),'Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED_A','K':'GND'},lcsc='C2297',fields={'Function':'ALIVE'})
    R(d,'R54','1k','LED_ACT','LED_ACT_A'); d.add('D12','Device:LED','BLU','LED_SMD:LED_0805_2012Metric',{'A':'LED_ACT_A','K':'GND'},lcsc='C2293',fields={'Function':'ACT'})
    R(d,'R55','1k','LED_FAULT','LED_FAULT_A'); d.add('D13','Device:LED','RED','LED_SMD:LED_0805_2012Metric',{'A':'LED_FAULT_A','K':'GND'},lcsc='C84256',fields={'Function':'FAULT'})
    # STATUS (23 Dec 2026): hardware only. While SW5 is held, one amber LED per rail shows that the rail has power, with
    # blank or hung firmware too. Released, the cathodes float and nothing flows (an LED of a dead rail is reverse biased).
    for r,dd,rail,fn in (('R56','D14','VSYS','PWR VSYS'),('R57','D15','3V3_LORA','PWR LORA'),('R58','D16','3V3_MGMT','PWR MGMT')):
        R(d,r,'1k',rail,'STATUS_A_'+rail); d.add(dd,'Device:LED','AMB','LED_SMD:LED_0805_2012Metric',{'A':'STATUS_A_'+rail,'K':'STATUS_K'},lcsc='C2296',fields={'Function':fn})
    d.add('SW5','Switch:SW_Push',BUTTON,'TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'STATUS_K'},lcsc='C2837531',fields={'Function':'STATUS'})
    d.add(n('J'),'Connector_Generic:Conn_01x06','RECOVERY','Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',{'1':'VSYS','2':'ESP_TXD0','3':'ESP_RXD0','4':'ESP_EN','5':'ESP_IO0','6':'GND'},in_bom=False,dnp=True)
    tp(d,'TP1','ESP_IO3','IO3')
    usb_c(d,n,'ESP32','VUSB_ESP','CC1','CC2','USB_DP','USB_DN','USB_P','USB_N')
    # ================================================================== modem
    d.block='Modem GM02S'
    g={'VBAT':'VSYS','GND':'GND','1V8':'1V8_LTE','RESETN':'LTE_RST','WAKE0':'LTE_WAKE','GPIO12/TXD0':'LTE_TX0','GPIO13/RXD0':'LTE_RX0','RTS0':'LTE_RTS0','GPIO14/CTS0':'LTE_CTS0',
       'TXD1':'LTE_TX1','RXD1':'LTE_RX1','RTS1':'LTE_RTS1','CTS1':'LTE_CTS1','GPIO15/TXD2':'LTE_TX2','GPIO16/RXD2':'LTE_RX2','GPIO2/PS_STATUS':'LTE_PS_STATUS','RES/FFF_FFH':'LTE_FFF',
       'JTAG_TMS':'LTE_TMS','JTAG_TDI':'LTE_TDI','JTAG_TDO':'LTE_TDO','JTAG_TCK':'LTE_TCK','JTAG_TRSTN':'LTE_TRSTN','LTE_ANT':'LTE_ANT',
       'SIM0_VCC':'VSIM','SIM0_RSTN':'SIM_RST','SIM0_CLK':'SIM_CLK','SIM0_IO':'SIM_IO','SIM0_DETECT':'SIM_DETECT'}
    d.add(n('U'),'TwinOak:GM02S','GM02S','TwinOak:Sequans_GM02S_LGA-120_16.3x17.0mm',g,lcsc='C5749178',rest=NC,fields={'Sourcing':'Not stocked at JLCPCB (12 Dec 2026): buy and consign, e.g. DigiKey GM02S or GM02SP-GP02RBAQRx (pin compatible)'})
    C(d,n('C'),'100n/0603','VSYS'); C(d,n('C'),'10u','VSYS'); C(d,n('C'),'100n/0603','1V8_LTE')
    R(d,n('R'),'100k/0603','LTE_WAKE','GND'); R(d,n('R'),'100k/0603','3V3_MGMT','LTE_RTS0'); R(d,n('R'),'100k/0603','1V8_MGMT','LTE_CTS0')
    R(d,n('R'),'100k/0603','3V3_MGMT','LTE_RTS1'); R(d,n('R'),'100k/0603','1V8_MGMT','LTE_CTS1'); R(d,n('R'),'100k/0603','LTE_PS_STATUS','GND'); R(d,n('R'),'100k/0603','LTE_FFF','GND')
    # the Walter's 0R + two DNP shunts (pi-match footprint) in the feed are left out: the modem pad runs straight to the U.FL
    d.add(n('J'),'Connector:Conn_Coaxial','LTE ANT (U.FL)','Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical',{'In':'LTE_ANT','Ext':'GND'},lcsc='C88374')
    # modem service ports (21 Dec 2026): two 2.54 mm through-hole 1x8 headers, not fitted; pin 1 is the 1.8 V reference.
    # UART1 (debug and upgrade) has its RTS/CTS on J12, because RTS1 is pulled high and the port is of no use without it;
    # the boot mode pin RES/FFF_FFH is on J13. The modem's TXD pins are its inputs: an adapter's TX goes to TX.
    # They replace the test pads TP2-TP8 and TP18-TP24.
    d.add('J12','Connector_Generic:Conn_01x08','LTE UART','Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',{'1':'1V8_LTE','2':'LTE_TX1','3':'LTE_RX1','4':'LTE_RTS1','5':'LTE_CTS1','6':'LTE_TX2','7':'LTE_RX2','8':'GND'},in_bom=False,dnp=True)
    d.add('J13','Connector_Generic:Conn_01x08','LTE JTAG','Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',{'1':'1V8_LTE','2':'LTE_TMS','3':'LTE_TDI','4':'LTE_TDO','5':'LTE_TCK','6':'LTE_TRSTN','7':'LTE_FFF','8':'GND'},in_bom=False,dnp=True)
    d.block='SIM'
    d.add(n('J'),'TwinOak:NanoSIM_7P_CD','NANO SIM','TwinOak:SIM_Nano_SHOUHAN_7P_H1.37',{'VCC':'VSIM','RST':'SIM_RST','CLK':'SIM_CLK','I/O':'SIM_IO','VPP':NC,'GND':'GND','CD':'SIM_DETECT','SH':'GND'},lcsc='C7529384')
    C(d,n('C'),'100n/0603','VSIM'); R(d,n('R'),'4k7/0603','VSIM','SIM_IO')
    # Card detect (23 Dec 2026). SIM0_DETECT is active high (high = card present). The holder's CD contact is closed to GND
    # with no card and opens with a card in (SHOU HAN's drawing: 'NORMAL: SHORT, INSERTING CARD: OPEN'), so CD goes straight
    # to SIM_DETECT and R51 pulls it up to the module's own 1.8 V (not to VSIM, which the modem only switches on once it has
    # seen a card). The circuit taken out on 21 Dec (SI2301 with CD on its gate) had the contact the other way round and
    # would have told the modem 'no card' with a card in: do not bring it back.
    R(d,n('R'),'100k/0603','1V8_LTE','SIM_DETECT')
    # test points
    d.block='Panel input and master switch'
    for t,net in [('TP9','GND'),('TP10','PANEL_SHUNT'),('TP11','VMAIN'),('TP12','VLOAD'),('TP13','VCELL')]: tp(d,t,net)
    d.block='LoRa rail 3V3_LORA with kill'
    for t,net in [('TP14','3V3_LORA'),('TP15','3V3_AON')]: tp(d,t,net)
    d.block='ESP32 supply: VSYS, 3.3 V buck-boost and 1.8 V'
    for t,net in [('TP16','VSYS'),('TP17','3V3_MGMT')]: tp(d,t,net)
    return d
if __name__=='__main__':
    d=repeater(); nn=d.nets()
    print(d.name,'parts',len(d.comps),'nets',len(nn),'single-pin nets:',sorted(d.check()))
    import collections
    bom=collections.Counter((c.value,c.fp,c.lcsc) for c in d.comps.values() if c.in_bom and not c.dnp)
    print('  BOM lines',len(bom),'placed parts',sum(bom.values()))
    blk=collections.OrderedDict()
    for r in d.order: blk.setdefault(d.comps[r].block,[]).append(r)
    for b,rs in blk.items(): print(' ',b,':',' '.join(rs))
