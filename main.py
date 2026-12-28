import sys,os
sys.setrecursionlimit(10000)
def solve_one(n,sets):
    full=(1<<n)-1
    # dedupe, drop empty
    sets=list({s for s in sets if s})
    union=0
    for s in sets: union|=s
    if union!=full: return -1
    # dominance: remove subset of another (keep maximal) - O(m^2) m~64 fine
    sets.sort(key=lambda s:-s.bit_count())
    keep=[]
    for s in sets:
        if any(s|k==k for k in keep): continue
        keep.append(s)
    sets=keep; m=len(sets)
    elem_sets=[[] for _ in range(n)]
    for i,s in enumerate(sets):
        x=s
        while x:
            b=x&-x; elem_sets[b.bit_length()-1].append(i); x^=b
    # conflict masks for packing LB: elements sharing a set
    conflict=[0]*n
    for s in sets:
        x=s
        while x:
            b=x&-x; conflict[b.bit_length()-1]|=s; x^=b
    maxsz=max(s.bit_count() for s in sets)
    # greedy UB (several tie variants via deterministic perturbations)
    def greedy(w):
        unc=full; cnt=0
        while unc:
            best=-1;bs=-1
            for i,s in enumerate(sets):
                g=(s&unc).bit_count()
                if g:
                    sc=g*1000+ ((i*w)%97)
                    if sc>bs: bs=sc;best=i
            unc&=~sets[best]; cnt+=1
        return cnt
    ub=min(greedy(w) for w in (0,13,29,47,71))
    # packing LB greedy multiple orders
    def packing(unc,order):
        cnt=0; avail=unc
        for e in order:
            if (avail>>e)&1:
                cnt+=1; avail&=~conflict[e]
        return cnt
    orders=[]
    base=sorted(range(n),key=lambda e:len(elem_sets[e]))
    orders.append(base); orders.append(base[::-1])
    orders.append(sorted(range(n),key=lambda e:conflict[e].bit_count()))
    lb=max(packing(full,o) for o in orders)
    lb=max(lb,-(-n//maxsz))
    if lb>=ub: return ub
    # order sets in elem lists by size desc
    for lst in elem_sets: lst.sort(key=lambda i:-sets[i].bit_count())
    failed={}
    # IDA* decision: can cover unc with k sets?
    def dfs(unc,k):
        if not unc: return True
        if k==0: return False
        pc=unc.bit_count()
        if pc>k*maxsz: return False
        if k==1:
            e=(unc&-unc).bit_length()-1
            return any(sets[i]&unc==unc for i in elem_sets[e])
        prev=failed.get(unc,-1)
        if prev>=k: return False
        # packing LB quick (base order)
        cnt=0; avail=unc
        for e in base:
            if (avail>>e)&1:
                cnt+=1
                if cnt>k: break
                avail&=~conflict[e]
        if cnt>k:
            if k>prev: failed[unc]=k
            return False
        # branch element: min covering sets (count sets intersecting unc containing e = all, since e uncovered any set containing e helps)
        best_e=-1; best_deg=10**9
        x=unc
        while x:
            b=x&-x; e=b.bit_length()-1; x^=b
            d=len(elem_sets[e])
            if d<best_deg:
                best_deg=d; best_e=e
        cands=elem_sets[best_e]
        for i in cands:
            if dfs(unc&~sets[i],k-1): return True
        if k>failed.get(unc,-1): failed[unc]=k
        return False
    for k in range(lb,ub):
        failed.clear()
        if dfs(full,k): return k
    return ub
def main():
    inp="/input"; out="/output"
    if len(sys.argv)>2: inp,out=sys.argv[1],sys.argv[2]
    os.makedirs(out,exist_ok=True)
    for fn in sorted(os.listdir(inp)):
        if not fn.endswith(".in"): continue
        data=list(map(int,open(os.path.join(inp,fn),"rb").read().split()))
        it=iter(data); t=next(it,0); ans=[]
        for _ in range(t):
            n=next(it); m=next(it); sets=[]
            for _ in range(m):
                k=next(it); s=0
                for _ in range(k): s|=1<<next(it)
                sets.append(s)
            ans.append(str(solve_one(n,sets)))
        open(os.path.join(out,fn[:-3]+".out"),"w").write("\n".join(ans)+"\n")
if __name__=="__main__": main()
