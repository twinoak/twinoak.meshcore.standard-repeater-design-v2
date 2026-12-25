"""mkport.py [lib folder]: the expansion port ("XP") of the modular P2 in the TwinOak library.

Adds, or writes again, and touches nothing else:
  lib/TwinOak.kicad_sym   symbol XP_Port (24 named pins, as a module sees them)
  lib/TwinOak.pretty      XP_Port_Module_2x12        long-pin header on a module, pins down through the board
                          XP_Port_Mainboard_2x12     the socket under it on the mainboard
                          XP_Guide_Hole_M3           hole in a module for a guide pin
                          PEM_PFK-M3-40              hole in a module for a captive panel screw
                          XP_Standoff_M3x10_Guide    mainboard: standoff with the guide pin standing up out of it
                          XP_Standoff_M3x10_Screw    mainboard: standoff the captive screw goes into
The pin table PINS and the dimensions here are the port's definition; ../XP-PORT.md describes them in words.
mklib.py calls library() at its end, so that a rebuilt library has these again. Line ends: an existing file keeps
its own, a new file is LF."""
import os,re,sys,uuid
NS=uuid.UUID('6b1f0e1c-2f7d-4c51-9a55-7e1d4a0c5e21')
def U(*k): return str(uuid.uuid5(NS,'xp '+' '.join(map(str,k))))
def n(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in ('-0','') else s
# pin number -> name, as the module sees it. Odd pins are the row nearer the module's first-pin mark.
PINS={1:'VLOAD',2:'VLOAD',3:'GND',4:'GND',5:'SDA',6:'SCL',7:'STATUS_K',8:'GND',9:'TX',10:'RX',11:'AUX',12:'GND',
      13:'CTL_nRST',14:'TGT_nRST',15:'CTL_KILL',16:'TGT_KILL',17:'CTL_SWDIO',18:'TGT_SWDIO',19:'CTL_SWCLK',20:'TGT_SWCLK',
      21:'SP1',22:'SP2',23:'SP3',24:'GND'}
# what the mainboard joins between port A and port B: a pin of A goes to this pin of B (and B's to A's)
CROSS={9:10,10:9,13:14,14:13,15:16,16:15,17:18,18:17,19:20,20:19}
STRAIGHT=[5,6,7,11,21,22,23]
PITCH=2.54; NCOL=12
def pad_xy(num):
    """pad centre in the footprint: origin at the middle of the pattern, x along the rows, y down; pin 1 lower left"""
    c=(num-1)//2; return (-PITCH*(NCOL-1)/2+PITCH*c, PITCH/2 if num%2 else -PITCH/2)
# the symbol: where each pin sits (x, y, angle) in library coordinates (y up), body from -12.7 to 12.7
SYM={1:(-15.24,15.24,0),2:(-15.24,12.7,0),5:(-15.24,7.62,0),6:(-15.24,5.08,0),7:(-15.24,2.54,0),
     21:(-15.24,-2.54,0),22:(-15.24,-5.08,0),23:(-15.24,-7.62,0),
     9:(15.24,15.24,180),10:(15.24,12.7,180),11:(15.24,10.16,180),
     13:(15.24,5.08,180),15:(15.24,2.54,180),17:(15.24,0,180),19:(15.24,-2.54,180),
     14:(15.24,-7.62,180),16:(15.24,-10.16,180),18:(15.24,-12.7,180),20:(15.24,-15.24,180),
     3:(-5.08,-25.4,90),4:(-2.54,-25.4,90),8:(0,-25.4,90),12:(2.54,-25.4,90),24:(5.08,-25.4,90)}
def symbol():
    def prop(name,val,x,y,hide,just=None):
        return ('\t\t(property "%s" "%s"\n\t\t\t(at %s %s 0)\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n%s\t\t\t(effects\n\t\t\t\t(font\n'
                '\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n%s\t\t\t)\n\t\t)\n')%(name,val,n(x),n(y),'\t\t\t(hide yes)\n' if hide else '',
                                                                       '\t\t\t\t(justify %s)\n'%just if just else '')
    t=('\t(symbol "XP_Port"\n\t\t(pin_names\n\t\t\t(offset 1.016)\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
       '\t\t(in_pos_files yes)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n')
    t+=prop('Reference','J',-12.7,21.59,False,'left')+prop('Value','XP port',-12.7,19.05,False,'left')
    t+=prop('Footprint','TwinOak:XP_Port_Module_2x12',0,0,True)+prop('Datasheet','',0,0,True)
    t+=prop('Description','Expansion port of the modular P2: 2 x 12, 2.54 mm. Pin names as the module sees them; the mainboard crosses TX/RX and CTL/TGT between its two ports (XP-PORT.md)',0,0,True)
    t+=('\t\t(symbol "XP_Port_1_1"\n\t\t\t(rectangle\n\t\t\t\t(start -12.7 17.78)\n\t\t\t\t(end 12.7 -22.86)\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n'
        '\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type background)\n\t\t\t\t)\n\t\t\t)\n')
    for num in sorted(SYM):
        x,y,a=SYM[num]
        t+=('\t\t\t(pin passive line\n\t\t\t\t(at %s %s %d)\n\t\t\t\t(length 2.54)\n\t\t\t\t(name "%s"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n'
            '\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t\t(number "%d"\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n'
            '\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n')%(n(x),n(y),a,PINS[num],num)
    t+='\t\t)\n\t\t(embedded_fonts no)\n\t)\n'
    return t
def pin_at(num,x,y):
    """where pin num's wire end is on a sheet when the symbol stands at x, y unturned"""
    px,py,a=SYM[num]; return (round(x+px,2),round(y-py,2))
# ---------------------------------------------------------------- footprints
def _f(name,descr,tags,attr,body,model=None,ref_at=(0,-4.4)):
    t=('(footprint "%s"\n\t(version 20260206)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(layer "F.Cu")\n\t(descr "%s")\n\t(tags "%s")\n'%(name,descr,tags))
    def prop(k,v,x,y,layer,hide=False):
        return '\t(property "%s" "%s" (at %s %s 0) (layer "%s")%s (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))\n'%(k,v,n(x),n(y),layer,' (hide yes)' if hide else '',U(name,k))
    t+=prop('Reference','REF**',ref_at[0],ref_at[1],'F.SilkS')+prop('Value',name,0,-ref_at[1],'F.Fab')+prop('Datasheet','',0,0,'F.Fab',True)+prop('Description','',0,0,'F.Fab',True)
    t+='\t(attr %s)\n'%attr+body+'\t(embedded_fonts no)\n'
    if model: t+='\t(model "${KIPRJMOD}/../lib/TwinOak.3dshapes/%s.step"\n\t\t(offset\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n\t\t(rotate\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t)\n'%model
    return t+')\n'
def _line(name,i,x1,y1,x2,y2,layer,w): return '\t(fp_line (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s") (uuid "%s"))\n'%(n(x1),n(y1),n(x2),n(y2),n(w),layer,U(name,'l',i,layer))
def _rect(name,i,x1,y1,x2,y2,layer,w): return '\t(fp_rect (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n'%(n(x1),n(y1),n(x2),n(y2),n(w),layer,U(name,'r',i,layer))
def _circ(name,i,r,layer,w,cx=0,cy=0): return '\t(fp_circle (center %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n'%(n(cx),n(cy),n(cx+r),n(cy),n(w),layer,U(name,'c',i,layer))
def _text(name,i,s,x,y,layer,size=1.0,th=0.15):
    return '\t(fp_text user "%s" (at %s %s 0) (layer "%s") (uuid "%s") (effects (font (size %s %s) (thickness %s))%s))\n'%(s,n(x),n(y),layer,U(name,'t',i,layer),n(size),n(size),n(th),' (justify mirror)' if layer.startswith('B.') else '')
def _keepout(name,i,r,layers,pour='not_allowed'):
    import math
    pts=' '.join('(xy %s %s)'%(n(round(r*math.cos(2*math.pi*k/24),3)),n(round(r*math.sin(2*math.pi*k/24),3))) for k in range(24))
    return ('\t(zone (layers %s) (uuid "%s") (hatch full 0.508) (connect_pads (clearance 0)) (min_thickness 0.254)\n'
            '\t\t(keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour %s) (footprints allowed))\n'
            '\t\t(placement (enabled no) (sheetname ""))\n\t\t(fill (thermal_gap 0.508) (thermal_bridge_width 0.508) (island_removal_mode 0))\n'
            '\t\t(polygon (pts %s))\n\t)\n')%(' '.join('"%s"'%l for l in layers),U(name,'ko',i),pour,pts)
def port(name,descr,model,socket):
    L=PITCH*NCOL/2; Wd=PITCH          # half length, half width of the body: 30.48 x 5.08
    b=''
    for num in range(1,2*NCOL+1):
        x,y=pad_xy(num)
        b+='\t(pad "%d" thru_hole %s (at %s %s) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "%s"))\n'%(num,'rect' if num==1 else 'circle',n(x),n(y),U(name,'pad',num))
    b+=_rect(name,0,-L,-Wd,L,Wd,'F.Fab',0.1)+_rect(name,1,-L-0.5,-Wd-0.5,L+0.5,Wd+0.5,'F.CrtYd',0.05)
    s=0.12; a=L+0.13; c=Wd+0.13
    b+=_line(name,0,-a,-c,a,-c,'F.SilkS',s)+_line(name,1,a,-c,a,c,'F.SilkS',s)+_line(name,2,a,c,-a+1.4,c,'F.SilkS',s)+_line(name,3,-a,c-1.4,-a,-c,'F.SilkS',s)
    b+=_line(name,4,-a-0.3,c+0.3,-a+1.4,c+0.3,'F.SilkS',s)+_line(name,5,-a-0.3,c+0.3,-a-0.3,c-1.4,'F.SilkS',s)      # corner at pin 1
    b+=_text(name,0,'1',-L-1.3,PITCH/2,'F.SilkS',0.8,0.15)+_text(name,1,'2',-L-1.3,-PITCH/2,'F.SilkS',0.8,0.15)+_text(name,2,'23',L+1.7,PITCH/2,'F.SilkS',0.8,0.15)+_text(name,3,'24',L+1.7,-PITCH/2,'F.SilkS',0.8,0.15)
    b+=_text(name,4,'XP socket 8.5 mm' if socket else 'XP header: pins down through the board, 6.9 mm below it',0,0,'F.Fab',0.8,0.12)
    return _f(name,descr,'TwinOak P2 expansion port XP 2x12 2.54mm','through_hole',b,model,(0,-4.2))
def footprints():
    out={}
    out['XP_Port_Module_2x12']=port('XP_Port_Module_2x12',
        'Expansion port, module side: 2 x 12 pin header, 2.54 mm, body on the front, the long pins go DOWN through the board and stand 6.9 mm '
        'below it (posts 8.5 mm; total length 14 mm), into XP_Port_Mainboard_2x12 on the mainboard 10 mm below. Same pad numbers at the same '
        'places as the mainboard part, seen from the front: pin 1 lower left, odd pins in the lower row. Origin at the middle of the pattern.',
        'XP_Header_2x12_Through_Board',False)
    out['XP_Port_Mainboard_2x12']=port('XP_Port_Mainboard_2x12',
        'Expansion port, mainboard side: 2 x 12 socket, 2.54 mm, 8.5 mm high, gold. Pad numbers as on the module (XP_Port_Module_2x12), not as '
        "KiCad's PinSocket footprints, because the module is not turned over: its pins come down through it. Origin at the middle of the pattern.",
        'XP_Socket_2x12_H8.5',True)
    name='XP_Guide_Hole_M3'
    b='\t(pad "" np_thru_hole circle (at 0 0) (size 3.1 3.1) (drill 3.1) (layers "*.Cu" "*.Mask") (uuid "%s"))\n'%U(name,'pad')
    b+=_circ(name,0,2.3,'F.SilkS',0.12)+_circ(name,1,1.55,'F.Fab',0.1)+_circ(name,2,2.6,'F.CrtYd',0.05)+_circ(name,3,3.7,'B.CrtYd',0.05)+_circ(name,4,3.2,'B.Fab',0.1)
    b+=_text(name,0,'standoff M3 x 10 under the board',0,4.6,'B.Fab',0.8,0.12)+_keepout(name,0,3.7,['B.Cu'])
    out[name]=_f(name,'Hole for a guide pin of an expansion port: 3.1 mm, not plated, for an M3 thread standing 13 mm up out of a 10 mm standoff on the '
                 'mainboard. The standoff (6.35 mm across its corners) carries the board: no copper on the back within 3.7 mm.',
                 'TwinOak P2 expansion port guide pin','board_only exclude_from_pos_files exclude_from_bom',b,None,(0,-3.4))
    name='PEM_PFK-M3-40'
    b='\t(pad "" np_thru_hole circle (at 0 0) (size 6.77 6.77) (drill 6.77) (layers "*.Cu" "*.Mask") (uuid "%s"))\n'%U(name,'pad')
    b+=_circ(name,0,4.4,'F.SilkS',0.12)+_circ(name,1,3.96,'F.Fab',0.1)+_circ(name,2,5.0,'F.CrtYd',0.05)+_circ(name,3,3.7,'B.CrtYd',0.05)+_circ(name,4,3.2,'B.Fab',0.1)
    b+=_text(name,0,'PFK-M3-40',0,0,'F.Fab',0.8,0.12)+_text(name,1,'standoff M3 x 10 under the board',0,4.6,'B.Fab',0.8,0.12)
    b+=_keepout(name,0,4.4,['F.Cu','In1.Cu','In2.Cu','B.Cu'])
    out[name]=_f(name,'Hole for a PEM PFK-M3-40 captive panel screw (broaching type, for printed circuit boards 1.53 mm and thicker): 6.73 +0.08 mm, '
                 'not plated; drawn 6.77 so that a drill tolerance of 0.05 stays inside. The knurled shank cuts into the laminate out to 7.19 mm: no copper on '
                 'any layer within 4.4 mm of the centre. Head 7.92 mm, 13.7 mm above the board when released. Pressed in after assembly.',
                 'PEM PFK captive panel screw M3 broaching','board_only exclude_from_pos_files exclude_from_bom',b,'PEM_PFK-M3-40',(0,-5.7))
    for name,what,model in (('XP_Standoff_M3x10_Guide','GUIDE: M3 x 25 screw from the back, its thread stands 13.4 mm up out of the standoff as the guide pin','XP_Standoff_M3x10_Guide'),
                            ('XP_Standoff_M3x10_Screw','SCREW: M3 x 4 screw from the back (not longer: the captive screw of the module comes in from above and takes up to 6.8 mm of the thread)','XP_Standoff_M3x10_Screw')):
        b='\t(pad "1" thru_hole circle (at 0 0) (size 6.4 6.4) (drill 3.2) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (zone_connect 2) (uuid "%s"))\n'%U(name,'pad')
        b+=_circ(name,0,3.5,'F.SilkS',0.12)+_circ(name,1,3.2,'F.Fab',0.1)+_circ(name,2,3.7,'F.CrtYd',0.05)+_circ(name,3,3.3,'B.CrtYd',0.05)
        b+=_text(name,0,name.split('_')[-1].upper(),0,0,'F.Fab',0.7,0.1)
        out[name]=_f(name,'Mainboard, expansion port: hexagonal standoff M3 x 10 mm (internal thread both ends, 5.5 mm across flats) on the front. '+what+'. Hole 3.2, pad 6.4 on GND.',
                     'TwinOak P2 expansion port standoff M3','through_hole board_only exclude_from_pos_files exclude_from_bom',b,model,(0,-4.5))
    return out
def library(lib):
    """lib: the folder that holds TwinOak.kicad_sym and TwinOak.pretty"""
    p=os.path.join(lib,'TwinOak.kicad_sym'); raw=open(p,'rb').read(); crlf=b'\r\n' in raw; t=raw.decode('utf-8').replace('\r\n','\n')
    m=re.search(r'\n\t\(symbol "XP_Port"\n',t)
    if m:
        e=t.index('\n\t)\n',m.start()+1)+4; t=t[:m.start()+1]+t[e:]
    j=t.rindex('\n)')+1; t=t[:j]+symbol()+t[j:]
    open(p,'wb').write((t.replace('\n','\r\n') if crlf else t).encode('utf-8'))
    for name,txt in footprints().items():
        q=os.path.join(lib,'TwinOak.pretty',name+'.kicad_mod')
        cr=os.path.exists(q) and b'\r\n' in open(q,'rb').read()
        open(q,'wb').write((txt.replace('\n','\r\n') if cr else txt).encode('utf-8'))
    return 'XP_Port, %d footprints'%len(footprints())
if __name__=='__main__':
    print(library(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib')))
