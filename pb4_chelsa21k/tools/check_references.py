import re,sys
md=open(sys.argv[1]).read()
extra=open('/home/claude/kgs/build_hwpx.py').read() if len(sys.argv)>2 and sys.argv[2]=='main' else ''
text=md+extra
refs=[l for l in open(sys.argv[3] if len(sys.argv)>3 else '/home/claude/kgs/REFERENCES_KGS.txt').read().split('\n') if l.strip()]
def key(r):
    m=re.match(r"(.+?), (\d{4}[a-z]?),",r)
    auth,yr=m.group(1),m.group(2)
    if re.match('[가-힣一-鿿]',auth):
        names=auth.split('·')
        if len(names)==1: k=names[0]
        elif len(names)==2: k=names[0]+'와 '+names[1]
        else: k=names[0]+' 등'
        return k,yr,auth
    # english: split authors by ' and ' and ', '
    a=re.sub(r"\s+"," ",auth)
    parts=[p for p in re.split(r", (?=[A-Z][a-zà-ÿ\-]+(?:,|$| [A-Z]))| and ",a)]
    sur=[p.split(',')[0].strip() for p in re.split(r" and ",a)]
    # count authors: number of initials groups
    n=len(re.findall(r"[A-Z][A-Za-zà-ÿ\-' ]+?, (?:[A-Z]\.[ -]?)+",a)) or 1
    first=a.split(',')[0].strip()
    if 'NOAA' in first: return 'NOAA et al.',yr,auth
    if 'FAO' in first: return 'FAO-UNESCO',yr,auth
    if n==1: k=first
    elif n==2:
        second=a.split(' and ')[1].split(',')[0].strip(); k=first+' and '+second
    else: k=first+' et al.'
    return k,yr,auth
miss=[]
for r in refs:
    k,yr,auth=key(r)
    pat=re.escape(k)+r"(?:\(|, )(?:[0-9]{4}[a-z]?, )*"+re.escape(yr)
    if not re.search(pat,text): miss.append((k,yr))
print('REF NOT CITED:',miss)
# reverse
cites=set()
for m in re.finditer(r"([A-Z][A-Za-zöüéà\-]+(?: et al\.| and [A-Z][A-Za-zöüé\-]+)?|[가-힣]+(?: 등|와 [가-힣]+)?)(?:\(|, )((?:(?:1[89]|20)\d\d[a-z]?(?:, )?)+)",text):
    for y in re.findall(r"(?:1[89]|20)\d\d[a-z]?",m.group(2)): cites.add((m.group(1),y))
keys=set((key(r)[0],key(r)[1]) for r in refs)
for c in sorted(cites):
    if c not in keys: print('CITED NOT IN REFS?',c)
