"""L2 — disease x reference layer built from DisMech's own evidence.

Two diseases are adjacent when a curator cited the same paper to justify a
mechanism.  The council's leakage worry: famous pairs are co-cited because they
are famous.  Mitigation is the hub filter (drop any reference cited by more than
k diseases), and the result is reported at every k.
"""
import os
DM = os.environ.get("DM_DIR", "/tmp/dm")
exec(open(f"{DM}/bench.py").read().split('if __name__')[0])
import numpy as np, collections

R = {d["disease"]: set(d["refs"]) for d in json.load(open(f"{DM}/r0.json"))}
R = {n: R.get(n, set()) for n in names}

cite = collections.Counter()
for n in names:
    cite.update(R[n])
print(f"distinct references {len(cite)}   diseases with >=1 ref "
      f"{sum(1 for n in names if R[n])}/{N}")
print("references by number of citing diseases:",
      {k: sum(1 for v in cite.values() if v == k) for k in (1, 2, 3, 4, 5)},
      f"  >5: {sum(1 for v in cite.values() if v > 5)}")

def mk(M):
    """Turn a walk matrix into a symmetric pair score, ``M[a, b] + M[b, a]``."""
    return lambda a, b: float(M[idx[a], idx[b]] + M[idx[b], idx[a]])

def build(kmax):
    """Build the disease x reference matrix, dropping the references cited by too many diseases.

    Args:
        kmax: Highest number of citing diseases allowed per reference; 0 keeps them all.
    """
    keep = {r for r, c in cite.items() if c <= kmax} if kmax else set(cite)
    ridx = {r: i for i, r in enumerate(sorted(keep))}
    A = np.zeros((N, len(ridx)), dtype=np.float32)
    for n in names:
        for r in R[n] & keep:
            A[idx[n], ridx[r]] = 1.0
    return A

print(f"\n{'hub cap':>8} {'refs kept':>10} {'pairs sharing >=1':>18} {'AUC alone':>10} "
      f"{'mixed hard':>11} {'delta':>8} {'p':>7}")

Wbase = walk([(A_dt, 0.1), (A_dg, 0.9)])
r0 = evaluate(mk(Wbase), sets=("random", "hard"))
print(f"{'-- base':>8} {'':>10} {'':>18} {'':>10} {r0['hard'][0]:11.3f}")

for kmax in (0, 3, 5, 10, 25):
    A_dr = build(kmax)
    # direct co-citation count on the benchmark, and coverage
    sh_p = sum(1 for a, b, _ in POSITIVES if (A_dr[idx[a]] * A_dr[idx[b]]).sum() > 0)
    sh_n = sum(1 for a, b in NEG["hard"] if (A_dr[idx[a]] * A_dr[idx[b]]).sum() > 0)
    Wr = walk([(A_dr, 1.0)])
    alone = evaluate(mk(Wr), sets=("hard",))["hard"][0]
    best = None
    for w in (0.1, 0.2, 0.3, 0.5):
        M = walk([(A_dt, 0.1 * (1 - w)), (A_dg, 0.9 * (1 - w)), (A_dr, w)])
        r = evaluate(mk(M), sets=("hard",))["hard"]
        if best is None or r[0] > best[1]:
            best = (w, r[0], r)
    d, lo, hi, p = delong(r0["hard"][1], r0["hard"][2], best[2][1], best[2][2])
    tag = "none" if kmax == 0 else f"<={kmax}"
    print(f"{tag:>8} {A_dr.shape[1]:10d} {sh_p:>3}/{len(POSITIVES)} pos {sh_n:>3}/600 neg "
          f"{alone:10.3f} {best[1]:11.3f} {d:+8.3f} {p:7.4f}   (w={best[0]})")

# ---------------- 0b diagnostics on the new layer
import random
rng = random.Random(99)
P = set()
while len(P) < 20000:
    a, b = rng.sample(range(N), 2)
    P.add((min(a, b), max(a, b)))
P = sorted(P)
cnt = np.array([len(dis_terms[names[x]] & dis_terms[names[y]]) for x, y in P], float)
big = {p for p, m in parent_members.items() if len(m) >= 20}
par = [set(p for p in (META.get(n, {}).get("parents") or []) if p in big) for n in names]
same = np.array([1 if (par[x] & par[y]) else 0 for x, y in P])
Wr = walk([(build(5), 1.0)])
v = np.array([Wr[x, y] + Wr[y, x] for x, y in P], float)
rho = float(np.corrcoef(_rank(v), _rank(cnt))[0, 1])
r = _rank(v); p_ = same == 1
ap = float((r[p_].sum() - p_.sum() * (p_.sum() + 1) / 2) / (p_.sum() * (~p_).sum()))
print(f"\n0b on walk: reference layer (cap 5)   redundancy rho={rho:+.3f}   area-proxy AUC={ap:.3f}")
