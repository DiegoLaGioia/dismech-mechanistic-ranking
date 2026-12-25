"""Parse a slice of the DisMech disorder files into three JSON dumps.

Usage: python3 harness/rebuild_dump.py START STOP
       python3 harness/rebuild_dump.py merge
START and STOP slice the sorted file list. DISMECH_DIR overrides the input folder and
DM_DIR the output one.

Writes p_all_START.json (nodes, genes, category), p_gr_START.json (the same nodes with
their causal edges) and p_me_START.json (Mondo parents and HPO terms). ``merge`` joins the slices
in file order into all.json, graphs.json and meta.json, which bench.py reads.
"""

import glob, json, os, sys, time
import yaml
try: from yaml import CSafeLoader as L
except ImportError: from yaml import SafeLoader as L
import os
D=os.environ.get("DISMECH_DIR", "dismech/kb/disorders")
DM=os.environ.get("DM_DIR", "/tmp/dm")
if sys.argv[1]=="merge":
    for part,name in (("p_all","all"),("p_gr","graphs"),("p_me","meta")):
        ps=sorted(glob.glob(f"{DM}/{part}_*.json"),key=lambda p:int(p.rsplit("_",1)[1][:-5]))
        if not ps: sys.exit(f"no {part}_*.json in {DM}: parse the slices first")
        rows=[r for p in ps for r in json.load(open(p))]
        # overlapping slices would count a disease twice
        if len({r["disease"] for r in rows})!=len(rows): sys.exit(f"{part}: duplicate diseases, slices overlap")
        json.dump(rows,open(f"{DM}/{name}.json","w"))
        print(name,len(rows))
    sys.exit()
files=sorted(glob.glob(os.path.join(D,"*.yaml")))[int(sys.argv[1]):int(sys.argv[2])]
allo=[]; meta=[]; graphs=[]
t0=time.time()
for i,f in enumerate(files):
    try: d=yaml.load(open(f,encoding='utf-8'),Loader=L)
    except Exception: continue
    if not isinstance(d,dict): continue
    nodes={}; edges=[]
    for n in d.get("pathophysiology") or []:
        if not isinstance(n,dict): continue
        nm=n.get("name"); gos=[]
        for k in ("biological_processes","molecular_functions","cellular_components"):
            for e in n.get(k) or []:
                if isinstance(e,dict) and isinstance(e.get("term"),dict) and e["term"].get("id"):
                    gos.append({"id":e["term"]["id"],"label":e["term"].get("label"),
                                "modifier":e.get("modifier"),"mod":e.get("modifier"),"slot":k})
        nodes[nm]={"go":gos}
        for e in n.get("downstream") or []:
            if isinstance(e,dict) and e.get("target"):
                edges.append({"s":nm,"t":e["target"],"lt":e.get("causal_link_type")})
    genes=[]
    for g in d.get("genetic") or []:
        if isinstance(g,dict):
            gt=(g.get("gene_term") or {}).get("term") or {}
            genes.append({"symbol":g.get("name"),"id":gt.get("id")})
    ph=[]
    for p in (d.get("phenotypes") or []):
        if isinstance(p,dict):
            t=(p.get("phenotype_term") or {}).get("term") or {}
            if t.get("id"): ph.append(t["id"])
    nm_=d.get("name")
    allo.append({"disease":nm_,"nodes":nodes,"genes":genes,
                 "mondo":((d.get("disease_term") or {}).get("term") or {}).get("id"),
                 "category":d.get("category")})
    graphs.append({"disease":nm_,"nodes":nodes,"edges":edges,
                   "genes":[{"symbol":g["symbol"]} for g in genes]})
    meta.append({"disease":nm_,"mondo":((d.get("disease_term") or {}).get("term") or {}).get("id"),
                 "parents":d.get("parents") or [],"hpo":ph,"category":d.get("category")})
    if i%300==0: print(i,int(time.time()-t0),"s",flush=True)
json.dump(allo,open(f"{DM}/p_all_{sys.argv[1]}.json","w"))
json.dump(graphs,open(f"{DM}/p_gr_{sys.argv[1]}.json","w"))
json.dump(meta,open(f"{DM}/p_me_{sys.argv[1]}.json","w"))
print("DONE",len(allo),int(time.time()-t0),"s",flush=True)
