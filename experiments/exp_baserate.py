"""Base rate of unlabelled positives among hard negatives.

Top-50 precision is only interpretable against the rate in the pool. Draw 50 hard
negatives uniformly at random, print them in the same format for adjudication.
Also: cheap coverage check for the reference layer (L2), no walk needed.
"""
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])
import numpy as np, random, collections

W = walk([(A_dt, 0.1), (A_dg, 0.9)])
def sc(a, b):
    """Score a pair with the walk at gene weight 0.9, summed over both directions."""
    return float(W[idx[a], idx[b]] + W[idx[b], idx[a]])
rank = sorted(NEG["hard"], key=lambda p: -sc(*p))
pos_in_rank = {p: i for i, p in enumerate(rank)}

rng = random.Random(4242)
samp = rng.sample(NEG["hard"], 50)
print("=== 50 hard negatives drawn uniformly at random ===\n")
for i, (a, b) in enumerate(samp, 1):
    sh = sorted(dis_terms[a] & dis_terms[b], key=lambda t: -IC[t])[:6]
    print(f"{i:2d}. [rank {pos_in_rank[(a,b)]+1}/600] {a}  ||  {b}")
    print(f"    genes {','.join(sorted(genes[a])[:5])} || {','.join(sorted(genes[b])[:5])}")
    print(f"    shared GO: {'; '.join(lab[t] for t in sh) or '(none)'}")

# ---------------- L2 coverage, cheap
R = {d["disease"]: set(d["refs"]) for d in json.load(open(f"{DM}/r0.json"))}
R = {n: R.get(n, set()) for n in names}
cite = collections.Counter()
for n in names:
    cite.update(R[n])
for kmax in (0, 5):
    keep = set(cite) if kmax == 0 else {r for r, c in cite.items() if c <= kmax}
    sp = sum(1 for a, b, _ in POSITIVES if R[a] & R[b] & keep)
    sn = sum(1 for a, b in NEG["hard"] if R[a] & R[b] & keep)
    print(f"\nL2 coverage, hub cap {kmax or 'none'}: "
          f"{sp}/{len(POSITIVES)} positives and {sn}/600 hard negatives share >=1 reference")
