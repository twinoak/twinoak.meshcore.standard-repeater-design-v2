"""rails.py <out folder> <sheet> [<sheet> ...]: one naming and one drawing style for the supply rails of saved sheets.

  1. Renames nets by RENAME: the value of power symbols, the text of global and local labels.
  2. Draws every supply rail (RAILS) as a power symbol: a global label of a rail becomes a power:VCC symbol (power:GND
     for GND) at the label's connection point, pointing the way the label pointed. Signals and sense nodes that are
     not supplies (VREF, MPPSET ...) stay global labels.
Byte for byte otherwise; each sheet keeps its line endings. Check with chkrepo.py / a netlist comparison afterwards:
the connections must not change, only names."""
import sys,os,re,uuid
RENAME={'PANEL_IN':'VPANEL_IN','PANEL_RAW':'VPANEL_RAW','PANEL+':'VPANEL','PANEL_SNS':'VPANEL_SNS','VIN':'VCHG_IN',
        'VCC':'VMAIN','VBAT':'VBAT_SNS','BAT+':'VBAT','BAT_RAW':'VCELL','VLOAD+':'VLOAD','+3V3':'3V3_MGMT',
        '+1V8':'1V8_MGMT','VBUS':'VUSB_ESP','VBUS_L':'VUSB_LORA'}
TP=dict(RENAME,PANEL_SNS='VPANEL_SNS')
RAILS={'GND','VPANEL_IN','VPANEL_RAW','VPANEL','VPANEL_SNS','VCHG_IN','VMAIN','VBAT_SNS','VBAT','VCELL','VLOAD','VSYS',
       '3V3_LORA','3V3_AON','3V3_MGMT','1V8_MGMT','1V8_LTE','VSIM','VUSB_ESP','VUSB_LORA'}
# power symbol rotation for a label pointing 0 (right) / 90 (up) / 180 (left) / 270 (down), and where its value goes
ROT={'VCC':{0:270,90:0,180:90,270:180},'GND':{0:90,90:180,180:270,270:0}}
def num(v):
    s=('%.4f'%v).rstrip('0').rstrip('.'); return '0' if s in ('-0','') else s
def blocks(t,kind):
    out=[]
    for m in re.finditer(r'\n\t\(%s\b'%kind,t):
        s=m.start()+1; e=t.index('\n\t)\n',s)+4; out.append((s,e,t[s:e]))
    return out
def place_value(c,name,x,y,r):
    """Fields at the symbol's origin, the value beside the symbol's tip and readable: above/below for an upright or
    hanging symbol, left/right of a sideways one (field angle 90 and swapped justification there, because KiCad turns
    field text and justification with the symbol)."""
    kind='GND' if '(lib_id "power:GND")' in c else 'VCC'
    tip={0:(0,-1),90:(-1,0),180:(0,1),270:(1,0)}[r]
    if kind=='GND': tip=(-tip[0],-tip[1])
    d=5.08 if tip[1]>0 else 3.81
    vx,vy=x+tip[0]*d,y+tip[1]*d
    def fld(m):
        head='(property "%s" "%s"\n\t\t\t'%(m.group(1),m.group(2) if m.group(1)!='Value' else name)
        if m.group(1)!='Value': return head+'(at %s %s 0)%s'%(num(x),num(y),m.group(3))
        eff=re.sub(r'\n\t\t\t\t\(justify [^)]*\)','',m.group(3))
        if r in (90,270):
            j='left' if tip[0]<0 else 'right'   # swapped: KiCad mirrors justification for a sideways symbol
            eff=re.sub(r'(\n\t\t\t\t\(font\n\t\t\t\t\t\(size [^)]*\)\n\t\t\t\t\))',r'\1\n\t\t\t\t(justify %s)'%j,eff,count=1)
            return head+'(at %s %s 90)%s'%(num(vx),num(vy),eff)
        return head+'(at %s %s 0)%s'%(num(vx),num(vy),eff)
    return re.sub(r'\(property "([^"]+)" "([^"]*)"\n\t\t\t\(at [-0-9.]+ [-0-9.]+ [-0-9.]+\)((?:\n\t\t\t[^\n]*)*?\n\t\t\t\(effects(?:\n\t\t\t\t[^\n]*)*?\n\t\t\t\))',fld,c)

