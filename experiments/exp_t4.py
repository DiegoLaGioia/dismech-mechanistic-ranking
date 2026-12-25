"""T4 - rebuild the hard negative pool without pairs drawn from the positive-set diseases.

The transitive closure of the positive set is excluded, and every headline number is
re-reported on the repaired pool.

Defect being fixed (ADJUDICATION.md): the exclusion rule removed the exact
positive PAIRS only, so citrullinemia I x CPS1 was admitted as a negative while
citrullinemia I x OTC was a positive, and alpha x beta thalassemia appeared as a
top-ranked negative although it is on the positive list.

Repair: no candidate negative may have BOTH endpoints among the diseases that
appear anywhere in the matched positive set.
"""
import json, collections, math, random, numpy as np
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])

POSDIS = {a for a,b,_,_ in matched} | {b for a,b,_,_ in matched}
print(f"diseases appearing anywhere in the matched positive set: {len(POSDIS)}")

def ok2(a,b):
    """Apply ``ok`` and also refuse pairs with both diseases in the matched positive set."""
    return ok(a,b) and not (a in POSDIS and b in POSDIS)

def neg_hard_repaired(k=600, seed=13):
    """Draw the hard negatives as ``neg_hard`` does, with ``ok2`` as the filter."""
    rng = random.Random(seed); pool=[]
    for p,mem in parent_members.items():
        if 2 <= len(mem) <= 400: pool.append(sorted(mem))
    bycat=collections.defaultdict(list)
    for n in names:
        if cat[n]: bycat[cat[n]].append(n)
    for c,mem in bycat.items():
        if 2 <= len(mem) <= 400: pool.append(sorted(mem))
    out=set(); guard=0
    while len(out) < k and guard < 400000:
        guard+=1
        grp=pool[rng.randrange(len(pool))]
        if len(grp)<2: continue
        a,b=rng.sample(grp,2)
        if not ok2(a,b): continue
        if abs(len(dis_terms[a])-len(dis_terms[b]))>4: continue
        if not dis_terms[a] or not dis_terms[b]: continue
        out.add(tuple(sorted((a,b))))
    return sorted(out)

HARD_OLD = NEG["hard"]
HARD_NEW = neg_hard_repaired()
old=set(HARD_OLD); new=set(HARD_NEW)
dropped=[p for p in HARD_OLD if (p[0] in POSDIS and p[1] in POSDIS)]
print(f"old pool {len(old)}  new pool {len(new)}  shared {len(old&new)}")
print(f"pairs in the OLD pool with both endpoints in the positive set: {len(dropped)}")
for p in dropped[:12]: print("   dropped:", p)

W = walk([(A_dt,0.1),(A_dg,0.9)])
def s_walk(a,b):
    """Score a pair with the walk at gene weight 0.9, summed over both directions."""
    return float(W[idx[a],idx[b]] + W[idx[b],idx[a]])
def s_count(a,b):
    """Score a pair by the number of GO terms the two diseases share."""
    return len(dis_terms[a] & dis_terms[b])

pos_w=[s_walk(a,b) for a,b,_ in POSITIVES]; pos_c=[s_count(a,b) for a,b,_ in POSITIVES]
res={}
for tag,pool in (("old",HARD_OLD),("repaired",HARD_NEW)):
    nw_=[s_walk(a,b) for a,b in pool]; nc_=[s_count(a,b) for a,b in pool]
    aw, ac = auc(pos_w,nw_), auc(pos_c,nc_)
    d,lo,hi,p = delong(pos_c,nc_,pos_w,nw_)
    res[tag]=(aw,ac,d,lo,hi,p)
    print(f"\n[{tag} pool, n={len(pool)}]")
    print(f"  walk  AUC {aw:.3f}")
    print(f"  count AUC {ac:.3f}")
    print(f"  paired DeLong walk-count: {d:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  p={p:.4f}")

# top-50 overlap with the adjudicated sample A
rank_old=sorted(HARD_OLD,key=lambda p:-s_walk(*p))[:50]
rank_new=sorted(HARD_NEW,key=lambda p:-s_walk(*p))[:50]
print(f"\ntop-50 under the walk: old vs repaired share {len(set(rank_old)&set(rank_new))} pairs")
gone=[p for p in rank_old if p not in set(rank_new)]
print("out of the old top 50:", len(gone))
for p in gone[:10]: print("   ", p)
print("\nnew entrants in the repaired top 50:")
for p in [q for q in rank_new if q not in set(rank_old)][:10]: print("   ", p)
json.dump({k:list(v) for k,v in res.items()}, open(f'{DM}/t4.json','w'))
