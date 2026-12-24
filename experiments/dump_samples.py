"""Emit the three adjudicated samples as rows, with rank, for CSV assembly.

A is the top 50 hard negatives under the walk, C the top 50 under the shared-GO count, B is
50 drawn at random with seed 4242. Writes samples.json in DM_DIR.
"""
import json, random
import os
exec(open(os.environ.get('DM_DIR','/tmp/dm')+'/bench.py').read().split('if __name__')[0])
import numpy as np
W = walk([(A_dt,0.1),(A_dg,0.9)])
def s_walk(a,b):
    """Score a pair with the walk at gene weight 0.9, summed over both directions."""
    return float(W[idx[a],idx[b]]+W[idx[b],idx[a]])
def s_count(a,b):
    """Score a pair by the number of GO terms the two diseases share."""
    return len(dis_terms[a]&dis_terms[b])
rank_w = sorted(NEG["hard"], key=lambda p:-s_walk(*p))
pos_w = {p:i+1 for i,p in enumerate(rank_w)}
rank_c = sorted(NEG["hard"], key=lambda p:(-s_count(*p), p[0], p[1]))
pos_c = {p:i+1 for i,p in enumerate(rank_c)}
out={}
out["A"]=[{"rank":i+1,"a":a,"b":b,"walk":round(s_walk(a,b),8),"count":s_count(a,b)} for i,(a,b) in enumerate(rank_w[:50])]
out["C"]=[{"rank":i+1,"a":a,"b":b,"walk":round(s_walk(a,b),8),"count":s_count(a,b)} for i,(a,b) in enumerate(rank_c[:50])]
rng=random.Random(4242); samp=rng.sample(NEG["hard"],50)
out["B"]=[{"rank":pos_w[(a,b)],"a":a,"b":b,"walk":round(s_walk(a,b),8),"count":s_count(a,b)} for (a,b) in samp]
json.dump(out,open(os.environ.get('DM_DIR','/tmp/dm')+'/samples.json','w'),indent=1)
print("A",len(out["A"]),"B",len(out["B"]),"C",len(out["C"]))
print("\nB ordinato per rank (i 13 YES della markdown hanno rank 5,50,66,149,150,153,162,171,182,188,193,246,373):")
for r in sorted(out["B"], key=lambda x:x["rank"])[:16]:
    print(f"  rank {r['rank']:3d}  {r['a'][:42]:44} || {r['b'][:38]}")
