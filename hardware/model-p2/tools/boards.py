"""Board specs for P2: outline, holes, placement. Coordinates in mm, origin top-left, y down."""
HOLE='MountingHole_3.2mm_M3_DIN965_Pad'
CARD_W,CARD_H=54.0,70.0
LORA_ORG=(4.0,2.0); LTE_ORG=(62.0,2.0)       # card origins on the baseboard
CARD_HOLES=[(3.5,3.5),(50.5,3.5),(3.5,66.5),(50.5,66.5)]
SLOT_Y=64.0                                   # socket centre, card-local y
SLOT_X=27.0
def base():
    P={}
    def p(ref,x,y,rot=0,side='F'): P[ref]=(x,y,rot,side)
    # slots
    p('J10',LORA_ORG[0]+SLOT_X,LORA_ORG[1]+SLOT_Y,90); p('J11',LTE_ORG[0]+SLOT_X,LTE_ORG[1]+SLOT_Y,90)
    for i,r in enumerate(['R21','R22','R23','R24']): p(r,55.0,54.0+2.6*i,180)
    for i,r in enumerate(['R25','R26','R27','R28']): p(r,59.5,54.0+2.6*i,180)
    # charger core (under the LTE card): U1 | Q2 over Q1 | L1 | output caps, sense | VCC
    ox,oy=73.0,27.0
    p('Q2',ox+9,oy+10,-90); p('Q1',ox+9,oy+21,-90); p('C1',ox+6.5,oy+27.5,270); p('C2',ox+11.5,oy+27.5,270)
    p('L1',ox+22,oy+15.5,0); p('C8',ox+31,oy+11.0,90); p('C9',ox+31,oy+20.0,90); p('RS1',ox+35.5,oy+17.0,0); p('C10',ox+35.5,oy+13.5,0); p('C11',ox+40.5,oy+17.0,90)
    p('U1',ox-2,oy+15.5,-90); p('C5',ox+3.2,oy+13,90); p('D1',ox+3.2,oy+19.0,90); p('C6',ox-1.5,oy+21,0)
    p('C3',ox+1.5,oy+27.5,270); p('C4',ox-1.5,oy+27.5,270); p('R1',ox-5.0,oy+27.5,90); p('R2',ox-8.0,oy+27.5,90)
    p('R5',ox-9.5,oy+21,0); p('R6',ox-5.5,oy+21,0); p('C7',ox-7.5,oy+17.5,90); p('R3',ox-2.5,oy+9.5,0); p('R4',ox-6.5,oy+9.5,0)
    p('R11',ox+15,oy+6.5,0); p('C13',ox+19,oy+6.5,0)
    # shunts, telemetry (right edge)
    p('RS4',105.0,52.5,90); p('RS3',110.5,52.5,90); p('U2',110.5,59.5,0); p('C12',114.5,56.0,90)
    p('U3',104.5,60.0,0); p('C15',104.5,56.5,0); p('C14',104.5,63.5,0)
    # bottom strip: battery, panel, switch
    p('J6',62.5,94.0,0); p('W2',62.0,86.5,90); p('W1',69.5,93.5,0); p('J7',78.5,94.0,0)
    p('J2',87.0,91.0,0); p('D5',85.5,83.5,0); p('D4',93.0,79.5,180); p('SW1',104.0,85.8,90)
    p('RS2',97.0,75.0,180); p('D6',90.0,75.0,180); p('R9',84.0,76.5,0); p('F1',113.5,77.5,90)
    p('C24',74.5,79.5,0); p('C25',66.5,79.5,90)
    p('R7',52.0,88.5,90); p('D2',52.0,93.0,90); p('R8',55.5,88.5,90); p('D3',55.5,93.0,90)
    # LoRa rail (bottom strip, under the LoRa socket)
    p('U4',36.0,82.0,0); p('L2',36.0,88.0,0); p('C16',41.5,80.0,90); p('C17',44.0,80.0,90); p('C19',30.0,80.0,90); p('C20',27.5,80.0,90); p('C21',25.0,80.0,90)
    p('Q3',42.0,86.0,0); p('R12',46.5,88.5,0); p('R13',46.5,91.0,0); p('C18',46.5,93.5,0); p('R14',42.0,90.5,0); p('R15',30.0,86.0,0); p('JP1',50.5,80.0,0); p('D7',22.0,84.0,90)
    p('U5',12.0,80.0,0); p('C22',15.5,80.0,90); p('C23',8.5,80.0,90); p('J8',10.5,92.5,90)
    for i,t in enumerate(['TP1','TP2','TP3','TP4','TP5','TP6']): p(t,24.0+4*i,96.0,0)
    holes=[(LORA_ORG[0]+x,LORA_ORG[1]+y,HOLE,'GND') for x,y in CARD_HOLES]+[(LTE_ORG[0]+x,LTE_ORG[1]+y,HOLE,'GND') for x,y in CARD_HOLES]+[(4.0,96.0,HOLE,'GND'),(116.0,96.0,HOLE,'GND')]
    cards=[(LORA_ORG[0],LORA_ORG[1],CARD_W,CARD_H,'LORA CARD'),(LTE_ORG[0],LTE_ORG[1],CARD_W,CARD_H,'LTE CARD')]
    texts=[(60.0,1.3,'TwinOak repeater P2 - baseboard',1.0,'F'),(79.5,90.6,'- BAT +',1.0,'F'),(71.8,85.7,'- BAT +',1.0,'F'),(89.3,96.7,'+ PANEL -',1.0,'F'),
           (63.5,98.6,'NTC',0.9,'F'),(31.0,71.2,'LORA CARD',1.2,'F'),(89.0,71.2,'LTE CARD',1.2,'F')]
    return dict(name='p2-baseboard',dir='baseboard',size=(120.0,100.0),place=P,holes=holes,layers=4,cards=cards,texts=texts)

