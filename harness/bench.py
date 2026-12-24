"""Reproducible benchmark harness.

Rebuilds the positive set, the three negative sets, every scoring method and the
paired DeLong test from the parsed DisMech dump. Fixed seeds throughout.

Run:  python3 bench.py
"""
import json, collections, math, re, random, difflib, sys
import numpy as np

import os
DM = os.environ.get("DM_DIR", "/tmp/dm")

# ---------------------------------------------------------------- load
D = json.load(open(f"{DM}/all.json"))
G = {d["disease"]: d for d in json.load(open(f"{DM}/graphs.json"))}
META = {}
for part in ("m0", "m900"):
    for r in json.load(open(f"{DM}/{part}.json")):
        META[r["disease"]] = r

names = [d["disease"] for d in D]
N = len(names)
idx = {n: i for i, n in enumerate(names)}

SYM = re.compile(r"\b[A-Z][A-Z0-9]{1,9}\b")
STOP = {"AND","OR","THE","OF","IN","TO","TYPE","DNA","RNA","ATP","GTP","CNS","I","II","III","IV","V"}
genes = {d["disease"]: {m for g in d["genes"]
                        for m in SYM.findall(g.get("symbol") or "") if m not in STOP}
         for d in D}

dis_terms = {}
go2dis = collections.defaultdict(set)
lab = {}
for d in D:
    t = {g["id"] for n in d["nodes"].values() for g in n["go"]}
    dis_terms[d["disease"]] = t
    for n in d["nodes"].values():
        for g in n["go"]:
            lab[g["id"]] = g["label"]
    for g in t:
        go2dis[g].add(d["disease"])
TERMS = sorted(go2dis)
tidx = {t: i for i, t in enumerate(TERMS)}
IC = {g: -math.log(len(s) / N) for g, s in go2dis.items()}

# term -> set of modifiers per disease, for the direction experiments
TM = {}
for d in D:
    m = collections.defaultdict(set)
    for n in d["nodes"].values():
        for g in n["go"]:
            m[g["id"]].add((g.get("modifier") or g.get("mod") or "").upper())
    TM[d["disease"]] = dict(m)

# ---------------------------------------------------------------- positives
exec(open(f"{DM}/pos.py").read())          # defines POS

low = {n.lower(): n for n in names}

# Explicit alias table. Written by hand after inspecting the DisMech name list.
# `None` means the disease is absent from DisMech and the pair is dropped.
ALIAS = {
    "x-linked adrenoleukodystrophy": "Adrenoleukodystrophy",
    "zellweger syndrome":            "Zellweger Spectrum Disorders",
    "refsum disease":                "Adult Refsum Disease",
    "ornithine transcarbamylase deficiency": "Ornithine Carbamoyltransferase Deficiency",
    "melas":                         "MELAS Syndrome",
    "osteogenesis imperfecta":       "Osteogenesis Imperfecta Type I",
    "long qt syndrome":              "Familial Long QT Syndrome",
    "limb-girdle muscular dystrophy": "Autosomal Recessive Limb-Girdle Muscular Dystrophy",
    "methylmalonic acidemia with homocystinuria":
        "MMACHC-related Methylmalonic Aciduria and Homocystinuria, cblC Type",
    "merrf": None,
    "variegate porphyria": None,
    "paroxysmal nocturnal hemoglobinuria": None,
    "griscelli syndrome": None,
}

def match(q):
    """Resolve a disease name to its DisMech entry, or None if it has none.

    Tries the alias table, then a case-insensitive match, then the closest name at
    similarity 0.88 or higher.
    """
    k = q.strip().lower()
    if k in ALIAS:
        v = ALIAS[k]
        return low.get(v.lower()) if v else None
    if k in low:
        return low[k]
    hit = difflib.get_close_matches(k, list(low), n=1, cutoff=0.88)
    return low[hit[0]] if hit else None

matched, contaminated_dis = [], set()
for a, b, why, tag in POS:
    A, B = match(a), match(b)
    if not A or not B or A == B:
        continue
    if genes[A] & genes[B]:                # different causative genes required
        continue
    matched.append((A, B, why, tag))
    if tag == "contaminated":
        contaminated_dis |= {A, B}

