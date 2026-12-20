"""Copper for the P2 single board: planes, pours, keep-outs - and, for the router, track widths by net and the parts
that carry the current. Rev D: all four layers are ground (rev C's VSYS region in inner 2 fed the ESP32 converter and
the modem; the Walter takes its supply on one pin, by a track)."""
import boards
AX,AY=boards.A
def _minus(k):
    """front copper joining the three '-' pads of holder k (x 222.55..227.75) with a tongue to pin 1 of its two FETs"""
    y=boards.BT_Y[k]; q=(44.0,98.5)[k]
    return [(221.9,y-22.9),(228.5,y-22.9),(228.5,q-1.5),(230.3,q-1.5),(230.3,q+6.0),(228.5,q+6.0),(228.5,y+22.9),(221.9,y+22.9)]
B1M=_minus(0); B2M=_minus(1)
def _bosses():
    """the enclosure's cast tabs carry the board on its back: no back tracks and no vias on them (mask on metal is no insulation)"""
    return [dict(rect=(x0-0.5,y0-0.5,x1+0.5,y1+0.5),layers=(1,),tracks=True,vias=True,pour=False,name='boss tab') for x0,y0,x1,y1 in boards.boss_tabs()]
def _corners():
    """the cut corners, for the router only (it takes the board for a rectangle): no tracks and no vias there"""
    W,H,N,e=boards.W,boards.H,boards.NOTCH,0.55
    return [dict(rect=r,layers=(0,1),tracks=True,vias=True,pour=False,name='cut corner') for r in
            ((-1,-1,N+e,N+e),(W-N-e,-1,W+1,N+e),(-1,H-N-e,N+e,H+1),(W-N-e,H-N-e,W+1,H+1))]
def rep():
    P=dict(heavy=[1.5,1.0,0.6],thin=[0.4,0.25,0.2])
    w={n:P for n in ['PANEL_IN','PANEL_RAW','PANEL+','PANEL_SNS','VIN','PH','SRP','VCC','VBAT','BAT+','BAT_RAW']}
    w['VLOAD+']=dict(heavy=[1.0,0.6,0.4,0.25],thin=[0.4,0.25,0.2]); w['3V3_LORA']=dict(heavy=[0.8,0.5,0.25],thin=[0.4,0.25,0.2])
    for k in (1,2):
        for i in (1,2,3): w['CELL%d_%d'%(k,i)]=[1.2,0.8]
        w['PFET%d'%k]=[1.0,0.6]; w['B%d-'%k]=dict(heavy=[1.2,0.8,0.5],thin=[0.8,0.5,0.3])
    w['WALTER_VIN']=dict(heavy=[1.0,0.6,0.4],thin=[0.4,0.25,0.2])
    w.update({n:[0.5,0.3,0.25] for n in ['LXL1','LXL2']})
    w.update({n:[0.4,0.25,0.2] for n in ['3V3_AON','REGN','BTST','HIDRV','LODRV','VREF','VBUS_L']})
    heavy={'PANEL_IN':['J1','D1','D2'],'PANEL_RAW':['D2','J2','R1'],'PANEL+':['J2','R1','RS1'],'PANEL_SNS':['RS1','D3'],'VIN':['D3','Q1','C1','C2','C3','C4'],
           'PH':['Q1','Q2','L1'],'SRP':['L1','C9','C10','RS2'],'VCC':['RS2','C12','RS3','RS4'],'VBAT':['F7','RS3'],'BAT+':['J2','R2','F7'],
           'BAT_RAW':['J3','J2','R2','F1','F2','F3','F4','F5','F6'],'VLOAD+':['RS4','C17','C22','C23','C35'],'3V3_LORA':['U6','C24','C25','C26','U7','C30','C31'],
           'WALTER_VIN':['C36','U11'],'B1-':['BT1','Q3','Q4'],'B2-':['BT2','Q5','Q6']}
    # VLOAD+: the converter's input capacitors C22/C23 are the heavy end of the long feed from RS4; U6's own pins hang on
    # them with a thin piece (a wide track cannot end on a 0.25 mm pin, and the whole feed would be drawn thin). The same
    # at the Walter's ideal diode U10: its input capacitor C35 is the heavy end, and on WALTER_VIN the 470 uF C36 and
    # the Walter's VIN pin are.
    return dict(name='p2-repeater',dir='p2-repeater',widths=w,heavy=heavy,default_width=0.2,first=[],via_cost=30,
        layers={},
        planes={'GND':{}},
        fan_skip=['BT1','BT2'],
        clusters={'GND':[dict(pads=['U6.3','U6.9','U6.11'],vias=2)]},
        fan_heavy={'Q2':1,'C1':1,'C2':1,'C3':1,'C4':1,'C9':1,'C10':1,'C12':1,'C17':2,'D1':1,'Q3':1,'Q4':1,'Q5':1,'Q6':1,'C36':2,'C22':0,'C23':0},
        keepouts=[dict(rect=(15.1+AX,23.8+AY,33.1+AX,36.3+AY),layers=(0,),vias=True,name='under RAK4630')]+_corners()+_bosses(),     # no front pour under the module
        zones=[('GND','F',None,0),('GND','I1',None,0),('GND','I2',None,0),('GND','B',None,0),('B1-','F',B1M,1),('B2-','F',B2M,1)],
        time_limit=2700,rounds=16,variants=[dict(via_cost=45),dict(fanout_last=True)])
SPECS={'rep':rep}
