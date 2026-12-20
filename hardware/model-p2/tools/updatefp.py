"""updatefp.py <board.kicad_pcb> REF [REF ...]: bring the named parts of an existing board up to the library's present
footprint and to the design, in place, and leave the rest of the board as it is. Runs inside the KiCad root (pcbnew).

What KiCad's "Update Footprints from Library" plus "Update PCB from Schematic" do, for a board that must not go through
the generator again: run_mkboard.py + finish.py build a board from nothing, with new identifiers for every item and in
another order, and drop whatever was drawn or moved in KiCad. Here the footprint on the board stays the object it is
(identifier, place in the file, position, rotation, side, designator, sheet path, text positions), and so does every
pad that the library still has (identifier, net, zone connection). Changed:
  - pads the library no longer has are taken off (a pad the board does not have yet is refused: it would need a net);
  - drawings (silkscreen, fabrication, courtyard) the library no longer has are taken off, new ones are put on;
  - description and keywords come from the library; value, fields and the fitted / in-BOM flags from p2_design.py.
    A new field "Function" is drawn on the fabrication layer where the value stood, and the value is hidden.
Zones are filled again, because holes may have gone. Loading and saving a board that pcbnew wrote leaves every other
line of the file as it was (checked on the rev C board, 20 Dec 2026)."""
import sys,os,gc
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew
gc.disable()
import p2_design,mkboard
def q(v): return int(round(v/1000.0))          # compare places to a micrometre
def bb(i):
    r=i.GetBoundingBox(); return (q(r.GetX()),q(r.GetY()),q(r.GetWidth()),q(r.GetHeight()))
def padkey(p):
    return (p.GetNumber(),q(p.GetPosition().x),q(p.GetPosition().y),int(p.GetAttribute()),q(p.GetDrillSize().x),q(p.GetDrillSize().y))+bb(p)[2:]
def gkey(g):
    if g.GetClass()=='PCB_SHAPE': return (g.GetClass(),g.GetLayer())+bb(g)+(int(g.GetShape()),q(g.GetWidth()),bool(g.IsSolidFill()))
    if hasattr(g,'GetText'): return (g.GetClass(),g.GetLayer(),g.GetText(),q(g.GetPosition().x),q(g.GetPosition().y))   # not the box: "${REFERENCE}" has another width on the board
    return (g.GetClass(),g.GetLayer())+bb(g)
def drawings(f):
    g=f.GraphicalItems(); return [g[i].Cast() for i in range(len(g))]     # the container's own iterator does not work in this pcbnew
def run(path,refs):
    d=p2_design.repeater(); b=pcbnew.LoadBoard(path)
    # read everything first and change afterwards, with every object kept until the board is saved
    work=[]
    for ref in refs:
        f=b.FindFootprintByReference(ref); assert f is not None,ref
        c=d.comps[ref]; lib,name=c.fp.split(':')
        assert str(f.GetFPID().GetLibItemName())==name,(ref,str(f.GetFPID().GetLibItemName()),name)
        new=pcbnew.FootprintLoad(mkboard.fp_path(lib),name); assert new is not None,(lib,name)
        pos=f.GetPosition(); back=f.GetLayer()==pcbnew.B_Cu
        new.SetPosition(pos)
        if back: new.Flip(pos,pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        new.SetOrientation(f.GetOrientation())
        assert len(f.Zones())==len(new.Zones()),(ref,'rule areas differ')
        work.append((ref,f,c,new,pos,back,list(f.Pads()),list(new.Pads()),drawings(f),drawings(new)))
    for (ref,f,c,new,pos,back,fpads,npads,fdraw,ndraw) in work:
        # pads
        have={padkey(p):p for p in fpads}; want=set(padkey(p) for p in npads)
        assert len(have)==len(fpads) and want<=set(have),(ref,'the library has pads the board does not have',sorted(want-set(have)))
        gone=[p for k,p in have.items() if k not in want]
        for p in gone:
            assert p.GetNumber()=='' and p.GetNetname()=='',(ref,p.GetNumber(),p.GetNetname())   # only pads without a number and a net go without a word
            f.Remove(p)
        # drawings
        haveg={}; wantg={}
        for g in fdraw: haveg.setdefault(gkey(g),[]).append(g)
        for g in ndraw: wantg.setdefault(gkey(g),[]).append(g)
        gg=0; ga=0
        for k,l in haveg.items():
            for g in l[len(wantg.get(k,[])):]: f.Remove(g); gg+=1
        for k,l in wantg.items():
            for g in l[len(haveg.get(k,[])):]:
                n=g.Duplicate(); f.Add(n); ga+=1
        f.SetLibDescription(new.GetLibDescription()); f.SetKeywords(new.GetKeywords())
        # the design's part
        f.SetValue(c.value)
        attrs=new.GetAttributes()|(f.GetAttributes()&pcbnew.FP_BOARD_ONLY)
        if c.dnp: attrs|=pcbnew.FP_DNP
        if not c.in_bom: attrs|=pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES
        was=f.GetAttributes(); f.SetAttributes(attrs)
        fields={}
        if c.lcsc: fields['LCSC Part #']=c.lcsc
        fields.update(c.fields)
        byname={fld.GetName():fld for fld in f.GetFields()}
        for k,v in fields.items():
            if k in byname: byname[k].SetText(v)
            else:
                fld=pcbnew.PCB_FIELD(f,pcbnew.FIELD_T_USER,k); fld.SetText(v); fld.SetVisible(False)
                fld.SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab); fld.SetPosition(pos); f.Add(fld)
                if k in mkboard.SHOWN_FOR_VALUE: mkboard.show_for_value(f,fld)      # drawn where the value stood
        print('  %s at (%.2f, %.2f) %g deg: %d pads taken off, %d left; drawings -%d +%d; flags %d -> %d (fitted: %s)'
              %(ref,pcbnew.ToMM(pos.x),pcbnew.ToMM(pos.y),f.GetOrientationDegrees(),len(gone),len(fpads)-len(gone),gg,ga,was,attrs,'no' if c.dnp else 'yes'))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(path,b)
if __name__=='__main__': run(sys.argv[1],sys.argv[2:])
