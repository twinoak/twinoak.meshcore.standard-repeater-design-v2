"""Per-board routing choices: track widths by net (first choice first), which parts carry the current, keep-outs."""
def lora():
    w={n:[0.5,0.3,0.2] for n in ['+3V3','3V3_IN','VBUS','VBACKUP']}
    return dict(name='p2-card-lora-rak4630',dir='card-lora-rak4630',widths=w,default_width=0.25,
        keepouts=[dict(rect=(18.0,27.0,36.0,39.5),layers=(0,),vias=True)])   # under the RAK4630: nothing on the top layer
R3V3_LTE=[(0.5,0.5,31.0,38.8),(31.0,27.6,39.6,30.9)]     # the 3.3 V part of the power layer on the LTE card; the rest of that layer is VSYS
def lte():
    w={n:[0.6,0.4,0.25,0.2] for n in ['VBAT_IN','VBUS','LX1','LX2']}
    w.update({n:[0.3,0.2] for n in ['+1V8','1V8_LTE','VSIM']})
    w['LTE_ANT']=[0.35]; w['ANT_OUT']=[0.35]
    return dict(name='p2-card-lte-gm02sp',dir='card-lte-gm02sp',widths=w,default_width=0.2,first=['LTE_ANT','ANT_OUT'],fanout_last=False,via_cost=45,
        layers={'LTE_ANT':(0,),'ANT_OUT':(0,)},
        planes={'GND':{},'VSYS':dict(excl=R3V3_LTE),'+3V3':dict(incl=R3V3_LTE)},
        clusters={'VSYS':[dict(pads=['U4.5','U4.6','U4.8','C7.1','C8.1'],vias=2),dict(pads=['U1.60','U1.62','U1.63','C6.1','C5.1','C3.1','C4.1'],vias=3),dict(pads=['U3.3','U3.6','D1.1','C2.1'],vias=2)],
                  '+3V3':[dict(pads=['U4.1','U4.10','C9.1','C10.1','C11.1'],vias=2),dict(pads=['U2.2','C14.1','C15.1'],vias=2),dict(pads=['U5.3','C12.1'],vias=1)],
                  'GND':[dict(pads=['U4.3','U4.9','U4.11','C7.2','C8.2'],vias=2)]},
        fan_heavy={'C9':0,'C10':0,'C2':1,'C3':0,'C4':0,'C6':0,'L1':0},
        zones=[('GND','F',None,0),('GND','I1',None,0),('VSYS','I2',None,0)]+[('+3V3','I2',[(0.5,0.5),(31.0,0.5),(31.0,27.6),(39.6,27.6),(39.6,30.9),(31.0,30.9),(31.0,38.8),(0.5,38.8)],1)]+[('GND','B',None,0)],
        variants=[dict(via_cost=30),dict(fanout_last=True)])
def base():
    P=dict(heavy=[1.5,1.0,0.6],thin=[0.4,0.25,0.2])
    w={n:P for n in ['PANEL_IN','PANEL_RAW','PANEL+','PANEL_SNS','VIN','PH','SRP','VCC','VBAT','BAT+','BAT_RAW']}
    w['VLOAD+']=dict(heavy=[1.0,0.6,0.4,0.25],thin=[0.4,0.25,0.2]); w['3V3_LORA']=dict(heavy=[0.8,0.5,0.25],thin=[0.4,0.25,0.2])
    w.update({n:[0.5,0.25] for n in ['LX1','LX2']})
    w.update({n:[0.4,0.25,0.2] for n in ['3V3_AON','REGN','BTST','HIDRV','LODRV','VREF']})
    heavy={'PANEL+':['SW1','RS2'],'PANEL_SNS':['RS2','D6'],'VIN':['D6','Q1','C1','C2','C3','C4'],'PH':['Q1','Q2','L1'],'SRP':['L1','C8','C9','RS1'],
           'VCC':['RS1','C11','RS3','RS4'],'VBAT':['F1','RS3'],'VLOAD+':['RS4','C24','C25','U4','C16','C17','J11'],'3V3_LORA':['U4','C19','C20','C21','J10']}
    return dict(name='p2-baseboard',dir='baseboard',widths=w,heavy=heavy,default_width=0.25,via_cost=45,
        clusters={'GND':[dict(pads=['U4.3','U4.9','U4.11'],vias=2)]},
        fan_heavy={'Q2':1,'C1':1,'C2':1,'C3':1,'C4':1,'C8':1,'C9':1,'C11':1,'C24':2,'C25':1,'D5':1,'C16':0,'C17':0,'C19':0,'C20':0,'C21':0},
        variants=[dict(via_cost=30)])
SPECS={'lora':lora,'lte':lte,'base':base}
