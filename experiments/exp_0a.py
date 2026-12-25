"""0a — gene-layer weight sweep to 1.0, gene-only ablation, baseline panel.

The question: is the winning method the integration of two relations, or is it
multi-hop gene-sharing structure with the term layer contributing nothing?
"""
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])
import numpy as np

print(f"positives {len(POSITIVES)}   negatives {{k: 600}}")

# ---------------- baselines
def f_count(a, b):
    """Score a pair by the number of GO terms the two diseases share."""
    return len(dis_terms[a] & dis_terms[b])
def f_ic(a, b):
    """Score a pair by the summed information content of its shared GO terms."""
    return sum(IC[t] for t in dis_terms[a] & dis_terms[b])
def f_jacc(a, b):
    """Jaccard index of the two GO-term sets, 0 when both are empty."""
    A, B = dis_terms[a], dis_terms[b]
    return len(A & B) / len(A | B) if (A | B) else 0.0

W_dt  = walk([(A_dt, 1.0)])
W_dg  = walk([(A_dg, 1.0)])
W_dh  = walk([(A_dh, 1.0)])

def mk(M):
    """Turn a walk matrix into a symmetric pair score, ``M[a, b] + M[b, a]``."""
    return lambda a, b: float(M[idx[a], idx[b]] + M[idx[b], idx[a]])

rows = [
    ("raw shared-GO count",        f_count),
    ("information content",        f_ic),
    ("Jaccard",                    f_jacc),
    ("walk: term layer only",      mk(W_dt)),
    ("walk: GENE layer only",      mk(W_dg)),
    ("walk: HPO layer only",       mk(W_dh)),
]

print(f"\n{'method':38} {'random':>8} {'matched':>8} {'hard':>8}")
store = {}
for nm, fn in rows:
    r = evaluate(fn)
    store[nm] = r
    print(f"{nm:38} {r['random'][0]:8.3f} {r['matched'][0]:8.3f} {r['hard'][0]:8.3f}")

# ---------------- the sweep, all the way to 1.0
print(f"\n{'gene weight':>12} {'random':>8} {'hard':>8}")
sweep = {}
for w in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0]:
    M = walk([(A_dt, 1.0 - w), (A_dg, w)])
    r = evaluate(mk(M), sets=("random", "hard"))
    sweep[w] = r
    print(f"{w:12.2f} {r['random'][0]:8.3f} {r['hard'][0]:8.3f}")

# ---------------- step-count sensitivity at the two informative weights
print(f"\n{'steps':>6}  {'w=0.7 hard':>11} {'w=1.0 hard':>11}")
for s in [2, 3, 4, 6, 8, 12]:
    a = evaluate(mk(walk([(A_dt, 0.3), (A_dg, 0.7)], steps=s)), sets=("hard",))["hard"][0]
    b = evaluate(mk(walk([(A_dg, 1.0)], steps=s)), sets=("hard",))["hard"][0]
    print(f"{s:6d}  {a:11.3f} {b:11.3f}")

# ---------------- DeLong, everything against the raw count
base = store["raw shared-GO count"]
print(f"\npaired DeLong on the hard set, vs raw shared-GO count")
cands = [("walk: term only", store["walk: term layer only"]),
         ("walk: gene only", store["walk: GENE layer only"]),
         ("information content", store["information content"])]
for w in (0.3, 0.7, 0.9, 1.0):
    cands.append((f"walk mix w={w}", sweep[w]))
for nm, r in cands:
    d, lo, hi, p = delong(base["hard"][1], base["hard"][2], r["hard"][1], r["hard"][2])
    print(f"  {nm:24} {d:+.3f}  [{lo:+.3f},{hi:+.3f}]  p={p:.4f}")