def lora(hdr=None):
    """hdr: (x,y,rot) of the card header in card coordinates, found from the baseboard socket"""
    P={}
    def p(ref,x,y,rot=0,side='F'): P[ref]=(x,y,rot,side)
    dx,dy=0.2,4.0   # P1 RAK adapter placement, shifted
    for ref,x,y,r in [('C10',10.22,20.11,-90),('C11',6.16,20.05,-90),('C3',42.46,23.88,0),('C4',42.46,21.59,0),('C5',27.75,4.81,90),('C6',45.27,30.99,180),('C7',45.85,39.88,180),('C8',45.85,36.07,180),
        ('C9',10.73,33.79,180),('D1',15.81,46.99,90),('D2',18.35,46.99,90),('J3',26.73,11.43,0),('R1',44.51,17.94,90),('R2',47.05,17.94,90),('R3',49.85,29.98,-90),('R4',25.72,4.85,90),('R5',29.78,4.85,90),
        ('R6',15.81,42.42,-90),('R7',18.35,42.42,-90),('SW1',7.43,29.21,0),('U3',29.9,17.4,0),('U4',26.73,29.16,0),('U5',45.78,27.94,0)]:
        p(ref,round((x+dx)/0.05)*0.05,round((y+dy)/0.05)*0.05,r)
    hx,hy,hr=hdr or (18.11,62.73,270)
    p('J1',hx,hy,hr,'B')
    p('FB1',22.0,57.5,0); p('C20',18.0,57.5,0); p('C12',26.0,57.5,90)
    for i,c in enumerate(['C13','C14','C15','C16','C17','C18','C19']): p(c,28.5+2.2*i,57.5,90)
    holes=[(x,y,HOLE,'GND') for x,y in CARD_HOLES]
    return dict(name='p2-card-lora-rak4630',dir='card-lora-rak4630',size=(CARD_W,CARD_H),place=P,holes=holes,layers=4,texts=[(27.0,68.4,'TwinOak P2 - LoRa card (RAK4630)',1.0,'F')])
def lte(hdr=None):
    P={}
    def p(ref,x,y,rot=0,side='F'): P[ref]=(x,y,rot,side)
    hx,hy,hr=hdr or (18.11,62.73,270)
    p('J1',hx,hy,hr,'B')
    # ESP32 module, antenna end at the top edge of the card
    p('U2',18.0,13.25,0); p('C14',6.6,9.0,90); p('C15',6.6,12.4,90); p('R2',6.6,15.6,90); p('C16',6.6,18.8,90)
    p('TP1',5.2,28.6,0); p('R5',14.0,28.8,90); p('R6',16.5,28.8,90); p('R3',29.8,29.2,90)
    # modem to the right of it
    p('U1',39.5,18.5,180)
    p('R9',29.4,9.5,90); p('C19',29.4,12.6,90)
    p('C6',38.5,8.2,0); p('C5',41.9,8.4,0); p('C3',34.9,8.2,0); p('C4',34.9,5.8,0)
    p('TP4',45.0,8.0,0); p('TP5',48.05,8.0,0); p('TP6',51.1,8.0,0); p('TP7',51.5,11.2,0); p('TP8',51.5,14.3,0)
    p('R16',49.9,19.9,0); p('C20',49.9,18.1,0); p('C21',49.9,21.7,180); p('J4',50.6,25.4,180)
    for i,r in enumerate(['R10','R11','R15','R12','R13','R14']): p(r,32.0+2.0*i,29.2,90)
    p('C18',44.0,29.2,90); p('TP2',47.2,29.6,0); p('TP3',50.4,29.6,0)
    # SIM and its detect circuit
    p('J3',45.0,38.5,90); p('Q1',33.5,34.5,0); p('R19',30.0,34.5,90); p('R18',33.5,38.0,0); p('R20',33.5,40.0,0); p('R17',33.5,42.0,0); p('C22',33.5,44.0,0)
    # 1.8 V for the pull-ups
    p('U5',25.0,32.0,0); p('C12',21.8,32.0,90); p('C13',28.0,33.2,90)
    # USB
    p('J2',9.5,33.5,0); p('R7',2.6,33.5,90); p('R8',16.6,33.5,90); p('U6',9.5,39.5,0); p('C17',14.5,39.5,90)
    # 3.3 V buck-boost
    p('U4',24.0,40.0,0); p('L1',18.3,40.0,90); p('C9',21.6,36.3,180); p('C10',26.4,36.3,0); p('C11',29.75,37.3,0); p('C7',22.0,43.8,0); p('C8',25.4,43.6,180); p('R1',28.9,41.5,90)
    # buttons, LED, headers
    p('SW1',8.5,46.5,0); p('SW2',8.5,54.5,0); p('D2',17.3,50.5,90); p('R4',17.3,54.5,90)
    p('J6',29.5,49.0,90); p('J5',22.5,53.5,90)
    # supply entry from the slot
    p('U3',40.5,56.5,0); p('C1',40.5,60.0,0); p('D1',45.5,56.5,0); p('C2',45.5,60.5,0)
    holes=[(x,y,HOLE,'GND') for x,y in CARD_HOLES]
    return dict(name='p2-card-lte-gm02sp',dir='card-lte-gm02sp',size=(CARD_W,CARD_H),place=P,holes=holes,layers=4,texts=[(27.0,68.4,'TwinOak P2 - LTE card (GM02SP)',1.0,'F')])
