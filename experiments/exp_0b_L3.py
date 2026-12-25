"""0b — reusable layer diagnostics.  L3 — opposite-direction shared terms.

Diagnostic 1 (redundancy):  Spearman rho between a candidate layer's score and
the raw shared-GO count, on 50k random disease pairs.  High => the layer is a
smoothing of the disease x term matrix.

Diagnostic 2 (area proxy):  AUC of the layer alone at separating same-Mondo-area
pairs from different-area pairs, on random pairs.  High => the layer behaves like
HPO and will be punished by a benchmark whose positives are cross-area.

Neither touches the positive set.
"""
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])
import numpy as np, random, collections

rng = random.Random(99)

# ---------- 50k random pairs, shared once by both diagnostics
PAIRS = set()
while len(PAIRS) < 50000:
    a, b = rng.sample(range(N), 2)
    PAIRS.add((min(a, b), max(a, b)))
PAIRS = sorted(PAIRS)
ia = np.array([p[0] for p in PAIRS]); ib = np.array([p[1] for p in PAIRS])

cnt = np.array([len(dis_terms[names[x]] & dis_terms[names[y]]) for x, y in PAIRS], float)

# same-area label: share at least one Mondo parent that has >= 20 members
big = {p for p, m in parent_members.items() if len(m) >= 20}
par = [set(p for p in (META.get(n, {}).get("parents") or []) if p in big) for n in names]
same = np.array([1 if (par[x] & par[y]) else 0 for x, y in PAIRS])
print(f"random pairs {len(PAIRS)}   same-area {same.sum()} ({same.mean():.1%})")

def spearman(u, v):
    """Spearman correlation, with ties sharing their mean rank."""
    return float(np.corrcoef(_rank(np.asarray(u, float)), _rank(np.asarray(v, float)))[0, 1])

def auc_bin(score, label):
    """AUC of ``score`` at separating pairs with label 1 from the others."""
    r = _rank(np.asarray(score, float))
    p = label == 1; q = ~p
    np_, nq = p.sum(), q.sum()
    return float((r[p].sum() - np_ * (np_ + 1) / 2) / (np_ * nq))

def diagnose(nm, vals):
    """Print and return both diagnostics for one layer, scored on the shared random pairs.

    Returns:
        Spearman rho against the shared-GO count, and AUC on the same-area label.
    """
    rho = spearman(vals, cnt)
    ap  = auc_bin(vals, same)
    print(f"{nm:34} redundancy rho={rho:+.3f}   area-proxy AUC={ap:.3f}")
    return rho, ap

def mk(M):
    """Turn a walk matrix into a symmetric pair score, ``M[a, b] + M[b, a]``."""
    return lambda a, b: float(M[idx[a], idx[b]] + M[idx[b], idx[a]])

def vec(fn):
    """Score all the shared random pairs with ``fn``, in the order of ``PAIRS``."""
    return np.array([fn(names[x], names[y]) for x, y in PAIRS], float)

print("\n=== 0b diagnostics on existing layers ===")
diagnose("raw shared-GO count", cnt)
diagnose("walk: term layer",  vec(mk(walk([(A_dt, 1.0)]))))
diagnose("walk: gene layer",  vec(mk(walk([(A_dg, 1.0)]))))
diagnose("walk: HPO layer",   vec(mk(walk([(A_dh, 1.0)]))))
diagnose("shared HPO count",
         np.array([len(set(META.get(names[x], {}).get('hpo') or []) &
                       set(META.get(names[y], {}).get('hpo') or [])) for x, y in PAIRS], float))

# ---------------------------------------------------------------- L3
print("\n=== L3: direction-discordant shared terms ===")
def dirs(n, t):
    """Direction modifiers that disease ``n`` attaches to GO term ``t``, possibly none."""
    return TM[n].get(t, set())

def f_disc(a, b):
    """Count the shared terms where one disease says INCREASED and the other DECREASED."""
    s = 0
    for t in dis_terms[a] & dis_terms[b]:
        da, db = dirs(a, t), dirs(b, t)
        if (("INCREASED" in da and "DECREASED" in db) or
            ("DECREASED" in da and "INCREASED" in db)):
            s += 1
    return s

def f_disc_ic(a, b):
    """Like ``f_disc``, with each term weighted by its information content."""
    s = 0.0
    for t in dis_terms[a] & dis_terms[b]:
        da, db = dirs(a, t), dirs(b, t)
        if (("INCREASED" in da and "DECREASED" in db) or
            ("DECREASED" in da and "INCREASED" in db)):
            s += IC[t]
    return s

def f_conc(a, b):
    """Count the shared terms both diseases mark alike: INCREASED, DECREASED or ABNORMAL."""
    s = 0
    for t in dis_terms[a] & dis_terms[b]:
        da, db = dirs(a, t), dirs(b, t)
        if da & db & {"INCREASED", "DECREASED", "ABNORMAL"}:
            s += 1
    return s

for nm, fn in [("direction-DISCORDANT count", f_disc),
               ("direction-DISCORDANT, IC-weighted", f_disc_ic),
               ("direction-CONCORDANT count", f_conc)]:
    r = evaluate(fn)
    nz_p = sum(1 for a, b, _ in POSITIVES if fn(a, b) > 0)
    nz_n = sum(1 for a, b in NEG["hard"] if fn(a, b) > 0)
    print(f"{nm:36} random={r['random'][0]:.3f} hard={r['hard'][0]:.3f} "
          f"  nonzero: {nz_p}/{len(POSITIVES)} pos, {nz_n}/600 hard neg")

# does adding discordance to the winning walk help?
Wmix = walk([(A_dt, 0.1), (A_dg, 0.9)])
base = mk(Wmix)
r0 = evaluate(base, sets=("hard",))["hard"]
print(f"\nwalk mix w=0.9 alone: hard={r0[0]:.3f}")
for lam in (0.001, 0.005, 0.02):
    fn = lambda a, b, l=lam: base(a, b) + l * f_disc(a, b)
    r = evaluate(fn, sets=("hard",))["hard"]
    d, lo, hi, p = delong(r0[1], r0[2], r[1], r[2])
    print(f"  + {lam} * discordance : hard={r[0]:.3f}  delta={d:+.3f} p={p:.3f}")
