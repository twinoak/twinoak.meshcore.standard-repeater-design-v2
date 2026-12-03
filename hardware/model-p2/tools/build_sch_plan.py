PLAN={
 'p2-baseboard':('baseboard',[('Power in and charger','power.kicad_sch',['Panel input and master switch','MPPT charger BQ24650 (1S Li-ion, 4.20 V, 2 A)','Battery, NTC and load path']),
                  ('Telemetry, LoRa rail and slots','rails-slots.kicad_sch',['Telemetry INA3221 (0x42) and always-on 3.3 V','LoRa rail 3V3_LORA with kill, and environment sensor','Card slots (2 x 8, 2.54 mm) and the lines between them'])],'A2'),
 'p2-card-lora-rak4630':('card-lora-rak4630',[('Header and RAK4630','lora.kicad_sch',['Card header and supply filter','RAK4630']),('USB and RTC','usb-rtc.kicad_sch',['USB','RTC with backup'])],'A2'),
 'p2-card-lte-gm02sp':('card-lte-gm02sp',[('MCU, supply and USB','mcu.kicad_sch',['Card header, supply and USB power','3.3 V buck-boost and 1.8 V','ESP32-S3','USB']),
                  ('Modem and SIM','modem.kicad_sch',['Modem GM02SP','SIM'])],'A2'),
}
