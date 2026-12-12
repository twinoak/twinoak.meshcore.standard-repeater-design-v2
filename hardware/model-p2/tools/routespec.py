"""Routing choices for the P2 single board: track widths by net (first choice first), the parts that carry the
current, planes and their regions, keep-outs, zones."""
B1M=[(1.0,0.6,58.5,10.8),(36.0,10.8,56.0,19.5)]          # back copper joining the '-' pads of BT1 and its protection
B2M=[(61.5,0.6,119.4,10.8),(104.0,10.8,119.4,21.0)]      # same for BT2
VSYS_R=[(55.0,17.0,119.4,64.0)]                           # the VSYS part of In2 (ESP32 supply and modem); the rest of In2 is GND
def poly(rects):
    if len(rects)==1: return rects[0]
    (a0,a1,a2,a3),(b0,b1,b2,b3)=rects
    if b0<=a0+0.01:   # second rect at the left end
        return [(a0,a1),(a2,a1),(a2,a3),(b2,a3),(b2,b3),(b0,b3)]
    return [(a0,a1),(a2,a1),(a2,a3),(b2,b3) if False else (b2,a3),(b2,b3),(b0,b3),(b0,a3),(a0,a3)]
def rep():
    P=dict(heavy=[1.5,1.0,0.6],thin=[0.4,0.25,0.2])
    w={n:P for n in ['PANEL_IN','PANEL_RAW','PANEL+','PANEL_SNS','VIN','PH','SRP','VCC','VBAT','BAT+','BAT_RAW']}
    w['VLOAD+']=dict(heavy=[1.0,0.6,0.4,0.25],thin=[0.4,0.25,0.2]); w['3V3_LORA']=dict(heavy=[0.8,0.5,0.25],thin=[0.4,0.25,0.2])
    for k in (1,2):
        for i in (1,2,3): w['CELL%d_%d'%(k,i)]=[1.2,0.8]
        w['PFET%d'%k]=[1.0,0.6]; w['B%d-'%k]=dict(heavy=[1.2,0.8,0.5],thin=[0.8,0.5,0.3])
    w.update({n:[0.5,0.3,0.25] for n in ['LXL1','LXL2','LXE1','LXE2']})
    w.update({n:[0.4,0.25,0.2] for n in ['3V3_AON','REGN','BTST','HIDRV','LODRV','VREF','VBUS','VBUS_L']})
    w['+3V3']=dict(heavy=[0.6,0.4,0.25],thin=[0.3,0.2])
    w.update({n:[0.3,0.2] for n in ['+1V8','1V8_LTE','VSIM']})
    w['LTE_ANT']=[0.35]; w['ANT_OUT']=[0.35]
    heavy={'PANEL_IN':['J1','D1','D2'],'PANEL_RAW':['D2','J2','R1'],'PANEL+':['J2','R1','RS1'],'PANEL_SNS':['RS1','D3'],'VIN':['D3','Q1','C1','C2','C3','C4'],
           'PH':['Q1','Q2','L1'],'SRP':['L1','C9','C10','RS2'],'VCC':['RS2','C12','RS3','RS4'],'VBAT':['F7','RS3'],'BAT+':['J2','R2','F7'],
           'BAT_RAW':['J3','W1','J2','R2','F1','F2','F3','F4','F5','F6'],'VLOAD+':['RS4','C17','U6','C24','U10'],'3V3_LORA':['U6','C22','C23','U7','C30','C31'],
           '+3V3':['U11','C40','C41','U13','C45'],'B1-':['BT1','Q3','Q4'],'B2-':['BT2','Q5','Q6']}
    return dict(name='p2-repeater',dir='p2-repeater',widths=w,heavy=heavy,default_width=0.2,first=['LTE_ANT','ANT_OUT'],via_cost=30,
        layers={'LTE_ANT':(0,),'ANT_OUT':(0,)},
        planes={'GND':{},'VSYS':dict(incl=VSYS_R)},     # B1-/B2- are routed; their back pours only add copper
        fan_skip=['BT1','BT2'],
        clusters={'VSYS':[dict(pads=['U11.5','U11.6','U11.8','C38.1','C39.1'],vias=2),dict(pads=['U15.60','U15.62','U15.63','C49.1','C50.1'],vias=3),dict(pads=['U10.3','U10.6','D9.1','C35.1'],vias=2)],
                  'GND':[dict(pads=['U11.3','U11.9','U11.11','C38.2','C39.2'],vias=2),dict(pads=['U6.3','U6.9','U6.11'],vias=2)]},
        fan_heavy={'Q2':1,'C1':1,'C2':1,'C3':1,'C4':1,'C9':1,'C10':1,'C12':1,'C17':2,'D1':1,'Q3':1,'Q4':1,'Q5':1,'Q6':1,'C35':1,'C40':0,'C41':0,'C22':0,'C23':0},
        keepouts=[dict(rect=(15.1,23.8,33.1,36.3),layers=(0,),vias=True,name='under RAK4630')],
        zones=[('GND','F',None,0),('GND','I1',None,0),('GND','I2',None,0),('VSYS','I2',VSYS_R[0],1),('GND','B',None,0),
               ('B1-','B',[(1.0,0.6),(58.5,0.6),(58.5,10.8),(56.0,10.8),(56.0,19.5),(36.0,19.5),(36.0,10.8),(1.0,10.8)],1),
               ('B2-','B',[(61.5,0.6),(119.4,0.6),(119.4,21.0),(104.0,21.0),(104.0,10.8),(61.5,10.8)],1)],
        time_limit=2700,rounds=16,variants=[dict(via_cost=45),dict(fanout_last=True)])
SPECS={'rep':rep}
