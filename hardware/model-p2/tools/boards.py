"""Board spec for P2 rev C: the single board, made to screw straight onto the floor of a Gainta HQ011EMS.
Coordinates in mm, origin at the board's top-left corner (the corner that is cut away), y down, seen from the front.

Enclosure, from Gainta's drawing HQ011B of 2007-11-21 (base, seen from above). The cavity is 252 x 151 mm at the
floor (274 x 173 outside over the flange). Cast on the floor:
- ten bosses "DIA 3.2 mm x 8 mm deep, accept M3.5 x 6 mm" (the drawing says 12 places, it shows ten): two on each long
  wall, 7.0 mm from the wall and 34.9 mm from the short walls (182.2 x 137 mm apart); three on each short wall, 10.9 mm
  from it, 37.4 mm from the long walls and 38.1 mm apart (230.2 mm across);
- four corner posts 10 x 10 mm with a 4.5 mm hole for M5 x 10, centres 5 mm from both walls (242 x 141 mm apart).
The boss height is not dimensioned; it scales to about 8 mm above the floor. Casting tolerance +-0.3 mm.

The board is the cavity less 2 mm all round: 248 x 147 mm. Its corners are cut 10 x 10 mm so that it does not depend
on the height of the corner posts (which stay free for earth leads). All ten bosses get a 4.3 mm hole in an 8.6 mm
ground pad: ISO 273 coarse for M3.5 is 4.2 mm, so the +-0.3 mm of ten cast bosses is absorbed, and the same hole takes
M4 if the bosses are tapped instead.

Everything is on the front; the back faces the floor and only carries the heads of the four M3 screws that hold the
cavity filter (fit those before the board goes into the box).

Layout, left to right:
- upper left and middle: the rev B arrangement of radio, ESP32 and modem, moved as one block by A. Coordinates inside
  the block are rev B's, so each group is where it was, with the ten parts Thomas moved by hand on 13 Dec 2026;
- under the RAK4630: the cavity filter, its SMA connectors facing right into the open middle of the board;
- bottom: rev B's power area (panel input, charger, shunts, telemetry), moved as one block by B, its right end at the
  battery bus;
- right: the two holders, cells lying left-right, '+' ends at the left on the fuse column, '-' ends at the right
  with the protection circuits in the pockets between the bosses.
"""
# ---------------------------------------------------------------- enclosure
CAVITY=(252.0,151.0)                    # at the floor
EDGE=2.0                                # board edge to cavity wall
W,H=CAVITY[0]-2*EDGE,CAVITY[1]-2*EDGE   # 248 x 147
NOTCH=10.0                              # corner cut: the 10 x 10 posts end 8 mm from the board's corner
def _b(x,y): return (round(x-EDGE,3),round(y-EDGE,3))      # cavity coordinates -> board coordinates
BOSS=[_b(34.9,7.0),_b(217.1,7.0),_b(34.9,144.0),_b(217.1,144.0)]+[_b(x,y) for x in (10.9,241.1) for y in (37.4,75.5,113.6)]
HOLE_BOSS='MountingHole_4.3mm_M4_Pad'   # hole 4.3, pad 8.6
# Support under the left ends of the holders (20 Dec 2026): the board rests on the enclosure's bosses at its edges
# only, and the left ends of the holders are 70 to 100 mm from the nearest one, so pushing a cell in would bend the
# board. Three M3 holes for 8 mm standoffs screwed on from the front and standing on the enclosure floor (the bosses
# are 8 mm high: Gainta's side view). At x 140.0, between the holders' contact tabs: the outer two 40 mm either side
# of the board's middle, the middle one 3 mm below it, because the NTC's track (TS, back, y 72.45) crosses the gap
# between the holders there; its pad keeps 0.75 mm from that track. Every cell end is within 13 mm of a support.
# Hole 3.2, pad 6.4 on GND like the boss holes (a hexagonal M3 standoff is 6.35 mm across its corners).
HOLE_SUPPORT='MountingHole_3.2mm_M3_Pad'
SUPPORT=[(140.0,33.5),(140.0,76.5),(140.0,113.5)]
OUTLINE=[(NOTCH,0),(W-NOTCH,0),(W-NOTCH,NOTCH),(W,NOTCH),(W,H-NOTCH),(W-NOTCH,H-NOTCH),(W-NOTCH,H),(NOTCH,H),(NOTCH,H-NOTCH),(0,H-NOTCH),(0,NOTCH),(NOTCH,NOTCH)]
def boss_tabs():
    """the cast tabs under the board (8 mm wide; 11 mm long on the long walls, 16 mm on the short ones), board coordinates"""
    t=[]
    for x,y in BOSS:
        if y<20: t.append((x-4,-EDGE,x+4,11-EDGE))
        elif y>H-20: t.append((x-4,H+EDGE-11,x+4,H+EDGE))
        elif x<20: t.append((-EDGE,y-4,16-EDGE,y+4))
        else: t.append((W+EDGE-16,y-4,W+EDGE,y+4))
    return t