POSITIVES = [(a, b, why) for a, b, why, tag in matched
             if a not in contaminated_dis and b not in contaminated_dis]

# ---------------------------------------------------------------- negatives
def area_of(n):
    """Mondo parent classes of a disease, empty if unknown."""
    m = META.get(n, {})
    ps = [p for p in (m.get("parents") or [])]
    return ps

parent_members = collections.defaultdict(set)
for n in names:
    for p in area_of(n):
        parent_members[p].add(n)
cat = {n: (META.get(n, {}) or {}).get("category") for n in names}

posset = {frozenset((a, b)) for a, b, _ in POSITIVES}

def ok(a, b):
    """Tell whether a pair can be a negative.

    The diseases must differ, share no gene, not contain one another's name, and not form a
    held-out positive pair.
    """
    return (a != b and not (genes[a] & genes[b])
            and a.lower() not in b.lower() and b.lower() not in a.lower()
            and frozenset((a, b)) not in posset)

def neg_random(k=600, seed=11):
    """Draw ``k`` admissible negative pairs uniformly at random."""
    rng = random.Random(seed); out = set()
    while len(out) < k:
        a, b = rng.sample(names, 2)
        if ok(a, b):
            out.add((a, b))
    return sorted(out)

def neg_matched(k=600, seed=12):
    """Draw ``k`` negatives whose size matches the positives.

    The total GO-term count of a pair must be within 3 of that of some positive pair.
    """
    rng = random.Random(seed); out = set()
    sizes = [len(dis_terms[a]) + len(dis_terms[b]) for a, b, _ in POSITIVES]
    while len(out) < k:
        a, b = rng.sample(names, 2)
        if ok(a, b) and any(abs((len(dis_terms[a]) + len(dis_terms[b])) - s) <= 3 for s in sizes):
            out.add((a, b))
    return sorted(out)

def neg_hard(k=600, seed=13):
    """Draw up to ``k`` negatives that look alike in area and size.

    Same Mondo parent class or same DisMech category, no shared gene,
    GO-term counts within 4.
    """
    rng = random.Random(seed)
    pool = []
    for p, mem in parent_members.items():
        if 2 <= len(mem) <= 400:
            pool.append(sorted(mem))
    bycat = collections.defaultdict(list)
    for n in names:
        if cat[n]:
            bycat[cat[n]].append(n)
    for c, mem in bycat.items():
        if 2 <= len(mem) <= 400:
            pool.append(sorted(mem))
    out = set()
    guard = 0
    while len(out) < k and guard < 400000:
        guard += 1
        grp = pool[rng.randrange(len(pool))]
        if len(grp) < 2:
            continue
        a, b = rng.sample(grp, 2)
        if not ok(a, b):
            continue
        if abs(len(dis_terms[a]) - len(dis_terms[b])) > 4:
            continue
        if not dis_terms[a] or not dis_terms[b]:
            continue
        out.add(tuple(sorted((a, b))))
    return sorted(out)

NEG = {"random": neg_random(), "matched": neg_matched(), "hard": neg_hard()}

# ---------------------------------------------------------------- matrices
A_dt = np.zeros((N, len(TERMS)), dtype=np.float32)
for n in names:
    for t in dis_terms[n]:
        A_dt[idx[n], tidx[t]] = 1.0

allg = sorted({g for s in genes.values() for g in s})
gidx = {g: i for i, g in enumerate(allg)}
A_dg = np.zeros((N, len(allg)), dtype=np.float32)
for n in names:
    for g in genes[n]:
        A_dg[idx[n], gidx[g]] = 1.0

allh = sorted({h for n in names for h in (META.get(n, {}).get("hpo") or [])})
hidx = {h: i for i, h in enumerate(allh)}
A_dh = np.zeros((N, len(allh)), dtype=np.float32)
for n in names:
    for h in (META.get(n, {}).get("hpo") or []):
        A_dh[idx[n], hidx[h]] = 1.0

