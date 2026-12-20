"""Put the routes, the planes and the keep-outs into a board, fill the zones, save. Runs inside the KiCad root."""
import sys,os,json,gc
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pcbnew
gc.disable()
import routespec
MM=pcbnew.FromMM
def V(x,y): return pcbnew.VECTOR2I(MM(x),MM(y))
L={'F':pcbnew.F_Cu,'B':pcbnew.B_Cu,'I1':pcbnew.In1_Cu,'I2':pcbnew.In2_Cu}
def run(which,nz=False):
    spec=routespec.SPECS[which]()
    path='/work/p2/%s/%s'%(spec['dir'],spec['name'])
    src=path
    if nz:
        import shutil
        for e in ('.kicad_pcb','.kicad_pro'): shutil.copy(path+e,'/work/tmp/nz/'+spec['name']+e)
        path='/work/tmp/nz/'+spec['name']
    b=pcbnew.LoadBoard(path+'.kicad_pcb')
    tr=b.Tracks()
    for i in range(len(tr)-1,-1,-1): b.Remove(tr[i])
    zs=b.Zones()
    for i in range(len(zs)-1,-1,-1): b.Remove(zs[i])
    b.GetDesignSettings().m_CopperEdgeClearance=MM(0.5)
    def net(n):
        ni=b.FindNet(n); assert ni is not None,n
        return ni
    R=json.load(open(src+'.routes.json'))
    for t in R['tracks']:
        if abs(t['x1']-t['x2'])<1e-6 and abs(t['y1']-t['y2'])<1e-6: continue
        k=pcbnew.PCB_TRACK(b); k.SetStart(V(t['x1'],t['y1'])); k.SetEnd(V(t['x2'],t['y2'])); k.SetWidth(MM(t['w'])); k.SetLayer(L[t['layer']]); k.SetNet(net(t['net'])); b.Add(k)
    for v in R['vias']:
        k=pcbnew.PCB_VIA(b); k.SetViaType(pcbnew.VIATYPE_THROUGH); k.SetPosition(V(v['x'],v['y'])); k.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu)
        try: k.SetWidth(pcbnew.F_Cu,MM(v['d']))
        except TypeError: k.SetWidth(MM(v['d']))
        k.SetDrill(MM(v['drill'])); k.SetNet(net(v['net'])); b.Add(k)
    W,H=json.load(open(src+'.pads.json'))['size']
    def poly(z,rect):
        o=z.Outline(); o.NewOutline()
        if len(rect)==4 and not isinstance(rect[0],(list,tuple)):
            x0,y0,x1,y1=rect; rect=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
        for x,y in rect: o.Append(MM(x),MM(y))
    b.GetDesignSettings().m_MinResolvedSpokes=1
    if nz:
        pcbnew.SaveBoard(path+'.kicad_pcb',b); return
    for i,(netname,layer,rect,prio) in enumerate(spec.get('zones',[('GND','F',None,0),('GND','I1',None,0),('GND','I2',None,0),('GND','B',None,0)])):
        z=pcbnew.ZONE(b); z.SetLayer(L[layer]); z.SetNet(net(netname)); poly(z,rect or (0,0,W,H))
        z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.2)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.5)); z.SetAssignedPriority(prio)
        # an inner-layer region of a net without through-hole pads (VSYS) is an "island" until the first via is set:
        # keep it, so that the region is there to drop vias into
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER if (layer in ('I1','I2') and netname!='GND') else pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName('%s %s'%(netname,layer)); b.Add(z)
    for k in spec.get('keepouts',[]):
        if not k.get('pour',True): continue
        z=pcbnew.ZONE(b); z.SetIsRuleArea(True); ls=pcbnew.LSET()
        for l in k.get('pour_layers',['F','I1','I2','B'] if len(k.get('layers',(0,1)))==2 else ['F']): ls.AddLayer(L[l])
        z.SetLayerSet(ls); poly(z,k['rect'])
        z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetZoneName(k.get('name','keep-out')); b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(path+'.kicad_pcb',b)
    print('finished',which,len(R['tracks']),'tracks',len(R['vias']),'vias',b.Zones().size() if hasattr(b.Zones(),'size') else '','zones')
if __name__=='__main__': run(sys.argv[1],len(sys.argv)>2)
