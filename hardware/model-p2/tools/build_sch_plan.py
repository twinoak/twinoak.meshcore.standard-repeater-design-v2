PLAN={
 'p2-repeater':('p2-repeater',[
   ('Power: panel, charger, battery','power.kicad_sch',['Panel input and master switch','MPPT charger BQ24650 (1S Li-ion, 4.20 V, 2 A)','Battery: external pack, onboard cells and NTC']),
   ('Telemetry, LoRa rail and RAK4630','lora.kicad_sch',['Telemetry INA3221 (0x42) and always-on 3.3 V','LoRa rail 3V3_LORA with kill','RAK4630','Environment sensor and I2C expansion','Lines between the ESP32 and the RAK4630']),
   ('Management MCU ESP32-S3','mcu.kicad_sch',['ESP32 supply: VSYS, 3.3 V buck-boost and 1.8 V','ESP32-S3']),
   ('Modem GM02S and SIM','modem.kicad_sch',['Modem GM02S','SIM'])],'A2'),
}
# supply nets drawn as power symbols in the wired schematic (gensch2); every other net is wired or labelled
POWER={'p2-repeater':['VCC','VBAT','BAT+','BAT_RAW','VSYS','VLOAD+','3V3_AON','3V3_LORA','+3V3','+1V8','1V8_LTE','VBUS','VBUS_L']}