def run(outdir,sheets):
    texts={}; crlf={}
    for p in sheets:
        raw=open(p,'rb').read(); crlf[p]=b'\r\n' in raw; texts[p]=raw.decode('utf-8').replace('\r\n','\n')
    nxt=max(int(x) for t in texts.values() for x in re.findall(r'\(property "Reference" "#PWR0*(\d+)"',t))+1
    for p in sheets:
        t=texts[p]; stats={'power values':0,'labels':0,'labels to power symbols':0}
        # 1) renames
        def rv(m):
            v=m.group(2)
            if v in RENAME: stats['power values']+=1; return m.group(1)+'"%s"'%RENAME[v]
            return m.group(0)
        out=[]; last=0
        for s,e,blk in blocks(t,'symbol'):
            if '(lib_id "power:' in blk and '(lib_id "power:PWR_FLAG")' not in blk:
                nb=re.sub(r'(\(property "Value" )"([^"]*)"',rv,blk,count=1)
                if nb!=blk: out.append(t[last:s]+nb); last=e
        out.append(t[last:]); t=''.join(out)
        # test points are named after their net: same rename (PANEL_SNS was the old name of VPANEL_SNS)
        out=[]; last=0
        for s,e,blk in blocks(t,'symbol'):
            if re.search(r'\(property "Reference" "TP\d+"',blk):
                nb=re.sub(r'(\(property "Value" )"([^"]*)"',lambda m:m.group(1)+'"%s"'%TP.get(m.group(2),m.group(2)),blk,count=1)
                if nb!=blk: stats['test points']=stats.get('test points',0)+1; out.append(t[last:s]+nb); last=e
        out.append(t[last:]); t=''.join(out)
        def rl(m):
            v=m.group(2)
            if v in RENAME: stats['labels']+=1; return m.group(1)+'"%s"'%RENAME[v]
            return m.group(0)
        t=re.sub(r'(\n\t\((?:global_label|label) )"([^"]*)"',rl,t)
        # 2) global labels of rails become power symbols
        tmpl={}
        for s,e,blk in blocks(t,'symbol'):
            m=re.search(r'\(lib_id "power:(VCC|GND)"\)',blk)
            if m and m.group(1) not in tmpl: tmpl[m.group(1)]=blk
        new=[]; spans=[]
        for s,e,blk in blocks(t,'global_label'):
            name=re.match(r'\t\(global_label "([^"]*)"',blk).group(1)
            if name not in RAILS: continue
            x,y,a=[float(v) for v in re.search(r'\n\t\t\(at ([-0-9.]+) ([-0-9.]+) ([-0-9.]+)\)',blk).groups()]
            kind='GND' if name=='GND' else 'VCC'; assert kind in tmpl,(p,kind)
            r=ROT[kind][int(round(a))%360]
            c=tmpl[kind]
            lid=re.search(r'\n\t\t\(uuid "([^"]+)"\)',blk).group(1)
            c=re.sub(r'\(uuid "([^"]+)"\)',lambda m:'(uuid "%s")'%uuid.uuid5(uuid.UUID(lid),'rail '+m.group(1)),c)
            c=re.sub(r'\n\t\t\(at [-0-9.]+ [-0-9.]+ [-0-9.]+\)','\n\t\t(at %s %s %s)'%(num(x),num(y),num(r)),c,count=1)
            c=place_value(c,name,x,y,r)
            old=re.search(r'\(property "Reference" "(#PWR\d+)"',c).group(1); c=c.replace('"%s"'%old,'"#PWR0%d"'%nxt); nxt+=1
            spans.append((s,e)); new.append(c); stats['labels to power symbols']+=1
        for s,e in sorted(spans,reverse=True): t=t[:s]+t[e:]
        j=t.rindex('\n)')+1; t=t[:j]+''.join(new)+t[j:]
        if crlf[p]: t=t.replace('\n','\r\n')
        open(os.path.join(outdir,os.path.basename(p)),'wb').write(t.encode('utf-8'))
        print('  %-18s %s'%(os.path.basename(p),stats))
if __name__=='__main__': run(sys.argv[1],sys.argv[2:])

def add_power(t,kind,name,x,y,rot,seed,ref,stub=None):
    """Append a power symbol (copied from the sheet's first one of that kind) and optionally a wire stub to it."""
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id "power:%s"\)'%kind,t):
        s=m.start()+1; c=t[s:t.index('\n\t)\n',s)+4]; break
    c=re.sub(r'\(uuid "([^"]+)"\)',lambda m:'(uuid "%s")'%uuid.uuid5(uuid.UUID(m.group(1)),seed),c)
    c=re.sub(r'\n\t\t\(at [-0-9.]+ [-0-9.]+ [-0-9.]+\)','\n\t\t(at %s %s %s)'%(num(x),num(y),num(rot)),c,count=1)
    c=place_value(c,name,x,y,rot)
    old=re.search(r'\(property "Reference" "(#[A-Z_]+\d+)"',c).group(1); c=c.replace('"%s"'%old,'"%s"'%ref)
    if stub:
        w=re.search(r'\n\t\(wire\n(?:\t\t[^\n]*\n)*?\t\)\n',t).group(0)
        w=re.sub(r'\(xy [-0-9.]+ [-0-9.]+\) \(xy [-0-9.]+ [-0-9.]+\)','(xy %s %s) (xy %s %s)'%tuple(num(v) for v in stub),w)
        w=re.sub(r'\(uuid "([^"]+)"\)',lambda m:'(uuid "%s")'%uuid.uuid5(uuid.UUID(m.group(1)),seed+' wire'),w)
        c+=w[1:]
    j=t.rindex('\n)')+1; return t[:j]+c+t[j:]
