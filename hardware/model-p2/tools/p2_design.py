"""TwinOak Standard Repeater, model P2: the three boards as data. One source for schematics and boards."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from design import *
WROOT='/work' if os.path.exists('/work/p2') else '/opt/kc/root/work'
LIB={'TwinOak':WROOT+'/p2/lib/TwinOak.kicad_sym'}
SOCKET='Connector_PinSocket_2.54mm:PinSocket_2x08_P2.54mm_Vertical_SMD'
HEADER='Connector_PinHeader_2.54mm:PinHeader_2x08_P2.54mm_Vertical'
TP='TestPoint:TestPoint_Pad_D1.5mm'
# ---- the card interface, by slot pin (same numbering on the baseboard socket and on the card header)
LORA_SLOT={1:'GND',2:'GND',3:'3V3_LORA',4:'3V3_LORA',5:'LORA_nRESET',6:'GND',7:'LORA_SWDCLK',8:'LORA_SWDIO',9:'LORA_UART_RX',10:'LORA_UART_TX',
           11:'I2C_SDA',12:'I2C_SCL',13:'LORA_AUX',14:'GND',15:NC,16:NC}
LTE_SLOT={1:'GND',2:'GND',3:NC,4:NC,5:'MGMT_nRESET',6:'GND',7:'MGMT_SWDCLK',8:'MGMT_SWDIO',9:'MGMT_UART_TX',10:'MGMT_UART_RX',
          11:'MGMT_SDA',12:'MGMT_SCL',13:'MGMT_AUX',14:'LORA_PWR_KILL',15:'VLOAD+',16:'VLOAD+'}
def tp(d,ref,net,val=None):
    d.add(ref,'Connector:TestPoint',val or net,TP,{'1':net},in_bom=False)

def baseboard():
    d=Design('p2-baseboard','TwinOak Standard Repeater P2 - baseboard','P2-0.1',LIB,
        ['Power, charger, telemetry, LoRa rail with kill, and the two card slots','Circuits carried over from P1 connector boards A and B; changes listed in DESIGN.md'])
    # ---------------- panel input, master switch
    d.block='Panel input and master switch'
    d.add('J2','Connector:Screw_Terminal_01x02','PANEL_18V','TerminalBlock:TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm',{'1':'PANEL_IN','2':'GND'},lcsc='C5188434')
    d.add('D5','Device:D_Zener','SMBJ26A','Diode_SMD:D_SMB',{'K':'PANEL_IN','A':'GND'},lcsc='C123820')
    d.add('D4','Device:D_Schottky','SS54','Diode_SMD:D_SMA',{'A':'PANEL_IN','K':'PANEL_RAW'},lcsc='C22452')
    d.add('SW1','TwinOak:SW_DPDT_6P','PWR_KILL','TwinOak:SW_Toggle_CAX_MTS202C3D1_RightAngle',{'A1':'PANEL_RAW','COM1':'PANEL+','B1':NC,'A2':'BAT_RAW','COM2':'BAT+','B2':NC},lcsc='C55159901')
    R(d,'RS2','0R10 1%','PANEL+','PANEL_SNS')
    d.add('D6','Device:D_Schottky','SS54','Diode_SMD:D_SMA',{'A':'PANEL_SNS','K':'VIN'},lcsc='C22452')
    R(d,'R9','100k','PANEL_SNS','GND')
    # ---------------- charger
    d.block='MPPT charger BQ24650 (1S Li-ion, 4.20 V, 2 A)'
    d.add('U1','Battery_Management:BQ24650','BQ24650RVA','TwinOak:Texas_RVA0016A_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.1x2.1mm',
        {'VCC':'VIN','MPPSET':'MPPSET','STAT1':'STAT1','TS':'TS','STAT2':'STAT2','VREF':'VREF','TERM_EN':'VREF','VFB':'VFB','SRN':'VCC','SRP':'SRP','GND':'GND','REGN':'REGN','LODRV':'LODRV','PH':'PH','HIDRV':'HIDRV','BTST':'BTST'},lcsc='C53712',fields={'FT Rotation Offset':'-90'})
    C(d,'C1','10u 50V','VIN'); C(d,'C2','10u 50V','VIN'); C(d,'C3','100n','VIN'); C(d,'C4','1u','VIN')
    R(d,'R1','499k 1%','VIN','MPPSET'); R(d,'R2','36k 1%','MPPSET','GND')
    d.add('Q1','TwinOak:NMOS_SOIC8','Si4840BDY','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'D':'VIN','S':'PH','G':'HIDRV'},lcsc='C558269')
    d.add('Q2','TwinOak:NMOS_SOIC8','Si4840BDY','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'D':'PH','S':'GND','G':'LODRV'},lcsc='C558269')
    d.add('D1','Device:D_Schottky','BAT42W','Diode_SMD:D_SOD-123',{'K':'BTST','A':'REGN'},lcsc='C134396')
    C(d,'C5','100n','BTST','PH'); C(d,'C6','1u','REGN'); C(d,'C7','1u','VREF')
    d.add('L1','Device:L','10u','Inductor_SMD:L_Vishay_IHLP-4040',{'1':'PH','2':'SRP'},lcsc='C845066')
    R(d,'R11','0R','PH','SNUB',dnp=True); d.comps['R11'].value='2R2 DNP'; d.comps['R11'].lcsc=''
    d.add('C13','Device:C','1n DNP',C0805,{'1':'SNUB','2':'GND'},dnp=True)
    C(d,'C8','10u/1206','SRP'); C(d,'C9','10u/1206','SRP'); C(d,'C10','100n','SRP','VCC')
    R(d,'RS1','0R02 1%','SRP','VCC'); C(d,'C11','10u/1206','VCC')
    R(d,'R3','499k 1%','VCC','VFB'); R(d,'R4','499k 1%','VFB','GND')
    R(d,'R5','5k23 1%','VREF','TS'); R(d,'R6','30k1 1%','TS','GND')
    R(d,'R7','2k','VREF','LED_CHG'); d.add('D2','Device:LED','CHG (RED)','LED_SMD:LED_0805_2012Metric',{'A':'LED_CHG','K':'STAT1'},lcsc='C84256')
    R(d,'R8','2k','VREF','LED_DONE'); d.add('D3','Device:LED','DONE (GRN)','LED_SMD:LED_0805_2012Metric',{'A':'LED_DONE','K':'STAT2'},lcsc='C2297')
    # ---------------- battery
    d.block='Battery, NTC and load path'
    d.add('J7','Connector_Generic:Conn_01x02','BATTERY (PH)','Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',{'1':'GND','2':'BAT_RAW'},lcsc='C131337',fields={'FT Rotation Offset':'180'})
    d.add('W1','Connector_Generic:Conn_01x02','BATTERY wires','TwinOak:SolderWire_Pigtail_1x02_P4.6mm_D1.0mm_Relief',{'1':'GND','2':'BAT_RAW'},in_bom=False)
    d.add('J6','Connector_Generic:Conn_01x02','NTC 10k B3435','Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',{'1':'TS','2':'GND'},lcsc='C131337',fields={'FT Rotation Offset':'180'})
    d.add('W2','Connector_Generic:Conn_01x02','NTC wires','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',{'1':'TS','2':'GND'},in_bom=False,dnp=True)
    d.add('F1','Device:Polyfuse','PTC 3A','Fuse:Fuse_1812_4532Metric',{'1':'VBAT','2':'BAT+'},lcsc='C702820')
    R(d,'RS3','0R02 1%','VCC','VBAT'); R(d,'RS4','0R05 1%','VCC','VLOAD+')
    d.add('C24','Device:C_Polarized','470u 16V','Capacitor_SMD:CP_Elec_8x10.5',{'1':'VLOAD+','2':'GND'},lcsc='C5246530',fields={'FT Rotation Offset':'180'})
    C(d,'C25','100n','VLOAD+')
    # ---------------- telemetry
    d.block='Telemetry INA3221 (0x42) and always-on 3.3 V'
    d.add('U2','Power_Management:INA3221','INA3221','Package_DFN_QFN:Texas_RGV0016A_VQFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm',
        {'IN+1':'PANEL+','IN-1':'PANEL_SNS','IN+2':'VCC','IN-2':'VBAT','IN+3':'VCC','IN-3':'VLOAD+','GND':'GND','EP':'GND','VS':'3V3_AON','VPU':'3V3_AON','A0':'I2C_SDA','SCL':'I2C_SCL','SDA':'I2C_SDA','WARNING':NC,'CRITICAL':NC,'PV':NC,'TC':NC},lcsc='C181255')
    d.add('U3','Regulator_Linear:MCP1700x-330xxTT','MCP1700-3.3','Package_TO_SOT_SMD:SOT-23',{'VI':'VCC','VO':'3V3_AON','GND':'GND'},lcsc='C39051')
    C(d,'C15','1u','VCC'); C(d,'C14','1u','3V3_AON'); C(d,'C12','100n','3V3_AON')
    # ---------------- LoRa rail
    d.block='LoRa rail 3V3_LORA with kill, and environment sensor'
    d.add('U4','TwinOak:TPS63001','TPS63001','Package_SON:Texas_DRC0010J',{'VIN':'VLOAD+','VINA':'VLOAD+','EN':'LORA_EN','PS/SYNC':'PS_SYNC','L1':'LX1','L2':'LX2','VOUT':'3V3_LORA','FB':'3V3_LORA','PGND':'GND','GND':'GND','PAD':'GND'},lcsc='C28060')
    d.add('L2','Device:L','2u2','Inductor_SMD:L_Coilcraft_LPS4018',{'1':'LX1','2':'LX2'},lcsc='C4354938')
    C(d,'C16','10u','VLOAD+'); C(d,'C17','100n/0603','VLOAD+'); C(d,'C19','22u','3V3_LORA'); C(d,'C20','22u','3V3_LORA'); C(d,'C21','100n/0603','3V3_LORA')
    R(d,'R12','10k','LORA_PWR_KILL','KILL_G'); R(d,'R13','100k','KILL_G','GND'); C(d,'C18','1u/0603','KILL_G')
    d.add('Q3','Transistor_FET:2N7002','2N7002','Package_TO_SOT_SMD:SOT-23',{'G':'KILL_G','S':'GND','D':'LORA_EN'},lcsc='C8545')
    R(d,'R14','100k','VLOAD+','LORA_EN'); R(d,'R15','100k','PS_SYNC','GND')
    d.add('JP1','Connector_Generic:Conn_01x02','PWM_MODE','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',{'1':'VLOAD+','2':'PS_SYNC'},in_bom=False,dnp=True)
    d.add('D7','Device:D_Zener','T03LC DNP','Diode_SMD:D_SOD-323',{'K':'3V3_LORA','A':'GND'},dnp=True)
    d.add('U5','Sensor:BME280','BME280','Package_LGA:Bosch_LGA-8_2.5x2.5mm_P0.65mm_ClockwisePinNumbering',{'VDD':'3V3_LORA','VDDIO':'3V3_LORA','CSB':'3V3_LORA','SDO':'GND','GND':'GND','SDI':'I2C_SDA','SCK':'I2C_SCL'},lcsc='C92489')
    C(d,'C22','100n/0603','3V3_LORA'); C(d,'C23','100n/0603','3V3_LORA')
    d.add('J8','Connector_Generic:Conn_01x04','J_ENV','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',{'1':'3V3_LORA','2':'GND','3':'I2C_SDA','4':'I2C_SCL'},in_bom=False,dnp=True)
    # ---------------- slots
    d.block='Card slots (2 x 8, 2.54 mm) and the lines between them'
    d.add('J10','Connector_Generic:Conn_02x08_Odd_Even','LORA SLOT',SOCKET,{str(k):v for k,v in LORA_SLOT.items()},lcsc='C22436156')
    d.add('J11','Connector_Generic:Conn_02x08_Odd_Even','LTE SLOT',SOCKET,{str(k):v for k,v in LTE_SLOT.items()},lcsc='C22436156')
    R(d,'R21','2k2','MGMT_nRESET','LORA_nRESET'); R(d,'R22','470R','MGMT_SWDCLK','LORA_SWDCLK'); R(d,'R23','470R','MGMT_SWDIO','LORA_SWDIO')
    R(d,'R24','470R','MGMT_UART_TX','LORA_UART_RX'); R(d,'R25','470R','LORA_UART_TX','MGMT_UART_RX')
    R(d,'R26','470R','MGMT_SDA','I2C_SDA'); R(d,'R27','470R','MGMT_SCL','I2C_SCL'); R(d,'R28','470R','MGMT_AUX','LORA_AUX')
    tp(d,'TP1','GND'); tp(d,'TP2','3V3_LORA'); tp(d,'TP3','VLOAD+'); tp(d,'TP4','3V3_AON'); tp(d,'TP5','VCC'); tp(d,'TP6','PANEL_SNS')
    return d

def card_lora():
    d=Design('p2-card-lora-rak4630','TwinOak Standard Repeater P2 - LoRa card, RAK4630','P2-0.1',LIB,
        ['RAK4630-8-SM-I stamp with USB-C, RTC and reset; plugs into the baseboard LoRa slot','Circuit carried over from the P1 RAK4630 adapter; changes listed in DESIGN.md'])
    d.block='Card header and supply filter'
    m={k:v for k,v in LORA_SLOT.items()}
    m[3]=m[4]='3V3_IN'; m[5]='nRESET'; m[7]='SWDCLK'; m[8]='SWDIO'; m[9]='UART_RX'; m[10]='UART_TX'; m[11]='SDA'; m[12]='SCL'; m[13]='AUX'
    d.add('J1','Connector_Generic:Conn_02x08_Odd_Even','LORA SLOT',HEADER,{str(k):v for k,v in m.items()},lcsc='C68234')
    d.add('FB1','Device:FerriteBead','600R@100MHz','Inductor_SMD:L_0805_2012Metric',{'1':'3V3_IN','2':'+3V3'},lcsc='C1017')
    C(d,'C20','100n','3V3_IN')
    d.add('C12','Device:C','220n',C0603,{'1':'nRESET','2':'GND'},lcsc='C21120')
    for i,n in enumerate(['SWDCLK','SWDIO','UART_RX','UART_TX','AUX','SDA','SCL']): C(d,'C%d'%(13+i),'100p/0603',n)
    d.block='RAK4630'
    rk={'VBUS':'VBUS','USB-':'USB_N','USB+':'USB_P','P0.13/I2C_SDA':'SDA','P0.14/I2C_SCL':'SCL','P0.15/UART2_RX':'UART_RX','P0.16/UART2_TX':'UART_TX','P0.17/UART2_DE':'AUX',
        'NRF_RESET':'nRESET','SWDCLK':'SWDCLK','SWDIO':'SWDIO','VBAT_SX':'+3V3','VBAT_IO_SX':'+3V3','VDD_NRF':'+3V3','VBAT_NRF':'+3V3','P1.03/LED1':'LED1','P1.04/LED2':'LED2','GND':'GND'}
    d.add('U4','TwinOak:RAK4630','RAK4630-8-SM-I','TwinOak:RAK4630',rk,lcsc='C32315253',rest=NC)
    C(d,'C3','100n','+3V3'); C(d,'C4','10u','+3V3'); C(d,'C9','100n','+3V3'); C(d,'C10','100u 6.3V','+3V3'); C(d,'C11','100u 6.3V','+3V3')
    R(d,'R1','2k2','+3V3','SCL'); R(d,'R2','2k2','+3V3','SDA')
    d.add('SW1','Switch:SW_Push','RESET','TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'nRESET'},lcsc='C2837531')
    R(d,'R6','1k','LED1','LED1_A'); d.add('D1','Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED1_A','K':'GND'},lcsc='C2297')
    R(d,'R7','1k','LED2','LED2_A'); d.add('D2','Device:LED','BLU','LED_SMD:LED_0805_2012Metric',{'A':'LED2_A','K':'GND'},lcsc='C2293')
    d.block='USB'
    d.add('J3','TwinOak:USB_C_Receptacle_USB2.0_S1','USB-C','TwinOak:USB_C_Receptacle_XUNPU_TYPEC-303-ACP16_Vertical',{'VBUS':'VBUS','GND':'GND','SHIELD':'GND','CC1':'CC1','CC2':'CC2','D+':'USB_DP','D-':'USB_DN','SBU1':NC,'SBU2':NC},lcsc='C720628')
    R(d,'R4','5k1','CC1','GND'); R(d,'R5','5k1','CC2','GND'); C(d,'C5','4u7','VBUS')
    d.add('U3','Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{'1':'USB_DP','6':'USB_P','3':'USB_DN','4':'USB_N','2':'GND','5':'VBUS'},lcsc='C7519',fields={'FT Rotation Offset':'90'})
    d.block='RTC with backup'
    d.add('U5','TwinOak:RV-3028-C7','RV-3028-C7','TwinOak:RV-3028-C7',{'CLKOUT':NC,'INT':NC,'SCL':'SCL','SDA':'SDA','VSS':'GND','VBACKUP':'VBACKUP','VDD':'+3V3','EVI':'RTC_EVI'},lcsc='C3019759',fields={'FT Rotation Offset':'180'})
    R(d,'R3','10k','RTC_EVI','+3V3'); C(d,'C6','100n','+3V3'); C(d,'C7','100u 6.3V','VBACKUP'); C(d,'C8','100u 6.3V','VBACKUP')
    return d

def card_lte():
    d=Design('p2-card-lte-gm02sp','TwinOak Standard Repeater P2 - LTE card, ESP32-S3 + GM02SP','P2-0.1',LIB,
        ['Management MCU and LTE-M modem: the parts of a QuickSpot Walter (schematic v1.6) placed directly, same GPIOs','Plugs into the baseboard LTE slot; changes against the Walter listed in DESIGN.md'])
    d.block='Card header, supply and USB power'
    m={k:v for k,v in LTE_SLOT.items()}; m[15]=m[16]='VBAT_IN'
    d.add('J1','Connector_Generic:Conn_02x08_Odd_Even','LTE SLOT',HEADER,{str(k):v for k,v in m.items()},lcsc='C68234')
    C(d,'C1','100n','VBAT_IN')
    d.add('U3','Power_Management:LM66100DCK','LM66100','Package_TO_SOT_SMD:SOT-363_SC-70-6',{'VIN':'VBAT_IN','GND':'GND','~{CE}':'VSYS','NC':NC,'ST':NC,'VOUT':'VSYS'},lcsc='C2869734',fields={'FT Rotation Offset':'90'})
    d.add('D1','Device:D_Schottky','B5819W','Diode_SMD:D_SOD-123',{'A':'VBUS','K':'VSYS'},lcsc='C8598')
    C(d,'C2','100u 6.3V','VSYS'); C(d,'C3','22u','VSYS'); C(d,'C4','22u','VSYS')
    d.block='3.3 V buck-boost and 1.8 V'
    d.add('U4','TwinOak:TPS63001','TPS63001','Package_SON:Texas_DRC0010J',{'VIN':'VSYS','VINA':'VSYS','EN':'VSYS','PS/SYNC':'PS_SYNC','L1':'LX1','L2':'LX2','VOUT':'+3V3','FB':'+3V3','PGND':'GND','GND':'GND','PAD':'GND'},lcsc='C28060')
    d.add('L1','Device:L','2u2','Inductor_SMD:L_Coilcraft_LPS4018',{'1':'LX1','2':'LX2'},lcsc='C4354938')
    R(d,'R1','100k','PS_SYNC','GND'); C(d,'C7','10u','VSYS'); C(d,'C8','100n/0603','VSYS'); C(d,'C9','22u','+3V3'); C(d,'C10','22u','+3V3'); C(d,'C11','100n/0603','+3V3')
    d.add('U5','Regulator_Linear:XC6206PxxxMR','XC6206P182MR','Package_TO_SOT_SMD:SOT-23',{'VI':'+3V3','VO':'+1V8','GND':'GND'},lcsc='C21659')
    C(d,'C12','1u/0603','+3V3'); C(d,'C13','1u/0603','+1V8')
    d.block='ESP32-S3'
    e={'3V3':'+3V3','GND':'GND','EN':'ESP_EN','IO0':'ESP_IO0','IO1':'MGMT_nRESET','IO2':'MGMT_SWDCLK','IO4':'MGMT_SWDIO','IO5':'LORA_PWR_KILL','IO6':'MGMT_AUX','IO7':'MGMT_UART_TX','IO8':'MGMT_UART_RX',
       'IO9':'MGMT_SDA','IO10':'MGMT_SCL','IO11':'I2C_PU','IO3':'ESP_IO3','IO46':'LTE_WAKE','IO45':'LTE_RST','IO14':'LTE_RX0','IO21':'LTE_RTS0','IO47':'LTE_CTS0','IO48':'LTE_TX0',
       'USB_D-':'USB_N','USB_D+':'USB_P','TXD0':'ESP_TXD0','RXD0':'ESP_RXD0','IO39':'LED'}
    d.add('U2','RF_Module:ESP32-S3-WROOM-1','ESP32-S3-WROOM-1-N16R2','TwinOak:ESP32-S3-WROOM-1_EdgeAntenna_NoVias',e,lcsc='C2913205',rest=NC)
    C(d,'C14','10u','+3V3'); C(d,'C15','100n/0603','+3V3')
    R(d,'R2','10k/0603','+3V3','ESP_EN'); C(d,'C16','1u/0603','ESP_EN'); d.add('SW1','Switch:SW_Push','RESET','TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'ESP_EN'},lcsc='C2837531')
    R(d,'R3','10k/0603','+3V3','ESP_IO0'); d.add('SW2','Switch:SW_Push','BOOT','TwinOak:SW_Push_Kinghelm_KH-6X6X5H-STM',{'1':'GND','2':'ESP_IO0'},lcsc='C2837531')
    R(d,'R5','10k/0603','I2C_PU','MGMT_SDA'); R(d,'R6','10k/0603','I2C_PU','MGMT_SCL')
    R(d,'R4','1k','LED','LED_A'); d.add('D2','Device:LED','GRN','LED_SMD:LED_0805_2012Metric',{'A':'LED_A','K':'GND'},lcsc='C2297')
    d.add('J5','Connector_Generic:Conn_01x06','RECOVERY','Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',{'1':'VSYS','2':'ESP_TXD0','3':'ESP_RXD0','4':'ESP_EN','5':'ESP_IO0','6':'GND'},in_bom=False,dnp=True)
    tp(d,'TP1','ESP_IO3','IO3')
    d.block='USB'
    d.add('J2','TwinOak:USB_C_Receptacle_USB2.0_S1','USB-C','TwinOak:USB_C_Receptacle_XUNPU_TYPEC-303-ACP16_Vertical',{'VBUS':'VBUS','GND':'GND','SHIELD':'GND','CC1':'CC1','CC2':'CC2','D+':'USB_DP','D-':'USB_DN','SBU1':NC,'SBU2':NC},lcsc='C720628')
    R(d,'R7','5k1','CC1','GND'); R(d,'R8','5k1','CC2','GND'); C(d,'C17','4u7','VBUS')
    d.add('U6','Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{'1':'USB_DP','6':'USB_P','3':'USB_DN','4':'USB_N','2':'GND','5':'VBUS'},lcsc='C7519',fields={'FT Rotation Offset':'90'})
    d.block='Modem GM02SP'
    g={'VBAT':'VSYS','GND':'GND','1V8':'1V8_LTE','RESETN':'LTE_RST','WAKE0':'LTE_WAKE','GPIO12/TXD0':'LTE_TX0','GPIO13/RXD0':'LTE_RX0','RTS0':'LTE_RTS0','GPIO14/CTS0':'LTE_CTS0',
       'TXD1':'LTE_TX1','RXD1':'LTE_RX1','RTS1':'LTE_RTS1','CTS1':'LTE_CTS1','GPIO15/TXD2':'LTE_TX2','GPIO16/RXD2':'LTE_RX2','GPIO2/PS_STATUS':'LTE_PS_STATUS','RES/FFF_FFH':'LTE_FFF',
       'JTAG_TMS':'LTE_TMS','JTAG_TDI':'LTE_TDI','JTAG_TDO':'LTE_TDO','JTAG_TCK':'LTE_TCK','JTAG_TRSTN':'LTE_TRSTN','LTE_ANT':'LTE_ANT',
       'SIM0_VCC':'VSIM','SIM0_RSTN':'SIM_RST','SIM0_CLK':'SIM_CLK','SIM0_IO':'SIM_IO','SIM0_DETECT':'SIM_DETECT'}
    d.add('U1','TwinOak:GM02SP','GM02SP','TwinOak:Sequans_GM02SP_LGA-120_16.3x17.0mm',g,lcsc='C48868554',rest=NC,fields={'Sourcing':'JLCPCB Global Sourcing: Mouser 440-GM02SP or DigiKey GM02SP-GP02RBAQRx'})
    C(d,'C5','100n/0603','VSYS'); C(d,'C6','10u','VSYS'); C(d,'C18','100n/0603','1V8_LTE')
    d.add('C19','Device:C','100n DNP',C0603,{'1':'LTE_RST','2':'GND'},dnp=True)
    R(d,'R9','100k/0603','LTE_WAKE','GND'); R(d,'R10','100k/0603','+3V3','LTE_RTS0'); R(d,'R11','100k/0603','+1V8','LTE_CTS0')
    R(d,'R12','100k/0603','+3V3','LTE_RTS1'); R(d,'R13','100k/0603','+1V8','LTE_CTS1'); R(d,'R14','100k/0603','LTE_PS_STATUS','GND'); R(d,'R15','100k/0603','LTE_FFF','GND')
    R(d,'R16','0R/0603','LTE_ANT','ANT_OUT')
    d.add('C20','Device:C','DNP',C0603,{'1':'LTE_ANT','2':'GND'},dnp=True); d.add('C21','Device:C','DNP',C0603,{'1':'ANT_OUT','2':'GND'},dnp=True)
    d.add('J4','Connector:Conn_Coaxial','LTE ANT (U.FL)','Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical',{'In':'ANT_OUT','Ext':'GND'},lcsc='C88374')
    d.add('J6','Connector_Generic:Conn_01x08','MODEM SERVICE','Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',{'1':'1V8_LTE','2':'LTE_TX1','3':'LTE_RX1','4':'LTE_RTS1','5':'LTE_CTS1','6':'LTE_TX2','7':'LTE_RX2','8':'GND'},in_bom=False,dnp=True)
    tp(d,'TP2','LTE_PS_STATUS','PS_STATUS'); tp(d,'TP3','LTE_FFF','FFF_FFH'); tp(d,'TP4','LTE_TMS','TMS'); tp(d,'TP5','LTE_TDI','TDI'); tp(d,'TP6','LTE_TDO','TDO'); tp(d,'TP7','LTE_TCK','TCK'); tp(d,'TP8','LTE_TRSTN','TRSTN')
    d.block='SIM'
    d.add('J3','TwinOak:NanoSIM_7P_CD','NANO SIM','TwinOak:SIM_Nano_SHOUHAN_7P_H1.37',{'VCC':'VSIM','RST':'SIM_RST','CLK':'SIM_CLK','I/O':'SIM_IO','VPP':NC,'GND':'GND','CD':'SIM_CD','SH':'GND'},lcsc='C7529384')
    C(d,'C22','100n/0603','VSIM'); R(d,'R17','4k7/0603','VSIM','SIM_IO'); R(d,'R18','100k/0603','SIM_DETECT','GND'); R(d,'R19','100k/0603','1V8_LTE','SIM_CD')
    d.add('Q1','Transistor_FET:Q_PMOS_GSD','SI2301','Package_TO_SOT_SMD:SOT-23',{'G':'SIM_CD','S':'1V8_LTE','D':'SIM_DETECT'},lcsc='C10487')
    R(d,'R20','0R/0603','1V8_LTE','SIM_DETECT',dnp=True)
    return d
if __name__=='__main__':
    for f in (baseboard,card_lora,card_lte):
        d=f(); n=d.nets()
        print(d.name,'parts',len(d.comps),'nets',len(n),'single-pin nets:',sorted(d.check()))
        import collections
        bom=collections.Counter((c.value,c.fp,c.lcsc) for c in d.comps.values() if c.in_bom and not c.dnp)
        print('  BOM lines',len(bom),'placed parts',sum(bom.values()))
