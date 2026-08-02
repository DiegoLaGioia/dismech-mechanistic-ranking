"""Parse disease -> set of literature references from the DisMech YAML.

Every EvidenceItem anywhere in a disorder file carries a `reference`. We collect
them per disease, keeping the reference string as-is (PMID:xxxx, doi:xxxx).
"""
import glob, json, os, sys, yaml
try:
    from yaml import CSafeLoader as L
except ImportError:
    from yaml import SafeLoader as L

D = "/sessions/sweet-trusting-edison/mnt/dismech-audit/dismech/kb/disorders"
files = sorted(glob.glob(os.path.join(D, "*.yaml")))[int(sys.argv[1]):int(sys.argv[2])]

def refs(o, out):
    if isinstance(o, dict):
        r = o.get("reference")
        if isinstance(r, str) and r.strip():
            out.add(r.strip())
        for v in o.values():
            refs(v, out)
    elif isinstance(o, list):
        for v in o:
            refs(v, out)

out = []
for f in files:
    try:
        d = yaml.load(open(f, encoding="utf-8"), Loader=L)
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    s = set()
    refs(d, s)
    out.append({"disease": d.get("name"), "refs": sorted(s)})

json.dump(out, open(f"/tmp/dm/r{sys.argv[1]}.json", "w"))
print("ok", len(out), "median refs",
      sorted(len(x["refs"]) for x in out)[len(out) // 2] if out else 0)
