"""Analiza un feature model FeatureIDE con BDD: conteo, dead, false-optional, core; valida configuraciones."""
import sys, json, xml.etree.ElementTree as ET
from dd.autoref import BDD
def load(path):
    root=ET.parse(path).getroot(); st=root.find('struct')[0]
    P,K,Mn,A,O={},{},{},{},[]
    def walk(e,p=None):
        n=e.get('name');O.append(n);P[n]=p;K[n]=e.tag;Mn[n]=e.get('mandatory')=='true';A[n]=e.get('abstract')=='true'
        for c in e:
            if c.tag in('feature','and','or','alt'):walk(c,n)
    walk(st)
    rules=[r for r in root.find('constraints')]
    rules=[[c for c in r if c.tag!='description'][0] for r in rules]
    return O,P,K,Mn,A,rules
def build(path, with_ctc=True):
    O,P,K,Mn,A,rules=load(path); b=BDD(); b.declare(*O); v={n:b.var(n) for n in O}
    ch={n:[c for c in O if P[c]==n] for n in O}
    f=v[O[0]]
    for n in O:
        if P[n]: f&= b.apply('->',v[n],v[P[n]])
        if ch[n]:
            if K[n]=='and':
                for c in ch[n]:
                    if Mn[c]: f&= b.apply('->',v[n],v[c])
            elif K[n]=='or':
                d=b.false
                for c in ch[n]: d|=v[c]
                f&= b.apply('->',v[n],d)
            elif K[n]=='alt':
                d=b.false
                for c in ch[n]: d|=v[c]
                f&= b.apply('->',v[n],d)
                for i,a in enumerate(ch[n]):
                    for c in ch[n][i+1:]: f&= ~(v[a]&v[c])
    def ev(x):
        t=x.tag
        if t=='var': return v[x.text]
        if t=='not': return ~ev(x[0])
        if t=='conj':
            r=b.true
            for c in x: r&=ev(c)
            return r
        if t=='disj':
            r=b.false
            for c in x: r|=ev(c)
            return r
        if t=='imp': return b.apply('->',ev(x[0]),ev(x[1]))
        if t=='eq': return b.apply('<->',ev(x[0]),ev(x[1]))
    if with_ctc:
        for r in rules: f&=ev(r)
    return b,f,v,(O,P,K,Mn,A,rules,ch)
def analyze(path):
    b,f,v,(O,P,K,Mn,A,rules,ch)=build(path)
    _,f0,_,_=build(path,False)
    n=len(O); cnt=f.count(nvars=n); cnt0=f0.count(nvars=n)
    dead=[x for x in O if (f & v[x])==b.false]
    core=[x for x in O if (f & ~v[x])==b.false]
    fo=[x for x in core if P[x] and not Mn[x] and K[P[x]]=='and']
    leaves=[x for x in O if not ch[x]]
    return dict(features=n,concretas=len([x for x in O if not A[x]]),abstractas=len([x for x in O if A[x]]),
        hojas=len(leaves),reglas=len(rules),validas=cnt,validas_sin_ctc=cnt0,void=(f==b.false),dead=dead,core=core,false_optional=fo)
def check(path, selected):
    b,f,v,(O,P,K,Mn,A,rules,ch)=build(path)
    full=set(selected)
    for s in selected:
        p=P[s]
        while p: full.add(p); p=P[p]
    full.add(O[0])
    asg={x:(x in full) for x in O}
    ok = b.let(asg,f)==b.true
    # cuales reglas viola
    viol=[]
    _,f0,_,_=build(path,False)
    tree_ok = b.let(asg,f0)==b.true if False else None
    return ok, full, O, A
def violated(path, selected):
    O,P,K,Mn,A,rules=load(path)
    full=set(selected)
    for s in selected:
        p=P[s]
        while p: full.add(p); p=P[p]
    def ev(x):
        t=x.tag
        if t=='var': return x.text in full
        if t=='not': return not ev(x[0])
        if t=='conj': return all(ev(c) for c in x)
        if t=='disj': return any(ev(c) for c in x)
        if t=='imp': return (not ev(x[0])) or ev(x[1])
        if t=='eq': return ev(x[0])==ev(x[1])
    return [f'C{i+1}' for i,r in enumerate(rules) if not ev(r)]
def write_config(path, name, selected, outdir):
    ok, full, O, A = check(path, selected)
    lines=['<?xml version="1.0" encoding="UTF-8" standalone="no"?>','<configuration>']
    for n in O:
        lines.append(f'\t<feature {"automatic" if A[n] else "manual"}="{"selected" if n in full else "unselected"}" name="{n}"/>')
    lines.append('</configuration>')
    open(f'{outdir}/{name}.xml','w').write('\n'.join(lines)+'\n')
    open(f'{outdir}/{name}.config','w').write('\n'.join(n for n in O if n in full and not A[n])+'\n')
    return ok, violated(path, selected)
if __name__=='__main__':
    print(json.dumps(analyze(sys.argv[1]),indent=1,ensure_ascii=False))
