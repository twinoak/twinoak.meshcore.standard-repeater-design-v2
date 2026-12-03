"""Minimal KiCad s-expression reader/writer. Quoted strings are Q (str subclass); bare atoms are plain str."""
class Q(str):
    pass
def parse(text):
    i=0; n=len(text); stack=[[]]
    while i<n:
        c=text[i]
        if c in ' \t\r\n': i+=1
        elif c=='(':
            l=[]; stack[-1].append(l); stack.append(l); i+=1
        elif c==')':
            stack.pop(); i+=1
        elif c=='"':
            j=i+1; buf=[]
            while text[j]!='"':
                if text[j]=='\\':
                    nx=text[j+1]
                    buf.append({'n':'\n','t':'\t','r':'\r'}.get(nx,nx)); j+=2
                else:
                    buf.append(text[j]); j+=1
            stack[-1].append(Q(''.join(buf))); i=j+1
        else:
            j=i
            while j<n and text[j] not in ' \t\r\n()': j+=1
            stack[-1].append(text[i:j]); i=j
    return stack[0][0]
def qs(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def dump(node,ind=0):
    if isinstance(node,Q): return qs(node)
    if not isinstance(node,list): return str(node)
    simple=all(not isinstance(x,list) for x in node)
    if simple or (len(node)<=4 and all((not isinstance(x,list)) or all(not isinstance(y,list) for y in x) for x in node) and sum(len(dump(x)) for x in node)<90):
        return '('+' '.join(dump(x) for x in node)+')'
    out=['('+dump(node[0])]
    k=1
    while k<len(node) and not isinstance(node[k],list):
        out[0]+=' '+dump(node[k]); k+=1
    for x in node[k:]:
        out.append('\t'*(ind+1)+dump(x,ind+1))
    return '\n'.join(out)+'\n'+'\t'*ind+')'
def find(node,name):
    return [x for x in node if isinstance(x,list) and x and x[0]==name]
def first(node,name,default=None):
    for x in node:
        if isinstance(x,list) and x and x[0]==name: return x
    return default
def prop(node,key):
    for p in find(node,'property'):
        if p[1]==key: return p
    return None
def pval(node,key,default=None):
    p=prop(node,key); return p[2] if p else default
