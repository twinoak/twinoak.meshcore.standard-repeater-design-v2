"""p2m_drawing.py [output folder]: the dimension drawings of ../XP-PORT.md, as SVG, from the numbers in p2m_plan.py
(the one place where the module standard is written down). No KiCad needed.

  xp-module.svg      a module seen from its component side: outline, header, guide holes, captive screws
  xp-mainboard.svg   the lower half of the mainboard: the two ports, their standoffs, the outlines of the modules"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import p2m_plan as P
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs')
INK='#1c2530'; DIM='#1565a8'; SOFT='#8a94a0'; FILL='#eef2f6'; GOLD='#b58900'
def n(v): return ('%.2f'%v).rstrip('0').rstrip('.')
class Svg:
    def __init__(s,w,h,k): s.w,s.h,s.k=w,h,k; s.o=[]
    def X(s,v): return n(v*s.k)
    def line(s,x1,y1,x2,y2,c=INK,w=0.25,dash=None): s.o.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>'%(s.X(x1),s.X(y1),s.X(x2),s.X(y2),c,n(w*s.k),' stroke-dasharray="%s"'%dash if dash else ''))
    def rect(s,x0,y0,x1,y1,c=INK,w=0.3,fill='none',r=0,dash=None): s.o.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'%(s.X(x0),s.X(y0),s.X(x1-x0),s.X(y1-y0),s.X(r),fill,c,n(w*s.k),' stroke-dasharray="%s"'%dash if dash else ''))
    def circ(s,x,y,d,c=INK,w=0.25,fill='none'): s.o.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>'%(s.X(x),s.X(y),s.X(d/2),fill,c,n(w*s.k)))
    def text(s,x,y,t,size=2.2,c=INK,anchor='middle',rot=0,bold=False):
        tr=' transform="rotate(%s %s %s)"'%(rot,s.X(x),s.X(y)) if rot else ''
        s.o.append('<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s"%s%s>%s</text>'%(s.X(x),s.X(y),n(size*s.k),c,anchor,' font-weight="600"' if bold else '',tr,t.replace('&','&amp;').replace('<','&lt;')))
    def hdim(s,x1,x2,y,t=None,ext=None):
        """horizontal dimension at height y; ext: the y the extension lines come from"""
        for x in (x1,x2):
            if ext is not None: s.line(x,ext,x,y+(1 if y>ext else -1),DIM,0.12)
        s.line(x1,y,x2,y,DIM,0.15); s.tick(x1,y); s.tick(x2,y); s.text((x1+x2)/2,y-0.8,t or n(abs(x2-x1)),2.0,DIM)
    def vdim(s,y1,y2,x,t=None,ext=None,side=-1):
        for y in (y1,y2):
            if ext is not None: s.line(ext,y,x+(1 if x>ext else -1),y,DIM,0.12)
        s.line(x,y1,x,y2,DIM,0.15); s.tick(x,y1); s.tick(x,y2); s.text(x+side*0.9,(y1+y2)/2,t or n(abs(y2-y1)),2.0,DIM,rot=-90)
    def tick(s,x,y): s.line(x-0.6,y+0.6,x+0.6,y-0.6,DIM,0.2)
    def save(s,path,title):
        t='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" font-family="Helvetica, Arial, sans-serif">\n<title>%s</title>\n<rect width="100%%" height="100%%" fill="#ffffff"/>\n'%(n(s.w*s.k),n(s.h*s.k),title)
        open(path,'w',newline='\n').write(t+'\n'.join(s.o)+'\n</svg>\n'); print(os.path.basename(path))
W=P.MOD_W; PX,PY=P.PORT
def pins(s,ox,oy,label=True):
    for k in range(12):
        x=ox+PX-13.97+2.54*k
        for j,y in enumerate((oy+PY+1.27,oy+PY-1.27)):
            num=2*k+1+j
            if num==1: s.rect(x-0.85,y-0.85,x+0.85,y+0.85,GOLD,0.2,'#f6e7b0')
            else: s.circ(x,y,1.7,GOLD,0.2,'#f6e7b0')
def module():
    s=Svg(132,146,6); ox,oy=42,20
    s.text(59,7,'XP module, seen from the component side (dimensions in mm)',3.0,bold=True)
    s.rect(ox,oy,ox+W,oy+P.LTE_H,SOFT,0.25,'none',1.5,dash='6 5'); s.rect(ox,oy,ox+W,oy+P.LORA_H,INK,0.4,FILL,1.5)
    s.rect(ox+PX-15.24,oy+PY-2.54,ox+PX+15.24,oy+PY+2.54,INK,0.25,'#ffffff'); pins(s,ox,oy)
    for gx,gy in P.GUIDE: s.circ(ox+gx,oy+gy,3.1,INK,0.3,'#ffffff'); s.circ(ox+gx,oy+gy,7.4,SOFT,0.15)
    for sx,sy in P.SCREW: s.circ(ox+sx,oy+sy,6.77,INK,0.3,'#ffffff'); s.circ(ox+sx,oy+sy,8.8,SOFT,0.15)
    s.text(ox+PX-16.8,oy+PY+2.0,'1',1.8); s.text(ox+PX-16.8,oy+PY-0.6,'2',1.8); s.text(ox+PX+17.2,oy+PY+2.0,'23',1.8); s.text(ox+PX+17.2,oy+PY-0.6,'24',1.8)
    s.text(ox+W/2,oy+30,'components',2.2,SOFT); s.text(ox+W/2,oy+33.5,'(nothing on the back)',2.0,SOFT)
    s.text(ox+W/2,oy+P.LORA_H+11,'a longer module goes on',2.0,SOFT); s.text(ox+W/2,oy+P.LORA_H+14,'this way, to 112 at most',2.0,SOFT)
    # dimensions
    s.hdim(ox,ox+W,oy-9,ext=oy); s.hdim(ox,ox+P.GUIDE[0][0],oy-4.5,ext=oy+P.GUIDE[0][1]); s.hdim(ox+P.GUIDE[0][0],ox+P.GUIDE[1][0],oy-4.5,ext=oy+P.GUIDE[1][1])
    s.vdim(oy,oy+P.GUIDE[0][1],ox-6,ext=ox+P.GUIDE[0][0]); s.vdim(oy,oy+PY,ox-12,ext=ox+PX-15.24); s.vdim(oy,oy+P.SCREW[0][1],ox-18,ext=ox+P.SCREW[0][0]); s.vdim(oy,oy+P.LORA_H,ox-24,ext=ox)
    s.vdim(oy,oy+P.LTE_H,ox-30,t='%s max'%n(P.LTE_H),ext=ox)
    s.hdim(ox,ox+PX,oy+PY+13,ext=oy+PY)
    s.hdim(ox,ox+PX-13.97,oy+PY+8,ext=oy+PY+1.27)
    s.hdim(ox,ox+P.SCREW[0][0],oy+P.SCREW[0][1]-8,ext=oy+P.SCREW[0][1]); s.hdim(ox+P.SCREW[0][0],ox+P.SCREW[1][0],oy+P.SCREW[0][1]-8,ext=oy+P.SCREW[1][1])
    # notes
    x=ox+W+4
    for i,(y,t) in enumerate(((oy+P.GUIDE[0][1],'2 guide holes 3.1, not plated'),(oy+P.GUIDE[0][1]+3,'back: no copper within 3.7'),(oy+PY-1,'header 2 x 12, 2.54 mm, pin 1 at (%s, %s)'%(n(PX-13.97),n(PY+1.27))),(oy+PY+2,'odd pins in the lower row; middle at (%s, %s)'%(n(PX),n(PY))),
                              (oy+P.SCREW[0][1]-1.5,'2 captive screws'),(oy+P.SCREW[0][1]+1.5,'PEM PFK-M3-40: hole 6.73 +0.08'),(oy+P.SCREW[0][1]+4.5,'no copper within 4.4'),
                              (oy+P.LORA_H+3,'corners R 1.5, board 1.6 thick'))): s.text(x,y,t,1.9,INK,'start')
    s.save(os.path.join(OUT,'xp-module.svg'),'XP module outline')
def mainboard():
    y0=112; s=Svg(175,168,5); ox,oy=14,14-y0
    s.text(87,7,'Mainboard P2-E, lower half: the two ports (mm from the board\'s top-left corner)',3.0,bold=True)
    pts=[(0,y0),(147,y0),(147,238),(137,238),(137,248),(10,248),(10,238),(0,238)]
    s.o.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>'%(' '.join('%s,%s'%(s.X(ox+x),s.X(oy+y)) for x,y in pts),FILL,INK,n(0.4*s.k)))
    s.rect(ox+46.5,oy+170,ox+100.5,oy+224,SOFT,0.3,'#dfe4ea'); s.text(ox+73.5,oy+197,'cavity filter',2.4,SOFT); s.text(ox+73.5,oy+200.5,'54 x 54, 45 high',2.0,SOFT)
    s.rect(ox+4.8,oy+y0,ox+62.2,oy+123,SOFT,0.3,'#dfe4ea'); s.rect(ox+84.8,oy+y0,ox+142.2,oy+123,SOFT,0.3,'#dfe4ea'); s.text(ox+33.5,oy+119,'cell holder',2.0,SOFT); s.text(ox+113.5,oy+119,'cell holder',2.0,SOFT)
    for name,(px,py) in (('A',P.PORT_A),('B',P.PORT_B)):
        s.rect(ox+px,oy+py,ox+px+W,oy+py+P.LTE_H,SOFT,0.25,'none',1.5,dash='5 4'); s.rect(ox+px,oy+py,ox+px+W,oy+py+P.LORA_H,DIM,0.3,'none',1.5)
        s.rect(ox+px+PX-15.24,oy+py+PY-2.54,ox+px+PX+15.24,oy+py+PY+2.54,INK,0.3,'#ffffff'); pins(s,ox+px,oy+py)
        for gx,gy in P.GUIDE: s.circ(ox+px+gx,oy+py+gy,6.4,INK,0.3,'#ffffff'); s.circ(ox+px+gx,oy+py+gy,3.0,INK,0.2,INK)
        for gx,gy in P.SCREW: s.circ(ox+px+gx,oy+py+gy,6.4,INK,0.3,'#ffffff'); s.circ(ox+px+gx,oy+py+gy,3.2,INK,0.2)
        s.text(ox+px+W/2,oy+py+26,'PORT %s'%name,3.0,DIM,bold=True); s.text(ox+px+W/2,oy+py+31,'socket middle (%s, %s)'%(n(px+PX),n(py+PY)),2.0)
        s.text(ox+px+W/2,oy+py+38,'guide standoffs',2.0); s.text(ox+px+W/2,oy+py+41,'(%s, %s) and (%s, %s)'%(n(px+P.GUIDE[0][0]),n(py+P.GUIDE[0][1]),n(px+P.GUIDE[1][0]),n(py+P.GUIDE[1][1])),2.0)
        s.text(ox+px+W/2,oy+py+68,'screw standoffs',2.0); s.text(ox+px+W/2,oy+py+71,'(%s, %s) and (%s, %s)'%(n(px+P.SCREW[0][0]),n(py+P.SCREW[0][1]),n(px+P.SCREW[1][0]),n(py+P.SCREW[1][1])),2.0)
        s.text(ox+px+W/2,oy+py+P.LORA_H-2,'module %s x %s'%(n(W),n(P.LORA_H)),2.0,DIM); s.text(ox+px+W/2,oy+py+P.LTE_H-2,'longest module: %s'%n(P.LTE_H),2.0,SOFT)
    s.text(ox+73.5,oy+P.PORT_A[1]+4,'a module\'s top edge: y = %s'%n(P.PORT_A[1]),2.0,DIM); s.text(ox+73.5,oy+P.PORT_A[1]+7.5,'3 below the cell holders',2.0,DIM)
    s.text(ox+73.5,oy+232,'longest module ends at y = %s'%n(P.PORT_A[1]+P.LTE_H),2.0,DIM)
    for i,t in enumerate(('A module stands %s from the board\'s side edge and %s from the filter\'s body; its underside is 10 above this board.'%(n(P.PORT_A[0]),n(46.5-P.PORT_A[0]-W)),
                          'Under a module: the enclosure screws H1 / H3 (and H5 / H7 under one of 112). Take the modules off before the mainboard.')):
        s.text(ox,oy+255+4*i,t,2.2,INK,'start')
    s.save(os.path.join(OUT,'xp-mainboard.svg'),'P2-E mainboard ports')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); module(); mainboard()
