"""Board spec for P2 rev D: the single board, made to screw straight onto the floor of a Gainta HQ011EMS, with a
DPTechnics Walter on a socket as the management computer (rev C had an ESP32-S3 and a GM02S on the board there).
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
- upper left: the rev B arrangement of the radio, moved as one block by A. Coordinates inside the block are rev B's,
  so each group is where it was, with the ten parts Thomas moved by hand on 13 Dec 2026;
- upper middle: the Walter on its sockets, standing upright on the drawing: aerial and SIM end towards the top wall,
  USB-C end towards the open middle of the board, where a plug and its cable have 40 mm. The pins that go to the
  radio are in the left row, VIN and GND at the lower left, reset, UART0 and IO0 at the lower right;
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
A=(14.5,0.0)                            # rev B's radio arrangement moves by this
B=(43.0,47.0)                           # rev B's power area moves by this
# ---------------------------------------------------------------- Walter (55 x 24.8 mm, on two 1x14 sockets 8.5 mm high)
# footprint origin = middle of the two pin rows; USB-C end 26.23 mm from it on the pin 1 / pin 28 side, the aerial and
# SIM end 28.77 mm on the other. Turned half a turn: USB-C end down, pins 15..28 in the left row (IO4 at the top,
# VIN at the bottom), pins 14..1 in the right row (IO1 at the top, RESET at the bottom).
# Heights, from the socket's 8.5 mm and the 2.5 mm body of the Walter's own pin strips (not measured): underside of the
# Walter about 11 mm above this board, its top side at 12.6 mm, the parts on it up to about 16 mm, the SIM holder under
# the aerial end down to about 9.5 mm. A USB-C plug is 6.5 mm thick around 14 mm: 11 to 18 mm above the board.
WALTER=(112.0,45.0); WALTER_ROT=180
SIM_ZONE=(WALTER[0]-6.0,2.0,WALTER[0]+6.0,WALTER[1]-28.77)     # the SIM card slides in under the aerial end, from the top: keep it free
USB_ZONE=(WALTER[0]-7.0,WALTER[1]+26.23,WALTER[0]+7.0,WALTER[1]+26.23+40.0)   # plug and cable, 11 to 18 mm above the board: nothing over 9 mm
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
    # series resistors to the Walter: RAK4630 side at the left (R31 runs the other way round)
    for i,r in enumerate(['R27','R28','R29','R30','R31','R32','R33','R34']): a(r,41.0,22.0+2.4*i,0 if r=='R31' else 180)
    a('R21',30.0,41.0,90); a('R22',33.0,41.0,90); a('C32',36.0,41.0,270)
    a('SW1',8.0,42.0,0); a('R23',16.0,41.5,-90); a('D7',16.0,45.5,90); a('R24',19.0,41.5,-90); a('D8',19.0,45.5,90)
    # ---------------- environment sensor: left of the module (its old place is under the filter)
    a('U9',4.4,20.5,180); a('C34',2.2,20.5,270)
    # ---------------- LoRa rail: rev B's group turned a quarter turn about U6 and stood right of the RAK4630:
    # output capacitors towards the module's supply pins, kill circuit at the top
    u6=(48.0,30.0)
    for ref,x,y,rot in [('U6',28.0,52.0,0),('L2',22.3,52.0,90),('C24',25.6,48.3,180),('C25',30.4,48.3,0),('C26',33.75,49.3,0),('C22',26.0,55.8,0),('C23',29.4,55.6,180),
                        ('R20',32.9,53.5,90),('C27',35.0,53.5,90),('R18',37.0,53.5,90),('R17',37.5,50.5,0),('Q7',37.5,58.5,0),('R19',34.5,58.5,90),('JP1',22.5,57.8,0)]:
        dx,dy=x-28.0,y-52.0; a(ref,u6[0]+dy,u6[1]-dx,(rot+90)%360)
    a('TP14',44.2,36.6,0)
    # ================================================================ Walter (board coordinates)
    wx,wy=WALTER; lx,rx=wx-8.89,wx+8.89          # the two pin rows
    p('U11',wx,wy,WALTER_ROT)
    # Nothing is placed under the Walter: its courtyard is the whole 24.8 x 55 mm, and what is under it cannot be
    # reached or looked at with the Walter in.
    # supply at the VIN / GND pins (lower left): ideal diode from VLOAD+ with its input capacitor, the 470 uF
    # (10.5 mm high: it stands beside the Walter, under the upper SMA plug's 26 mm) and, between that and the VIN pin,
    # the 10 nF
    p('U10',96.5,68.5,0); p('C35',92.8,68.5,90); p('C36',92.0,61.0,180); p('C37',98.35,60.24,90)
    p('TP16',96.5,71.7,0); p('TP17',97.8,54.3,0)
    # the two pull-ups of the Walter's own I2C lines, at IO9 / IO10 (left row); IO11, which feeds them, is in the right row
    p('R35',96.9,50.4,0); p('R36',96.9,52.2,0)
    # right of the Walter: LED on IO39, the recovery header at the UART0 / reset / IO0 pins, the two buttons below it
    p('R37',128.5,39.6,0); p('D9',128.5,36.4,0)
    p('J8',128.8,53.0,0); p('SW2',128.0,69.0,90); p('SW3',128.0,81.0,90)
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
    b('TP15',86.0,62.5,0)
    # ---------------- connectors: 4 mm in from where they were, so that a hand gets between plug and wall;
    # the panel terminal turned so that its wire comes in from the free area at the left, not from the wall
    b('J1',8.0,88.0,270); b('J2',24.5,91.8,0); b('J3',39.0,92.6,0)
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
    holes=[(x,y,HOLE_BOSS,'GND','M3.5') for x,y in BOSS]
    mech=[('FL1',FILTER_FP[0],FILTER_FP[1],FILTER[0],FILTER[1],FILTER_ROT,'cf866.5-kt30',{'1':'GND'})]
    texts=[(190.0,7.0,'TwinOak repeater P2-D',1.5,'F'),(184.0,BT_Y[0],'3 x 18650: + left, - right',1.5,'F'),(184.0,BT_Y[1],'3 x 18650: + left, - right',1.5,'F'),
           (B[0]+8.4,B[1]+81.6,'PANEL',0.9,'F'),(B[0]+1.9,B[1]+88.0,'+',1.2,'F'),(B[0]+1.9,B[1]+93.0,'-',1.2,'F'),
           (B[0]+28.25,B[1]+87.9,'P- P+ B- B+',0.8,'F'),(B[0]+40.0,B[1]+88.9,'- BAT +',0.8,'F'),(80.0,69.2,'I2C',0.9,'F'),
           (WALTER[0],WALTER[1]+27.6,'WALTER: USB-C THIS END',0.9,'F'),(128.0,62.6,'RESET',0.9,'F'),(128.0,87.6,'BOOT',0.9,'F'),(128.8,42.5,'RECOVERY',0.8,'F')]
    # reference drawing of the enclosure and of what stands above the board (Dwgs.User)
    dr=[('rect',-EDGE,-EDGE,W+EDGE,H+EDGE,'cavity 252 x 151 (HQ011EMS floor)')]
    for cx,cy in ((-EDGE,-EDGE),(W+EDGE-10,-EDGE),(-EDGE,H+EDGE-10),(W+EDGE-10,H+EDGE-10)): dr.append(('rect',cx,cy,cx+10,cy+10,''))
    for t in boss_tabs(): dr.append(('rect',)+t+('',))
    fx=FILTER[0]+27.0
    for y in SMA_Y: dr.append(('rect',fx,y-3.2,fx+13.0,y+3.2,'SMA'))
    dr.append(('rect',fx+13.0,SMA_Y[0]-5.0,fx+13.0+25.0,SMA_Y[1]+5.0,'plugs and cables, 26 mm above the board'))
    dr.append(('rect',)+SIM_ZONE+('SIM card',))
    dr.append(('rect',)+USB_ZONE+('USB-C plug and cable, 11-18 mm above the board',))
    dr.append(('rect',B[0]-27.0,B[1]+80.0,B[0]+3.5,B[1]+96.0,'panel wire'))
    return dict(name='p2-repeater',dir='p2-repeater',size=(W,H),outline=OUTLINE,place=P,holes=holes,mech=mech,layers=4,texts=texts,drawings=dr,paper='A3',
                ref_on_fab=['U2','U3']+['H%d'%i for i in range(1,11)])
