import sys; sys.path.insert(0,'/opt/kc/root/work/tools'); sys.path.insert(0,'/work/tools')
import sx
def load(path):
    n=sx.parse(open(path,encoding='utf-8').read())
    comps={}
    for c in sx.find(sx.first(n,'components'),'comp'):
        ref=sx.first(c,'ref')[1]
        d={'value':sx.first(c,'value')[1],'footprint':(sx.first(c,'footprint') or [0,''])[1]}
        f=sx.first(c,'fields')
        d['fields']={x[1][1]:(x[2] if len(x)>2 else '') for x in sx.find(f,'field')} if f else {}
        ls=sx.first(c,'libsource'); d['lib']=sx.first(ls,'lib')[1]+':'+sx.first(ls,'part')[1] if ls else ''
        pr={x[1][1]:(x[2][1] if len(x)>2 and isinstance(x[2],list) else '') for x in sx.find(c,'property')}
        d['props']=pr
        comps[ref]=d
    nets={}
    for net in sx.find(sx.first(n,'nets'),'net'):
        name=sx.first(net,'name')[1]
        nets[name]=[(sx.first(nd,'ref')[1],sx.first(nd,'pin')[1],(sx.first(nd,'pinfunction') or [0,''])[1]) for nd in sx.find(net,'node')]
    return comps,nets
if __name__=='__main__':
    comps,nets=load(sys.argv[1])
    for r in sorted(comps): print(r,comps[r]['value'],'|',comps[r]['footprint'],'|',comps[r]['lib'],'|',comps[r]['fields'].get('LCSC Part #',''))
    print()
    for name in sorted(nets):
        print(name,':',' '.join('%s.%s%s'%(r,p,('('+f+')') if f else '') for r,p,f in nets[name]))
