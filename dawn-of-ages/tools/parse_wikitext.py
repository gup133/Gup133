import sys,re,json
txt=open(sys.argv[1]).read()
sections=re.split(r'\n==\s*(.+?)\s*==\n',txt)
out=[]
for i in range(1,len(sections),2):
    title=re.sub(r"''","",sections[i]); body=sections[i+1]
    for tbl in re.findall(r'\{\|(.*?)\n\|\}',body,re.S):
        lines=tbl.split('\n')[1:]
        hdr=[];rows=[];cur=None
        def cells(l,pref):
            l=l[len(pref):]
            res=[]
            for c in l.split('||' if pref=='|' else '!!'):
                m=re.match(r'\s*colspan="(\d+)"\s*\|(.*)',c)
                res.append(m.group(2).strip() if m else c.strip())
            return res
        for l in lines:
            if l.startswith('!'): hdr+=cells(l,'!')
            elif l.startswith('|-'):
                if cur is not None: rows.append(cur)
                cur=[]
            elif l.startswith('|') and cur is not None: cur+=cells(l,'|')
        if cur: rows.append(cur)
        # header: expand "Required Attributes" colspan3
        h=[]
        for x in hdr:
            m=re.match(r'colspan="(\d+)"\s*\|(.*)',x.strip())
            if m:
                n=int(m.group(1)); nm=m.group(2).strip()
                h+=[nm] if 'Description' in nm else [f'{nm} {k+1}' for k in range(n)]
            else: h.append(x)
        out.append({'section':title,'header':h,'rows':rows})
json.dump(out,open(sys.argv[2],'w'),indent=1)
for t in out: print(t['section'],len(t['rows']),len(t['header']),t['header'])
