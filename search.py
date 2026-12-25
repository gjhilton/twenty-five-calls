"""The search behind Twenty-Five Calls.

Looks for true 720s of Plain Bob Minor with 23 bobs and 2 singles, and ranks
them by how late Queens (135246) arrives. It is a random search, so each run
length turns up a different set. The calling that was chosen is checked first.

    python3 search.py [seconds]     (default 30; the original ran for 420)
"""
import random,sys,time
def ap(r,pl):
    r=list(r);i=0
    while i<6:
        if i+1 in pl:i+=1
        else:r[i],r[i+1]=r[i+1],r[i];i+=2
    return tuple(r)
X=();P16=(1,6)
CALL={'p':(1,2),'b':(1,4),'s':(1,2,3,4)}
def lead(h):
    rows=[h]
    for k in range(11): rows.append(ap(rows[-1],X if k%2==0 else P16))
    return rows
R=(1,2,3,4,5,6)
from itertools import permutations
heads=[(1,)+p for p in permutations(range(2,7))]
E={h:lead(h)[-1] for h in heads}
S={h:{c:ap(E[h],CALL[c]) for c in CALL} for h in heads}
# a lead visited from h or backwards from its end E[h] is the same set of rows
key={h:min(h,E[h]) for h in heads}
assert len(set(key.values()))==60
def prove(calling):
    """Ring it through; return the 720 rows if it is true and comes home."""
    h=R;rows=[]
    for c in calling: rows+=lead(h);h=S[h][c]
    assert h==R and len(rows)==720==len(set(rows))
    return rows
def search(calls,singles,seed,limit=400000):
    rnd=random.Random(seed);n=0;path=[]
    used=set()
    def go(h,c,s):
        nonlocal n
        n+=1
        if n>limit:return None
        left=60-len(path)
        if c>calls or s>singles or c+left<calls:return False
        if left==0:return h==R and c==calls and s==singles
        if key[h] in used:return False
        used.add(key[h])
        o=['p','b','s'];w={'p':1.3,'b':1,'s':.35}
        o.sort(key=lambda x:-w[x]*rnd.random())
        for k in o:
            path.append(k)
            r=go(S[h][k],c+(k!='p'),s+(k=='s'))
            if r or r is None:return r
            path.pop()
        used.discard(key[h]);return False
    return ''.join(path) if go(R,0,0) else None

CHOSEN='ppppbpppbppppbpppbppppbppppbbsbpbbpbbppppbbpbbppbbpbbppbbpbs'
QUEENS=(1,3,5,2,4,6)
if __name__=='__main__':
    print('chosen: true, Queens at change',prove(CHOSEN).index(QUEENS))
    end=time.time()+float(sys.argv[1] if len(sys.argv)>1 else 30)
    seed=1000;found={}
    while time.time()<end:
        seed+=1
        f=search(25,2,seed,15000)
        if f: found[f]=prove(f).index(QUEENS)
    # with two singles they always fall 30 leads apart: each half uses up one parity
    apart={f.rindex('s')-f.index('s') for f in found}
    print(len(found),'found; leads between singles:',apart)
    for f,q in sorted(found.items(),key=lambda x:-x[1])[:8]: print(q,f)
