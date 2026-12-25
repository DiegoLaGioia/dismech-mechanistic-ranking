"""Parse disease -> set of literature references from the DisMech YAML.

Every EvidenceItem anywhere in a disorder file carries a `reference`. We collect
them per disease, keeping the reference string as-is (PMID:xxxx, doi:xxxx).

Usage: python3 extract_refs.py START STOP
START and STOP slice the sorted file list. DISMECH_DIR overrides the input
folder and DM_DIR the output one. Writes rSTART.json.
"""
import glob, json, os, sys, yaml
try:
    from yaml import CSafeLoader as L
except ImportError:
    from yaml import SafeLoader as L

import os
D = os.environ.get("DISMECH_DIR", "dismech/kb/disorders")
DM = os.environ.get("DM_DIR", "/tmp/dm")
files = sorted(glob.glob(os.path.join(D, "*.yaml")))[int(sys.argv[1]):int(sys.argv[2])]

def refs(o, out):
    """Add to the set ``out`` every ``reference`` string found at any depth of ``o``."""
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

json.dump(out, open(f"{DM}/r{sys.argv[1]}.json", "w"))
print("ok", len(out), "median refs",
      sorted(len(x["refs"]) for x in out)[len(out) // 2] if out else 0)
