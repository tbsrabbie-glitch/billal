import re,sys
from refs import R,V
SRC='/root/.claude/uploads/2e8a4f68-14db-505b-bc66-d671e8ddea14/4677d463-VG_Weekly_Journal_Entries_Raw_Research.md'
raw=open(SRC).read(); T={}
for m in re.finditer(r'#### Verbatim Timestamped Transcript — `VG-JRNL-(\d+)`.*?```text\n(.*?)```',raw,re.S):
    toks=[];ts=None
    for l in m[2].split('\n'):
        if re.fullmatch(r'\d+:\d\d',l.strip()): ts=l.strip()
        else:
            for w in re.findall(r"[a-z0-9']+",re.sub(r'\[.*?\]','',l.lower()).replace('’',"'").replace('experiened','experienced')):
                if not toks or toks[-1][0]!=w: toks.append((w,ts))
    T[int(m[1])]=toks
assert len(T)==18
text=''.join(open(f'{c}.md').read() for c in 'abcde'); bad=[];nq=0
def q(m):
    global nq
    s,v=m[1],int(m[2]); ws=re.findall(r"[a-z0-9']+",s.lower().replace('’',"'")); ws=[w for i,w in enumerate(ws) if i==0 or ws[i-1]!=w]; W=[w for w,_ in T[v]]
    for i in range(len(W)-len(ws)+1):
        if W[i:i+len(ws)]==ws: nq+=1; return f'"{s}" (video {v}, {T[v][i][1]})'
    bad.append((v,s)); return m[0]
text=re.sub(r'"([^"\n]+)"\{v(\d+)\}',q,text)
order=[]
def c(m):
    if m[1] not in order: order.append(m[1])
    return f'\\[{order.index(m[1])+2}\\]'
text=re.sub(r'\[@(\w+)\]',c,text)
print('quotes ok',nq,'bad',bad,'unused refs',set(R)-set(order),'leftover',re.findall(r'\{v\d+\}|SKIP',text))
text+=f'\\[1\\] Vinh Giang, [VG Weekly Journal Entries]({V}), 18 videos, January to June 2024. Read from the transcripts in your research file.\n\n'
for i,k in enumerate(order,2): text+=f'\\[{i}\\] {R[k][0]}. [Open the source]({R[k][1]}).\n\n'
# column widths by content
L=text.split('\n')
for i,l in enumerate(L):
    if re.fullmatch(r'\|(-+\|)+',l):
        n=l.count('-|') ; rows=[]
        j=i-1; rows.append(L[j]); j=i+1
        while j<len(L) and L[j].startswith('|'): rows.append(L[j]); j+=1
        cells=[[x.strip() for x in r.strip('|').split('|')] for r in rows]
        if any(len(x)!=n for x in cells): print('ROW?',cells[0],[x for x in cells if len(x)!=n][:1])
        lw=[max(len(re.sub(r'[*_]','',u)) for x in cells for u in x[k].split() or ['']) for k in range(n)]
        need=[min(.4,(m+3.5)*.0135) for m in lw]
        w=[sum(len(x[k]) for x in cells)/len(cells)+max(len(x[k]) for x in cells)/3 for k in range(n)]; tot=sum(w); w=[x/tot for x in w]
        for _ in range(9):
            short=[k for k in range(n) if w[k]<need[k]+1e-9]; rest=1-sum(need[k] for k in short); rs=sum(w[k] for k in range(n) if k not in short)
            w=[need[k] if k in short else w[k]*rest/rs for k in range(n)]
        L[i]='|'+'|'.join('-'*max(3,round(x*100)) for x in w)+'|'
open('note.md','w').write('\n'.join(L)); print(len(text.split()),'words')
sys.exit(bool(bad))