def nw(Am):
    """Disease-to-disease transition matrix of one step through a feature layer.

    Each step goes from a disease to one of its features, then to a disease carrying it. A
    disease without features gets a zero row.
    """
    Dr = np.maximum(Am.sum(1), 1); Dc = np.maximum(Am.sum(0), 1)
    return (Am / Dr[:, None]) @ ((Am / Dc[None, :]).T)

def walk(layers, steps=6, alpha=0.15):
    """Score every disease pair with a truncated random walk with restart over mixed layers.

    Args:
        layers: list of (matrix, weight); weights are renormalised to sum to 1.
        steps: Number of steps kept in the sum.
        alpha: Restart probability.

    Returns:
        An N x N matrix of scores, not symmetric in general.
    """
    tot = sum(w for _, w in layers)
    Pmix = np.zeros((N, N), dtype=np.float32)
    for M, w in layers:
        if w > 0:
            Pmix += (w / tot) * nw(M)
    Acc = np.zeros_like(Pmix); Pw = np.eye(N, dtype=np.float32)
    for s in range(steps):
        Pw = Pw @ Pmix
        Acc += alpha * ((1 - alpha) ** s) * Pw
    return Acc

# ---------------------------------------------------------------- AUC
def auc(pos, neg):
    """Mann-Whitney AUC of the positive over the negative scores; ties count one half."""
    p = np.asarray(pos, float); n = np.asarray(neg, float)
    allv = np.concatenate([p, n])
    r = _rank(allv)
    return (r[:len(p)].sum() - len(p) * (len(p) + 1) / 2) / (len(p) * len(n))

def _rank(v):
    """Ranks starting at 1, with ties sharing their mean rank."""
    o = np.argsort(v, kind="mergesort")
    r = np.empty(len(v), float); sv = v[o]
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and sv[j + 1] == sv[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return r

def delong(pos1, neg1, pos2, neg2):
    """Paired DeLong for two correlated ROC curves on the same samples.

    Returns:
        AUC of the second score minus the first, the bounds of its 95% interval and the
        two-sided p-value.
    """
    p1, n1 = np.asarray(pos1, float), np.asarray(neg1, float)
    p2, n2 = np.asarray(pos2, float), np.asarray(neg2, float)
    m, nn = len(p1), len(n1)
    def structural(p, n):
        V10 = np.array([( (n < x).sum() + 0.5 * (n == x).sum() ) / nn for x in p])
        V01 = np.array([( (p > y).sum() + 0.5 * (p == y).sum() ) / m for y in n])
        return V10, V01
    V10a, V01a = structural(p1, n1); V10b, V01b = structural(p2, n2)
    A, B = V10a.mean(), V10b.mean()
    S10 = np.cov(np.vstack([V10a, V10b]), ddof=1)
    S01 = np.cov(np.vstack([V01a, V01b]), ddof=1)
    S = S10 / m + S01 / nn
    var = S[0, 0] + S[1, 1] - 2 * S[0, 1]
    d = B - A
    se = math.sqrt(max(var, 1e-12))
    from math import erf
    z = d / se
    p = 2 * (1 - 0.5 * (1 + erf(abs(z) / math.sqrt(2))))
    return d, d - 1.96 * se, d + 1.96 * se, p

def evaluate(fn, sets=("random", "matched", "hard")):
    """Score the positives against each negative set with ``fn``.

    Returns:
        For each set name, the AUC, the positive scores and the negative scores.
    """
    out = {}
    pos = [fn(a, b) for a, b, _ in POSITIVES]
    for s in sets:
        out[s] = (auc(pos, [fn(a, b) for a, b in NEG[s]]), pos,
                  [fn(a, b) for a, b in NEG[s]])
    return out

if __name__ == "__main__":
    print(f"diseases {N}  terms {len(TERMS)}  genes {len(allg)}  hpo {len(allh)}")
    print(f"positives written {len(POS)}  matched {len(matched)}  held-out {len(POSITIVES)}")
    print(f"contaminated diseases excluded: {len(contaminated_dis)}")
    for k, v in NEG.items():
        print(f"neg[{k}] {len(v)}")
