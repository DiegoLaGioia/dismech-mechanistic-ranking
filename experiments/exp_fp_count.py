"""Comparative adjudication: top 50 hard negatives under the RAW SHARED-GO COUNT.

Turns precision-at-head from a property of one method into a comparison between
two, and answers the objection that the walk is rediscovering ontology
co-membership: the count is the purest possible ontology-co-membership score.
"""
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])
import numpy as np

W = walk([(A_dt, 0.1), (A_dg, 0.9)])
def s_walk(a, b):
    """Score a pair with the walk at gene weight 0.9, summed over both directions."""
    return float(W[idx[a], idx[b]] + W[idx[b], idx[a]])
def s_count(a, b):
    """Score a pair by the number of GO terms the two diseases share."""
    return len(dis_terms[a] & dis_terms[b])

# tie-break the count deterministically and *against* us: alphabetical, not by walk
rank_c = sorted(NEG["hard"], key=lambda p: (-s_count(*p), p[0], p[1]))
rank_w = sorted(NEG["hard"], key=lambda p: -s_walk(*p))

top_c, top_w = rank_c[:50], rank_w[:50]
ov = set(map(tuple, top_c)) & set(map(tuple, top_w))
print(f"overlap between the two top-50 lists: {len(ov)}")

cnt_vals = [s_count(*p) for p in rank_c]
print(f"count score at rank 50: {cnt_vals[49]}; number of pairs tied at that value: "
      f"{sum(1 for v in cnt_vals if v == cnt_vals[49])}")
print(f"pairs with count > 0: {sum(1 for v in cnt_vals if v > 0)}/600\n")

print("=== top 50 hard negatives by RAW SHARED-GO COUNT ===\n")
for i, (a, b) in enumerate(top_c, 1):
    sh = sorted(dis_terms[a] & dis_terms[b], key=lambda t: -IC[t])[:8]
    mark = "*" if (a, b) in ov else " "
    print(f"{i:2d}.{mark}[count {s_count(a,b)}, walk rank {rank_w.index((a,b))+1}] {a}  ||  {b}")
    print(f"     genes {','.join(sorted(genes[a])[:5])} || {','.join(sorted(genes[b])[:5])}")
    print(f"     shared GO: {'; '.join(lab[t] for t in sh) or '(none)'}")
