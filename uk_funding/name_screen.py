"""How many projects name one of the diseases on the site? A test of the screen planned in README.md (step 3).

Run from the repo root, after projects.py: python3 -I uk_funding/name_screen.py
Names come from the title words of the PubMed searches in expanded/ and pubmed/. Prints counts only.
"""
import csv,glob,json,re,sys,collections as C
from multiprocessing import Pool
sys.path[:0]=['expanded']
from diseases import D
from diseases_more import M
Q={r['disease']:r['title_query'] for r in csv.DictReader(open('pubmed/queries_2026-11-08.csv'))}
qs={}
for S in (D,M):
    for k,v in S.items(): qs[k]=str(v.get('q') if isinstance(v,dict) and 'q' in v else v)
qs.update({k:v for k,v in Q.items()})
words=set()
for k,q in qs.items():
    q=re.split(r'\bNOT\b',q)[0]
    for w in re.findall(r'"([^"\[\]]+)"\[ti|([A-Za-z\*\-]+)\[ti',q):
        w=(w[0] or w[1]).lower()
        if len(w)>=4: words.add(w)
norm=lambda t:' '.join(re.findall(r'[a-z0-9]+',t.lower()))
words={norm(w) if '*' not in w else norm(w)+'*' for w in words}
ex={w for w in words if not w.endswith('*')};pre=tuple({w[:-1] for w in words if w.endswith('*')})
mx=max(len(w.split()) for w in ex)
def hit(p):
    t=norm(p['title']+' '+p['abstract']+' '+p['technical']).split()
    for i in range(len(t)):
        g=''
        for j in range(mx):
            if i+j>=len(t):break
            g=(g+' '+t[i+j]).strip()
            if g in ex or g.rstrip('s') in ex or g.startswith(pre): return True
    return False
if __name__=='__main__':
    print(len(qs),'searches',len(words),'names; sample',sorted(words)[:25], 'no names for',[k for k,q in qs.items() if '[ti' not in q][:10])
    P=[json.loads(l) for l in open(sorted(glob.glob('uk_funding/cache/20*/projects.jsonl'))[-1])]
    with Pool() as o: h=o.map(hit,P,200)
    for nm,f in {'all':lambda p:1,'UKRI':lambda p:p['source']=='UKRI','NIHR':lambda p:p['source']=='NIHR'}.items():
        L=[p for p,x in zip(P,h) if x and f(p)]
        for t in(0,1e5):
            K=[p for p in L if p['gbp_2021_2025']>=t]
            print(nm,int(t),len(K),round(sum(p['gbp_2021_2025'] for p in K)/1e6),'M; in chunks of 150:',-(-len(K)//150),'; M tokens in',round(sum(len(p['title'])+min(len(p['abstract'] or p['technical']),2500) for p in K)/4.3e6,1),'; outside medical filter',sum(not p['med'] for p in K))
