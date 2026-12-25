"""Dump the top-scoring hard negatives for adjudication.

Council section 3, item 2: the fraction of top-ranked false positives that turn
out to be unlabelled positives is the only honest quantification of defect 7.1.

Prints the top 50 and writes them to fp50.json in DM_DIR.
"""
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])
import numpy as np

W = walk([(A_dt, 0.1), (A_dg, 0.9)])
def sc(a, b):
    """Score a pair with the walk at gene weight 0.9, summed over both directions."""
    return float(W[idx[a], idx[b]] + W[idx[b], idx[a]])

rank = sorted(NEG["hard"], key=lambda p: -sc(*p))
pos_scores = sorted((sc(a, b) for a, b, _ in POSITIVES), reverse=True)

out = []
for i, (a, b) in enumerate(rank[:50], 1):
    sh = sorted(dis_terms[a] & dis_terms[b], key=lambda t: -IC[t])[:8]
    out.append({
        "rank": i, "a": a, "b": b, "score": round(sc(a, b), 6),
        "genes_a": sorted(genes[a])[:6], "genes_b": sorted(genes[b])[:6],
        "shared_go": [lab[t] for t in sh],
        "nodes_a": list(G[a]["nodes"])[:6] if a in G else [],
        "nodes_b": list(G[b]["nodes"])[:6] if b in G else [],
    })
json.dump(out, open(f"{DM}/fp50.json", "w"), indent=1)

print(f"positive scores, high to low: {[round(x,4) for x in pos_scores]}")
print(f"\ntop 50 hard negatives by the winning score\n")
for r in out:
    print(f"{r['rank']:2d}. {r['a']}  ||  {r['b']}")
    print(f"    genes {','.join(r['genes_a'])} || {','.join(r['genes_b'])}")
    print(f"    shared GO: {'; '.join(r['shared_go']) or '(none)'}")
