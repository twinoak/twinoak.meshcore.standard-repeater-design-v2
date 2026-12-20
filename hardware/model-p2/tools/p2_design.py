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
- the modem service header is replaced by test pads TP18-TP24 on the back, behind the modem;
- no NTC connector: the charger's NTC RT1 is fitted on the board (front, between the holders);
- the battery wire pads W1, the modem's DNP reset capacitor, the 0R/DNP pi footprint in the LTE feed and the
  DNP 'SIM present' link are left out (12 Dec 2026);
- an I2C expansion connector (Qwiic / STEMMA QT) and a 2.54 mm footprint beside it;
- USB-C receptacles are vertical and fully through-hole: HRO TYPE-C-31-D-16B (10 mm high), made for 1.6 mm boards;
- the bulk capacitor on VLOAD+ is a 6.3 x 7.7 mm polymer part (was 8 x 10.5 mm electrolytic).

P2 rev C (20 December 2026): the same circuit on a board made for the floor of a Gainta HQ011EMS (248 x 147 mm, ten
holes on the enclosure's M3.5 bosses). Nothing changes in the netlist or the parts list; what moves is on the board
(tools/boards.py): the holders are on the front, because the back lies on the enclosure floor, the modem service pads
TP18-TP24 are on the front too, and a sysmocom cf866.5-kt30 cavity filter is screwed onto the board beside the
RAK4630 (a mechanical footprint, FL1, not in the schematic: the radio reaches it by a U.FL to SMA lead).

P2 rev D (20 December 2026, branch Test-of-using-Walter-in-P2): the management computer is a DPTechnics Walter on a
socket again, as on P1, instead of an ESP32-S3 and a GM02S built onto the board. Gone with them: the ESP32's 3.3 V
converter and 1.8 V regulator, its USB-C socket, the modem, the SIM holder, the LTE U.FL and the modem's service and
test pads (the Walter has its own USB-C, SIM holder and U.FL sockets). What P1's Walter adapter carried is here: the
LM66100 ideal diode from VLOAD+ to the Walter's VIN (CE on VOUT, so that 5 V on the Walter's USB-C cannot charge the
cells), 470 uF and 10 nF at VIN, a reset button and the UART0 recovery header. Kept from rev C: the series resistors to
the RAK4630, the second I2C master on IO9/IO10 with its switched pull-ups on IO11, the LED on IO39 and a boot button.
The Walter's pins are the ones the firmware already uses (walter-firmware docs/ARCHITECTURE.md section 2).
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
def usb_c(d,n,j,vbus,cc1,cc2,dp,dn,p,m):
    """USB-C receptacle, 5k1 on CC, ESD array, VBUS capacitor."""
    J=n('J'); d.add(J,'Connector:USB_C_Receptacle_USB2.0_16P','USB-C '+j,USBC,{'VBUS':vbus,'GND':'GND','SHIELD':'GND','CC1':cc1,'CC2':cc2,'D+':dp,'D-':dn,'SBU1':NC,'SBU2':NC},lcsc='C22464500')
    R(d,n('R'),'5k1',cc1,'GND'); R(d,n('R'),'5k1',cc2,'GND'); C(d,n('C'),'4u7',vbus)
    d.add(n('U'),'Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{'1':dp,'6':p,'3':dn,'4':m,'2':'GND','5':vbus},lcsc='C7519',fields={'FT Rotation Offset':'90'})
    return J
def pack(d,n,k):
    """One 3 x 18650 holder with the battery module's protection (P1 battery-module rev 1.2). PACK+ is BAT_RAW, PACK- is GND."""
    bm='B%d-'%k
    d.add(n('BT'),'TwinOak:BatteryHolder_3x18650_1S3P','3x 18650 (BH-18650-B5BA016)','TwinOak:BatteryHolder_MYOUNG_BH-18650-B5BA016_3x18650',
          {'1-':bm,'2-':bm,'3-':bm,'1+':'CELL%d_1'%k,'2+':'CELL%d_2'%k,'3+':'CELL%d_3'%k},lcsc='C19184086',dnp=True,fields={'Note':'Not fitted: hand-solder if onboard cells are wanted'})
    for i in (1,2,3):
        d.add(n('F'),'Device:Polyfuse','3A PTC','Fuse:Fuse_1812_4532Metric',{'1':'BAT_RAW','2':'CELL%d_%d'%(k,i)},lcsc='C702820')
    d.add(n('U'),'Battery_Management:BQ297xy','BQ29700DSER','Package_SON:WSON-6_1.5x1.5mm_P0.5mm',{'NC':NC,'Cout':'CHG%d'%k,'Dout':'DSG%d'%k,'VSS':bm,'BAT':'PVDD%d'%k,'V-':'PVM%d'%k},lcsc='C183096')
    R(d,n('R'),'330R','BAT_RAW','PVDD%d'%k); C(d,n('C'),'100n','PVDD%d'%k,bm)
    R(d,n('R'),'2k2','PVM%d'%k,'GND'); C(d,n('C'),'100n','BAT_RAW','GND')
    for _ in (1,2):
        d.add(n('Q'),'TwinOak:FS8205A_SOT-23-6','FS8205A','Package_TO_SOT_SMD:SOT-23-6',{'1':bm,'2':'PFET%d'%k,'5':'PFET%d'%k,'6':'DSG%d'%k,'3':'GND','4':'CHG%d'%k},lcsc='C2830320')

def repeater():
    d=Design(NAME,'TwinOak Repeater P2','P2-D',LIB,
        ['Single board: charger, telemetry, RAK4630 LoRa,',
         'Walter (ESP32-S3 + GM02SP) on a socket, optional 1S6P 18650 cells',
         'P1 + P2 rev A on one board; changes in README.md'])
    d.date='2026-12-20'
    n=Refs()
    # ================================================================== power
    d.block='Panel input and master switch'
    d.add(n('J'),'Connector:Screw_Terminal_01x02','PANEL 18V','TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm',{'1':'PANEL_IN','2':'GND'},lcsc='C5188434')
    d.add(n('J'),'Connector_Generic:Conn_01x04','MASTER SWITCH (ext.)','Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical',{'1':'PANEL_RAW','2':'PANEL+','3':'BAT_RAW','4':'BAT+'},lcsc='C594232')
    R(d,n('R'),'0R/2512','PANEL_RAW','PANEL+').value='LINK 0R'
    R(d,n('R'),'0R/2512','BAT_RAW','BAT+').value='LINK 0R'
    d.add(n('D'),'Device:D_Zener','SMBJ26A','Diode_SMD:D_SMB',{'K':'PANEL_IN','A':'GND'},lcsc='C123820')
    d.add(n('D'),'Device:D_Schottky','SS54','Diode_SMD:D_SMA',{'A':'PANEL_IN','K':'PANEL_RAW'},lcsc='C22452')
    R(d,'RS1','0R10 1%','PANEL+','PANEL_SNS')
    d.add(n('D'),'Device:D_Schottky','SS54','Diode_SMD:D_SMA',{'A':'PANEL_SNS','K':'VIN'},lcsc='C22452')
    R(d,n('R'),'100k','PANEL_SNS','GND')
    d.block='MPPT charger BQ24650 (1S Li-ion, 4.20 V, 2 A)'
    d.add(n('U'),'Battery_Management:BQ24650','BQ24650RVA','TwinOak:Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm',
        {'VCC':'VIN','MPPSET':'MPPSET','STAT1':'STAT1','TS':'TS','STAT2':'STAT2','VREF':'VREF','TERM_EN':'VREF','VFB':'VFB','SRN':'VCC','SRP':'SRP','GND':'GND','REGN':'REGN','LODRV':'LODRV','PH':'PH','HIDRV':'HIDRV','BTST':'BTST'},lcsc='C53712',fields={'FT Rotation Offset':'-90'})
    C(d,n('C'),'10u 50V','VIN'); C(d,n('C'),'10u 50V','VIN'); C(d,n('C'),'100n','VIN'); C(d,n('C'),'1u','VIN')
    R(d,n('R'),'499k 1%','VIN','MPPSET'); R(d,n('R'),'36k 1%','MPPSET','GND')
    d.add(n('Q'),'TwinOak:NMOS_SOIC8','Si4840BDY','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'D':'VIN','S':'PH','G':'HIDRV'},lcsc='C558269')
    d.add(n('Q'),'TwinOak:NMOS_SOIC8','Si4840BDY','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'D':'PH','S':'GND','G':'LODRV'},lcsc='C558269')
    d.add(n('D'),'Device:D_Schottky','BAT42W','Diode_SMD:D_SOD-123',{'K':'BTST','A':'REGN'},lcsc='C134396')
    C(d,n('C'),'100n','BTST','PH'); C(d,n('C'),'1u','REGN'); C(d,n('C'),'1u','VREF')
    d.add(n('L'),'Device:L','10u','Inductor_SMD:L_Vishay_IHLP-4040',{'1':'PH','2':'SRP'},lcsc='C845066')
    r=R(d,n('R'),'0R','PH','SNUB',dnp=True); r.value='2R2 DNP'; r.lcsc=''
    d.add(n('C'),'Device:C','1n DNP',C0805,{'1':'SNUB','2':'GND'},dnp=True)
    C(d,n('C'),'10u/1206','SRP'); C(d,n('C'),'10u/1206','SRP'); C(d,n('C'),'100n','SRP','VCC')
    R(d,'RS2','0R02 1%','SRP','VCC'); C(d,n('C'),'10u/1206','VCC')
    R(d,n('R'),'499k 1%','VCC','VFB'); R(d,n('R'),'499k 1%','VFB','GND')
    R(d,n('R'),'5k23 1%','VREF','TS'); R(d,n('R'),'30k1 1%','TS','GND')
    R(d,n('R'),'2k','VREF','LED_CHG'); d.add(n('D'),'Device:LED','CHG (RED)','LED_SMD:LED_0805_2012Metric',{'A':'LED_CHG','K':'STAT1'},lcsc='C84256')
    R(d,n('R'),'2k','VREF','LED_DONE'); d.add(n('D'),'Device:LED','DONE (GRN)','LED_SMD:LED_0805_2012Metric',{'A':'LED_DONE','K':'STAT2'},lcsc='C2297')
    d.block='Battery: external pack, onboard cells and NTC'
    d.add(n('J'),'Connector_Generic:Conn_01x02','BATTERY (PH)','Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',{'1':'GND','2':'BAT_RAW'},lcsc='C131337',fields={'FT Rotation Offset':'180'})
    n('J')      # J4 was the NTC connector; removed 12 Dec 2026, the number is left unused so the other connectors keep theirs
    d.add('RT1','Device:Thermistor_NTC','10k B3450','Resistor_SMD:R_0805_2012Metric',{'1':'TS','2':'GND'},lcsc='C316395',
          fields={'MPN':'Sunlord SDNT2012X103F3450FTF','Note':'Charger NTC on the board, front, between the two holders'})
    pack(d,n,1); pack(d,n,2)
    d.add(n('F'),'Device:Polyfuse','PTC 3A','Fuse:Fuse_1812_4532Metric',{'1':'VBAT','2':'BAT+'},lcsc='C702820')
    R(d,'RS3','0R02 1%','VCC','VBAT'); R(d,'RS4','0R05 1%','VCC','VLOAD+')
    C(d,n('C'),'470u 10V','VLOAD+'); C(d,n('C'),'100n','VLOAD+')
    # ================================================================== telemetry, LoRa
    d.block='Telemetry INA3221 (0x42) and always-on 3.3 V'
    d.add(n('U'),'Power_Management:INA3221','INA3221','Package_DFN_QFN:Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm',
        {'IN+1':'PANEL+','IN-1':'PANEL_SNS','IN+2':'VCC','IN-2':'VBAT','IN+3':'VCC','IN-3':'VLOAD+','GND':'GND','EP':'GND','VS':'3V3_AON','VPU':'3V3_AON','A0':'I2C_SDA','SCL':'I2C_SCL','SDA':'I2C_SDA','WARNING':NC,'CRITICAL':NC,'PV':NC,'TC':NC},lcsc='C181255')
    d.add(n('U'),'Regulator_Linear:MCP1700x-330xxTT','MCP1700-3.3','Package_TO_SOT_SMD:SOT-23',{'VI':'VCC','VO':'3V3_AON','GND':'GND'},lcsc='C39051')
    C(d,n('C'),'1u','VCC'); C(d,n('C'),'1u','3V3_AON'); C(d,n('C'),'100n','3V3_AON')
    d.block='LoRa rail 3V3_LORA with kill'
    d.add(n('U'),'TwinOak:TPS63001','TPS63001','Package_SON:Texas_DRC0010J',{'VIN':'VLOAD+','VINA':'VLOAD+','EN':'LORA_EN','PS/SYNC':'PS_SYNC','L1':'LXL1','L2':'LXL2','VOUT':'3V3_LORA','FB':'3V3_LORA','PGND':'GND','GND':'GND','PAD':'GND'},lcsc='C28060')
    d.add(n('L'),'Device:L','2u2','Inductor_SMD:L_Coilcraft_LPS4018',{'1':'LXL1','2':'LXL2'},lcsc='C4354938')
    C(d,n('C'),'10u','VLOAD+'); C(d,n('C'),'100n/0603','VLOAD+'); C(d,n('C'),'22u','3V3_LORA'); C(d,n('C'),'22u','3V3_LORA'); C(d,n('C'),'100n/0603','3V3_LORA')
    R(d,n('R'),'10k','LORA_PWR_KILL','KILL_G'); R(d,n('R'),'100k','KILL_G','GND'); C(d,n('C'),'1u/0603','KILL_G')
    d.add(n('Q'),'Transistor_FET:2N7002','2N7002','Package_TO_SOT_SMD:SOT-23',{'G':'KILL_G','S':'GND','D':'LORA_EN'},lcsc='C8545')
    R(d,n('R'),'100k','VLOAD+','LORA_EN'); R(d,n('R'),'100k','PS_SYNC','GND')
    d.add(n('JP'),'Jumper:SolderJumper_2_Open','PWM_MODE','Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm',{'1':'VLOAD+','2':'PS_SYNC'},in_bom=False)
    d.block='RAK4630'
    rk={'VBUS':'VBUS_L','USB-':'USB_L_N','USB+':'USB_L_P','P0.13/I2C_SDA':'I2C_SDA','P0.14/I2C_SCL':'I2C_SCL','P0.15/UART2_RX':'LORA_UART_RX','P0.16/UART2_TX':'LORA_UART_TX','P0.17/UART2_DE':'LORA_AUX',
        'NRF_RESET':'LORA_nRESET','SWDCLK':'LORA_SWDCLK','SWDIO':'LORA_SWDIO','VBAT_SX':'3V3_LORA','VBAT_IO_SX':'3V3_LORA','VDD_NRF':'3V3_LORA','VBAT_NRF':'3V3_LORA','P1.03/LED1':'LED1','P1.04/LED2':'LED2','GND':'GND'}
    d.add(n('U'),'TwinOak:RAK4630','RAK4630-8-SM-I','TwinOak:RAK4630',rk,lcsc='C32315253',rest=NC)
    C(d,n('C'),'100n','3V3_LORA'); C(d,n('C'),'10u','3V3_LORA'); C(d,n('C'),'100u 6.3V','3V3_LORA'); C(d,n('C'),'100u 6.3V','3V3_LORA')
    R(d,n('R'),'2k2','3V3_LORA','I2C_SCL'); R(d,n('R'),'2k2','3V3_LORA','I2C_SDA')
    C(d,n('C'),'220n/0603','LORA_nRESET')
    d.add(n('SW'),'Switch:SW_Push','RESET LoRa','TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'LORA_nRESET'},lcsc='C2837531')
    R(d,n('R'),'1k','LED1','LED1_A'); d.add(n('D'),'Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED1_A','K':'GND'},lcsc='C2297')
    R(d,n('R'),'1k','LED2','LED2_A'); d.add(n('D'),'Device:LED','BLU','LED_SMD:LED_0805_2012Metric',{'A':'LED2_A','K':'GND'},lcsc='C2293')
    usb_c(d,n,'LoRa','VBUS_L','CC1_L','CC2_L','USB_L_DP','USB_L_DN','USB_L_P','USB_L_N')
    d.block='Environment sensor and I2C expansion'
    d.add(n('U'),'Sensor_Humidity:SHT4x','SHT40-AD1B','Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad',{'VDD':'3V3_LORA','VSS':'GND','SDA':'I2C_SDA','SCL':'I2C_SCL'},lcsc='C2909890')
    C(d,n('C'),'100n/0603','3V3_LORA')
    d.add(n('J'),'Connector_Generic:Conn_01x04','I2C (Qwiic)','Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal',{'1':'GND','2':'3V3_LORA','3':'I2C_SDA','4':'I2C_SCL'},lcsc='C160404')
    d.add(n('J'),'Connector_Generic:Conn_01x04','I2C 2.54','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical_SMD_Pin1Left',{'1':'GND','2':'3V3_LORA','3':'I2C_SDA','4':'I2C_SCL'},in_bom=False,dnp=True)
    d.block='Lines between the Walter and the RAK4630'
    R(d,n('R'),'2k2','MGMT_nRESET','LORA_nRESET'); R(d,n('R'),'470R','MGMT_SWDCLK','LORA_SWDCLK'); R(d,n('R'),'470R','MGMT_SWDIO','LORA_SWDIO')
    R(d,n('R'),'470R','MGMT_UART_TX','LORA_UART_RX'); R(d,n('R'),'470R','LORA_UART_TX','MGMT_UART_RX')
    R(d,n('R'),'470R','MGMT_SDA','I2C_SDA'); R(d,n('R'),'470R','MGMT_SCL','I2C_SCL'); R(d,n('R'),'470R','MGMT_AUX','LORA_AUX')
    # ================================================================== management: a Walter on a socket (as P1's Walter adapter)
    d.block='Walter supply'
    # ideal diode with CE on VOUT: the Walter's USB-C VBUS and its VIN pin are one node, so 5 V from a PC must not reach
    # the cells through RS4 (P1 INTERCONNECT.md, "Walter USB / local flashing", and the correction of 2026-10-22)
    d.add(n('U'),'Power_Management:LM66100DCK','LM66100','Package_TO_SOT_SMD:SOT-363_SC-70-6',{'VIN':'VLOAD+','GND':'GND','~{CE}':'WALTER_VIN','NC':NC,'ST':NC,'VOUT':'WALTER_VIN'},lcsc='C2832141',fields={'FT Rotation Offset':'90'})
    C(d,n('C'),'100n','VLOAD+')
    d.add(n('C'),'Device:C_Polarized','470u 16V','Capacitor_SMD:CP_Elec_8x10',{'1':'WALTER_VIN','2':'GND'},lcsc='C5246530',fields={'MPN':'Honor Elec HV1C477M0810PZ (alt. HV1E477M0810PZ 25 V, C5246546)','FT Rotation Offset':'180'})
    C(d,n('C'),'10n/0603','WALTER_VIN')
    d.block='Walter'
    w={'~{RESET}':'WALTER_nRST','RX0/IO44':'WALTER_RX0','TX0/IO43':'WALTER_TX0','IO0/~{3V3-EN}':'WALTER_IO0','IO1':'MGMT_nRESET','IO2':'MGMT_SWDCLK','IO4':'MGMT_SWDIO','IO5':'LORA_PWR_KILL','IO6':'MGMT_AUX',
       'IO7':'MGMT_UART_TX','IO8':'MGMT_UART_RX','IO9':'MGMT_SDA','IO10':'MGMT_SCL','IO11':'I2C_PU','IO39':'LED','3V3':'WALTER_3V3','GND':'GND','VIN':'WALTER_VIN'}
    d.add(n('U'),'TwinOak:DPT_Walter','Walter (on sockets)','TwinOak:walter-socket',w,rest=NC,dnp=True,in_bom=False,
          fields={'Note':'Hand-fitted: two 1x14 sockets, 2.54 mm, 8.5 mm high (Wurth 61301411821, Multicomp 2212S-14SG-85 or Samtec SSW-114-01-T-S), then the Walter. USB-C end at pin 1 / pin 28','MPN':'DPTechnics Walter'})
    d.add(n('SW'),'Switch:SW_Push','RESET Walter','TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'WALTER_nRST'},lcsc='C2837531')
    d.add(n('SW'),'Switch:SW_Push','BOOT','TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'WALTER_IO0'},lcsc='C2837531')
    R(d,n('R'),'10k/0603','I2C_PU','MGMT_SDA'); R(d,n('R'),'10k/0603','I2C_PU','MGMT_SCL')
    R(d,n('R'),'1k','LED','LED_A'); d.add(n('D'),'Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED_A','K':'GND'},lcsc='C2297')
    d.add(n('J'),'Connector_Generic:Conn_01x06','RECOVERY','Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical_SMD_Pin1Left',{'1':'WALTER_VIN','2':'WALTER_TX0','3':'WALTER_RX0','4':'WALTER_nRST','5':'WALTER_IO0','6':'GND'},in_bom=False,dnp=True)
    # test points
    d.block='Panel input and master switch'
    for t,net in [('TP9','GND'),('TP10','PANEL_SNS'),('TP11','VCC'),('TP12','VLOAD+'),('TP13','BAT_RAW')]: tp(d,t,net)
    d.block='LoRa rail 3V3_LORA with kill'
    for t,net in [('TP14','3V3_LORA'),('TP15','3V3_AON')]: tp(d,t,net)
    d.block='Walter supply'
    tp(d,'TP16','WALTER_VIN')
    d.block='Walter'
    tp(d,'TP17','WALTER_3V3','3V3 OUT')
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