# ---------------------------------------------------------------- cavity filter (sysmocom cf866.5-kt30)
# body 54 x 54 x 40 mm (45 with the tuning screws), four M3 threads in the base on 48 x 48 mm, two SMA sockets on one
# face 32 mm apart, 11 mm from the corners, their centres 26 mm above the base (sysmocom data sheet, "Dimensions")
FILTER=(43.0,76.0)                      # body centre: the body covers x 16..70, y 49..103
FILTER_FP=('TwinOak','Sysmocom_cf866.5-kt30_Mount')
FILTER_ROT=90                           # the footprint has the SMA face at its +y side; turned so that it faces +x
SMA_Y=(FILTER[1]-16.0,FILTER[1]+16.0)   # the two sockets, at x = 70 .. 83
# ---------------------------------------------------------------- batteries
BT_X=184.0; BT_Y=(42.8,104.2)           # holder centres: symmetric about the board's middle (y 73.5), 4 mm between them
FUSE_X=136.5                            # fuse column, left of the '+' pads (x 142.85)
A=(14.5,0.0)                            # rev B's radio / ESP32 / modem arrangement moves by this
B=(43.0,47.0)                           # rev B's power area moves by this
SIM_ZONE=(88.6+A[0],66.2+A[1],97.4+A[0],79.5+A[1])   # the SIM card slides in here from below: nothing may stand in it
def repeater():
    P={}
    def p(ref,x,y,rot=0,side='F'): P[ref]=(round(x,3),round(y,3),rot,side)
    def a(ref,x,y,rot=0): p(ref,x+A[0],y+A[1],rot)
    def b(ref,x,y,rot=0): p(ref,x+B[0],y+B[1],rot)
    # ================================================================ block A: rev B coordinates + A
    # ---------------- USB-C (LoRa): moved right of where it was, clear of the boss on the top wall
    a('J5',36.5,5.0,0); a('U8',36.5,12.5,0); a('R25',29.25,10.0,90); a('R26',43.75,10.0,90); a('C33',29.25,14.0,180)
    # ---------------- RAK4630 (C30, C31, R23, R24 as Thomas placed them)
    a('U7',24.0,30.0,0); a('C28',33.0,18.8,90); a('C29',36.0,18.8,90); a('C30',8.382,32.766,-90); a('C31',8.382,27.178,90)
    # series resistors to the ESP32: RAK4630 side at the left (R31 runs the other way round)
    for i,r in enumerate(['R27','R28','R29','R30','R31','R32','R33','R34']): a(r,41.0,22.0+2.4*i,0 if r=='R31' else 180)
    a('R21',30.0,41.0,90); a('R22',33.0,41.0,90); a('C32',36.0,41.0,270)
    a('SW1',8.0,42.0,0); a('R23',16.0,41.5,-90); a('D7',16.0,45.5,90); a('R24',19.0,41.5,-90); a('D8',19.0,45.5,90)
    # ---------------- environment sensor: left of the module (its old place is under the filter)
    a('U9',4.4,20.5,180); a('C34',2.2,20.5,270)
    # ---------------- LoRa rail: rev B's group turned a quarter turn about U6 and stood between the RAK4630 and the
    # recovery header: output capacitors towards the module's supply pins, kill circuit at the top towards the ESP32
    u6=(48.0,30.0)
    for ref,x,y,rot in [('U6',28.0,52.0,0),('L2',22.3,52.0,90),('C24',25.6,48.3,180),('C25',30.4,48.3,0),('C26',33.75,49.3,0),('C22',26.0,55.8,0),('C23',29.4,55.6,180),
                        ('R20',32.9,53.5,90),('C27',35.0,53.5,90),('R18',37.0,53.5,90),('R17',37.5,50.5,0),('Q7',37.5,58.5,0),('R19',34.5,58.5,90),('JP1',22.5,57.8,0)]:
        dx,dy=x-28.0,y-52.0; a(ref,u6[0]+dy,u6[1]-dx,(rot+90)%360)
    a('TP14',44.2,36.6,0)
    # ---------------- ESP32-S3: decoupling and the EN parts at their pins (were in the row under the module)
    a('U13',75.5,13.04,0)
    a('C46',64.6,8.45,90); a('C45',62.6,8.45,90); a('R36',64.1,11.4,0); a('C47',64.1,13.1,180)
    a('TP1',66.6,28.4,0); a('R38',70.6,28.6,90); a('R39',72.4,28.6,90); a('R37',84.2,28.4,90)
    a('R40',87.2,15.2,0); a('D10',87.2,17.8,0)
    a('SW2',69.0,35.0,0); a('SW3',81.0,35.0,0); a('J8',60.0,30.0,0)
    # ---------------- 3.3 V buck-boost, VSYS bulk, 1.8 V (the 1.8 V regulator now beside the pull-ups it feeds)
    a('U11',70.0,46.0,0); a('L3',64.3,46.0,90); a('C40',67.6,42.3,180); a('C41',72.4,42.3,0); a('C42',75.75,43.3,0)
    a('C38',68.0,49.8,0); a('C39',71.4,49.6,180); a('R35',74.9,47.5,90); a('TP17',75.0,55.0,0)
    a('C35',86.0,44.0,90); a('C36',86.0,48.6,0)
    a('U12',80.5,44.6,180); a('C44',80.5,41.4,0); a('C43',78.6,47.4,0)
    # ---------------- USB-C (ESP32), its VBUS diode into VSYS
    a('J9',98.25,5.0,0); a('R41',92.0,11.0,270); a('C48',96.0,12.5,180); a('U14',100.0,13.0,0); a('R42',106.0,11.0,90); a('D9',92.0,18.3,0)
    # ---------------- modem (J10 as Thomas placed it)
    a('U15',101.0,32.0,180)
    a('C49',99.0,21.5,0); a('C50',102.5,21.5,0); a('C51',100.0,42.0,0)
    for i,r in enumerate(['R43','R44','R45','R46','R47']): a(r,89.5,26.0+2.2*i,180 if r=='R43' else 0)
    a('R48',103.5,42.0,0); a('R49',107.0,42.0,180); a('J10',112.522,34.036,0)
    a('TP2',96.8,43.8); a('TP3',111.0,43.5); a('TP4',88.5,21.5); a('TP5',91.5,21.5); a('TP6',94.5,21.5); a('TP7',106.5,21.6); a('TP8',113.5,23.1)
    # modem service pads (UART1, UART2, 1V8): on the front now, a row at 2.54 mm between the modem and the SIM holder
    for i,t in enumerate(['TP18','TP19','TP20','TP21','TP22','TP23','TP24']): a(t,98.5+2.54*i,46.2,0)
    # ---------------- SIM: contacts towards the modem, the card goes in from below, from the open middle of the board
    # (SIM_ZONE; rev B took it from the right edge, where the fuse column and a holder now stand)
    a('J11',93.0,58.0,0); a('R50',91.4,48.9,180); a('C52',98.4,48.9,0); a('R52',102.2,52.0,180); a('Q8',102.5,55.6,90); a('R51',102.2,59.3,0)
    # ================================================================ block B: rev B coordinates + B
    # ---------------- charger (R6, C8 as Thomas placed them)
    b('U1',9.0,67.0,-90); b('C7',4.0,65.0,90); b('R9',4.0,69.0,270); b('R10',4.0,72.5,270); b('R7',8.5,61.5,180); b('R8',4.0,61.0,90)
    b('C5',13.5,61.5,0); b('D4',13.0,75.5,90); b('C6',9.0,71.5,0); b('R4',9.0,74.2,0); b('R5',9.0,76.5,0)
    b('Q2',20.0,66.0,0); b('Q1',20.0,72.5,0); b('C1',26.5,74.5,90); b('C2',30.0,74.5,90); b('C3',36.0,73.5,0); b('C4',36.0,76.0,0)
    b('L1',32.0,66.0,0); b('R6',33.2,75.3,-90); b('C8',26.924,81.534,-90)
    b('C9',43.0,62.5,0); b('C10',43.0,65.5,0); b('C11',43.0,68.3,0); b('RS2',48.5,64.0,270); b('C12',48.5,69.5,270)
    b('R11',54.0,60.5,0); b('D5',54.0,62.8,0); b('R12',54.0,65.1,0); b('D6',54.0,67.4,0)
    # ---------------- panel input, links (D2, R1, R2 as Thomas placed them)
    b('D1',20.75,84.0,0); b('D2',20.75,79.2,180); b('R1',38.862,79.248,0); b('R2',38.862,83.566,0)
    b('RS1',53.5,79.0,90); b('D3',43.5,73.5,0); b('R3',49.0,76.5,0)
    # ---------------- battery path, telemetry
    b('F7',65.3,78.0,180); b('RS3',67.0,73.0,0); b('RS4',67.0,68.5,0); b('C17',57.5,73.0,180); b('C18',71.5,70.0,90)
    b('U4',78.0,69.0,0); b('U5',86.0,66.5,0); b('C19',86.0,70.0,0); b('C20',86.0,72.5,0); b('C21',82.0,74.0,180)
    # VLOAD+ -> VSYS switch beside the load shunt (was under the ESP32): VSYS goes on from here in its plane
    b('U10',65.5,63.5,0); b('C37',69.5,63.3,270); b('TP16',61.5,63.5,0); b('TP15',86.0,62.5,0)
    # ---------------- connectors: 4 mm in from where they were, so that a hand gets between plug and wall;
    # the panel terminal turned so that its wire comes in from the free area at the left, not from the wall
    # SW4 (master switch, toggle) where the connectors J2 and J3 were (20 Dec 2026): lever moving left-right, pin 1 at
    # the upper left; ON at the right (lever towards pins 3/6 closes 1-2 and 4-5), OFF at the left
    b('J1',8.0,88.0,270); b('SW4',30.0,93.5,0)
    # test pads at their nets: GND, PANEL_SNS, VCC, VLOAD+, BAT_RAW
    b('TP9',50.5,92.6); b('TP10',57.5,79.5); b('TP11',71.5,74.3); b('TP12',72.7,65.7); b('TP13',46.5,92.6)
    # ================================================================ batteries (board coordinates)
    # holders turned so that '+' is at the left; the NTC between them
    p('BT1',BT_X,BT_Y[0],180); p('BT2',BT_X,BT_Y[1],180); p('RT1',150.0,73.5,0)
    # a fuse at each '+' pad (cell 1 is the lowest pad of a holder), pin 1 on the BAT_RAW bus at the left
    for f,y in (('F1',BT_Y[0]+18.5),('F2',BT_Y[0]),('F3',BT_Y[0]-18.5),('F4',BT_Y[1]+18.5),('F5',BT_Y[1]),('F6',BT_Y[1]-18.5)): p(f,FUSE_X,y,0)
    # in the fuse column: the supply resistor of each protection IC (so that the long thin line to the IC is behind
    # 330 ohm) and the 100 n across the pack terminals
    p('R13',FUSE_X,48.5,0); p('C14',FUSE_X,52.5,0); p('R15',FUSE_X,98.5,0); p('C16',FUSE_X,94.5,0)
    # protection at the '-' pads, in the pockets between the bosses of the right wall
    for q1,q2,u,c,r,y in (('Q3','Q4','U2','C13','R14',44.0),('Q5','Q6','U3','C15','R16',98.5)):
        p(q1,231.6,y,0); p(q2,231.6,y+4.5,0); p(u,236.6,y+2.25,0); p(r,237.6,y-0.8,0); p(c,239.2,y+2.5,270)
    # ---------------- I2C expansion: in the open middle, the Qwiic socket opening to the right
    p('J7',76.0,76.0,180); p('J6',84.5,76.0,90)
    holes=[(x,y,HOLE_BOSS,'GND','M3.5') for x,y in BOSS]+[(x,y,HOLE_SUPPORT,'GND','M3 standoff 8 mm') for x,y in SUPPORT]   # H11-H13
    mech=[('FL1',FILTER_FP[0],FILTER_FP[1],FILTER[0],FILTER[1],FILTER_ROT,'cf866.5-kt30',{'1':'GND'})]
    texts=[(190.0,7.0,'TwinOak repeater P2-C',1.5,'F'),(184.0,BT_Y[0],'3 x 18650: + left, - right',1.5,'F'),(184.0,BT_Y[1],'3 x 18650: + left, - right',1.5,'F'),
           (B[0]+8.4,B[1]+81.6,'PANEL',0.9,'F'),(B[0]+1.9,B[1]+88.0,'+',1.2,'F'),(B[0]+1.9,B[1]+93.0,'-',1.2,'F'),
           # the pin labels of J2 ('P- P+ B- B+') and J3 ('- BAT +') went with the connectors (20 Dec 2026)
(80.0,69.2,'I2C',0.9,'F'),
           (B[0]+30.0-8.6,B[1]+93.5,'OFF',1.2,'F'),(B[0]+30.0+8.2,B[1]+93.5,'ON',1.2,'F')]
    # reference drawing of the enclosure and of what stands above the board (Dwgs.User)
    dr=[('rect',-EDGE,-EDGE,W+EDGE,H+EDGE,'cavity 252 x 151 (HQ011EMS floor)')]
    for cx,cy in ((-EDGE,-EDGE),(W+EDGE-10,-EDGE),(-EDGE,H+EDGE-10),(W+EDGE-10,H+EDGE-10)): dr.append(('rect',cx,cy,cx+10,cy+10,''))
    for t in boss_tabs(): dr.append(('rect',)+t+('',))
    fx=FILTER[0]+27.0
    for y in SMA_Y: dr.append(('rect',fx,y-3.2,fx+13.0,y+3.2,'SMA'))
    dr.append(('rect',fx+13.0,SMA_Y[0]-5.0,fx+13.0+25.0,SMA_Y[1]+5.0,'plugs and cables, 26 mm above the board'))
    dr.append(('rect',)+SIM_ZONE+('SIM card',))
    dr.append(('rect',B[0]-27.0,B[1]+80.0,B[0]+3.5,B[1]+96.0,'panel wire'))
    return dict(name='p2-repeater',dir='p2-repeater',size=(W,H),outline=OUTLINE,place=P,holes=holes,mech=mech,layers=4,texts=texts,drawings=dr,paper='A3',
                ref_on_fab=['U2','U3']+['H%d'%i for i in range(1,11)])
