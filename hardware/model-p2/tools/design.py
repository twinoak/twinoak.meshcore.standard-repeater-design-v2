"""Design data model shared by the schematic and board generators."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
import symlib
NC='NC'
class Comp:
    def __init__(s,ref,lib_id,value,fp,pins,lcsc='',mpn='',dnp=False,block='',in_bom=True,fields=None,desc='',on_board=True):
        s.ref=ref; s.lib_id=lib_id; s.value=value; s.fp=fp; s.pins=pins; s.lcsc=lcsc; s.mpn=mpn; s.dnp=dnp; s.block=block
        s.in_bom=in_bom; s.fields=fields or {}; s.desc=desc; s.on_board=on_board; s.sym=None
class Design:
    def __init__(s,name,title,rev,extra_libs=None,comments=None):
        s.name=name; s.title=title; s.rev=rev; s.extra=extra_libs or {}; s.comps={}; s.order=[]; s.comments=comments or []
        s.block='' ; s.symcache={}
    def sym(s,lib_id):
        if lib_id not in s.symcache: s.symcache[lib_id]=symlib.get(lib_id,s.extra)
        return s.symcache[lib_id]
    def add(s,ref,lib_id,value,fp,nets,lcsc='',mpn='',dnp=False,block=None,rest=None,in_bom=True,fields=None,desc=''):
        """nets: {pin number or pin name: net}. rest: net for every pin not listed (use NC), or None to require all pins."""
        assert ref not in s.comps, ref
        sym=s.sym(lib_id); ps=symlib.pins(sym)
        nums={p['number'] for p in ps}
        pinmap={}
        for k,v in nets.items():
            k=str(k)
            if k in nums: pinmap[k]=v; continue
            hit=[p['number'] for p in ps if p['name']==k]
            assert hit, '%s: no pin %r in %s (have %s)'%(ref,k,lib_id,sorted({p["name"] for p in ps})[:60])
            for n in hit: pinmap[n]=v
        for p in ps:
            if p['number'] not in pinmap:
                assert rest is not None, '%s: pin %s (%s) of %s not assigned'%(ref,p['number'],p['name'],lib_id)
                pinmap[p['number']]=rest
        c=Comp(ref,lib_id,value,fp,pinmap,lcsc,mpn,dnp,s.block if block is None else block,in_bom,fields,desc)
        c.sym=sym; s.comps[ref]=c; s.order.append(ref); return c
    def nets(s):
        d={}
        for r in s.order:
            for p,n in s.comps[r].pins.items():
                if n!=NC: d.setdefault(n,[]).append((r,p))
        return d
    def check(s):
        """single-pin nets are suspicious"""
        return {n:v for n,v in s.nets().items() if len(v)<2}
# common footprints / parts
R0805='Resistor_SMD:R_0805_2012Metric'; C0805='Capacitor_SMD:C_0805_2012Metric'; C0603='Capacitor_SMD:C_0603_1608Metric'; R0603='Resistor_SMD:R_0603_1608Metric'
C1206='Capacitor_SMD:C_1206_3216Metric'; C1210='Capacitor_SMD:C_1210_3225Metric'; R1206='Resistor_SMD:R_1206_3216Metric'
RES={ # value: (fp, lcsc)
 '0R':(R0805,'C17477'),'470R':(R0805,'C17710'),'1k':(R0805,'C17513'),'2k':(R0805,'C17604'),'2k2':(R0805,'C17520'),'4k7':(R0805,'C17673'),
 '5k1':(R0805,'C27834'),'10k':(R0805,'C17414'),'100k':(R0805,'C149504'),'499k 1%':(R0805,'C17721'),'36k 1%':(R0805,'C4360'),
 '5k23 1%':(R0805,'C17739'),'30k1 1%':(R0805,'C21841'),
 '0R02 1%':(R1206,'C2903502'),'0R10 1%':(R1206,'C25334'),'0R05 1%':(R1206,'C2904224'),
 '100k/0603':(R0603,'C25803'),'10k/0603':(R0603,'C25804'),'4k7/0603':(R0603,'C23162'),'0R/0603':(R0603,'C21189'),'2k2/0603':(R0603,'C4190'),
}
CAP={
 '100n':(C0805,'C49678'),'1u':(C0805,'C28323'),'4u7':(C0805,'C1779'),'10u':(C0805,'C15850'),'22u':(C0805,'C45783'),
 '10u/1206':(C1206,'C13585'),'10u 50V':(C1210,'C138687'),'100u 6.3V':(C1210,'C49066'),
 '100n/0603':(C0603,'C14663'),'1u/0603':(C0603,'C15849'),'10n/0603':(C0603,'C57112'),'100p/0603':(C0603,'C14858'),'1n/0603':(C0603,'C1588'),
}
def R(d,ref,val,a,b,dnp=False,block=None):
    fp,l=RES[val]; return d.add(ref,'Device:R',val.split('/')[0]+(' DNP' if dnp else ''),fp,{'1':a,'2':b},lcsc=l,dnp=dnp,block=block)
def C(d,ref,val,a,b='GND',dnp=False,block=None):
    fp,l=CAP[val]; return d.add(ref,'Device:C',val.split('/')[0]+(' DNP' if dnp else ''),fp,{'1':a,'2':b},lcsc=l,dnp=dnp,block=block)
