#!/usr/bin/env python3
"""Uniformly sample the approved balanced and proportional JQL pools.

With [candidate.selection.main], the selection is cut in two sets, marked in the column
release_set. "main" holds main.first_pool_per_language + main.second_pool_per_language rows per
language, allocated by the same two-pool rules as if only they were drawn; "extra" holds the
rest of the selection. Main rows are a prefix of each (family, variant) group's uniform random
sample, so they are themselves a uniform random sample of that group.
"""
from __future__ import annotations
import argparse,hashlib,json,os,random,re,sqlite3,sys,tempfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from langid32.common.settings import load_config

def sha256(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(8*1024*1024),b""): h.update(b)
 return h.hexdigest()
def seed_for(seed,*parts):
 return int.from_bytes(hashlib.sha256("\0".join((seed,*map(str,parts))).encode()).digest()[:4],"big")
def allocate_equal(caps,total):
 if total<0 or total>sum(caps.values()): raise ValueError(f"cannot allocate {total} from {sum(caps.values())}")
 out={k:0 for k in caps}; active=sorted((k for k,v in caps.items() if v),key=str); left=total
 while left and active:
  base,extra=divmod(left,len(active))
  if base==0:
   for k in active[:left]: out[k]+=1
   left=0; break
  exhausted=[k for k in active if caps[k]-out[k]<=base]
  if exhausted:
   for k in exhausted:
    n=caps[k]-out[k]; out[k]+=n; left-=n; active.remove(k)
  else:
   for i,k in enumerate(active): out[k]+=base+(i<extra)
   left=0
 if left: raise ValueError("equal allocation underfilled")
 return out
def allocate_proportional(caps,total):
 available=sum(caps.values())
 if total<0 or total>available: raise ValueError(f"cannot allocate {total} from remaining candidates {available}")
 if not available: return {k:0 for k in caps}
 out={k:total*v//available for k,v in caps.items()}; rem={k:total*v%available for k,v in caps.items()}
 for k in sorted(caps,key=lambda x:(-rem[x],str(x)))[:total-sum(out.values())]: out[k]+=1
 return out
def allocate_language(counts,first_n,second_n):
 family_caps=Counter()
 for (fam,var),n in counts.items(): family_caps[fam]+=n
 family_first=allocate_equal(dict(family_caps),first_n); first={}
 for fam,n in family_first.items():
  caps={var:count for (f,var),count in counts.items() if f==fam}
  for var,amount in allocate_equal(caps,n).items(): first[(fam,var)]=amount
 remaining={k:counts[k]-first.get(k,0) for k in counts}
 return first,allocate_proportional(remaining,second_n)

def run_selection(input_path,output_dir,config,source_run_id="",config_path=None):
 try: import pyarrow as pa; import pyarrow.parquet as pq
 except ImportError as e: raise SystemExit("Install pyarrow") from e
 cfg=config["candidate"]["selection"]
 if not cfg.get("enabled") or config["candidate"].get("final_selection_status")!="approved_two_pool_random_selection": raise SystemExit("Selection policy is not explicitly approved and enabled")
 first_n=int(cfg["first_pool_per_language"]); second_n=int(cfg["second_pool_per_language"])
 if first_n<=0 or second_n<=0: raise SystemExit("Both pools must have positive targets")
 family_col=cfg["family_column"]; variant_col=cfg["variant_column"]; seed=str(cfg["seed"])
 languages=list(map(str,config["project"]["languages"])); allowed=set(languages)
 if len(allowed)!=len(languages) or any(not re.fullmatch(r"[a-z]{2}",x) for x in languages): raise SystemExit("Languages must be unique two-letter labels")
 input_path=Path(input_path); output_dir=Path(output_dir)
 if not input_path.is_file(): raise SystemExit(f"Missing input: {input_path}")
 pf=pq.ParquetFile(input_path); names=set(pf.schema_arrow.names)
 required={"id","lang","sentence",family_col,variant_col}
 if required-names: raise SystemExit(f"Input missing columns: {sorted(required-names)}")
 output_dir.mkdir(parents=True,exist_ok=True)
 if any(output_dir.iterdir()): raise SystemExit(f"Output directory must be empty: {output_dir}")
 counts={lang:Counter() for lang in languages}; total_rows=0
 fd,dbpath=tempfile.mkstemp(prefix=".ids-",suffix=".sqlite",dir=output_dir); os.close(fd)
 try:
  with sqlite3.connect(dbpath) as db:
   db.execute("CREATE TABLE ids (id TEXT PRIMARY KEY)")
   for b in pf.iter_batches(columns=["id","lang",family_col,variant_col],batch_size=100000):
    ids,langs,fams,vars_=[b.column(i).to_pylist() for i in range(4)]
    try: db.executemany("INSERT INTO ids VALUES (?)",((str(x),) for x in ids))
    except sqlite3.IntegrityError as e: raise SystemExit("Input has duplicate or empty IDs") from e
    for rid,lang,fam,var in zip(ids,langs,fams,vars_):
     if rid is None or not str(rid).strip(): raise SystemExit("Input has an empty ID")
     if lang not in allowed: raise SystemExit(f"Unexpected language: {lang!r}")
     if fam is None or var is None or not str(fam).strip() or not str(var).strip(): raise SystemExit("Input has null/empty source family/category")
     counts[str(lang)][(str(fam),str(var))]+=1; total_rows+=1
 finally: Path(dbpath).unlink(missing_ok=True)
 allocations={}
 for lang in languages:
  if not counts[lang]: raise SystemExit(f"No candidates for {lang}")
  try: allocations[lang]=allocate_language(counts[lang],first_n,second_n)
  except ValueError as e: raise SystemExit(f"{lang}: cannot fill both pools: {e}") from e
 # Main set (optional): the same two-pool allocation at the main sizes, taken inside the selection.
 main_cfg=cfg.get("main",{}); main_alloc={}
 if main_cfg:
  main_first=int(main_cfg["first_pool_per_language"]); main_second=int(main_cfg["second_pool_per_language"])
  if not (0<main_first<=first_n and 0<main_second<=second_n): raise SystemExit("main pools must be positive and within the selection pools")
  for lang,(first,second) in allocations.items():
   mf,ms=allocate_language(counts[lang],main_first,main_second)
   for key in counts[lang]:
    if mf.get(key,0)+ms.get(key,0)>first.get(key,0)+second.get(key,0): raise SystemExit(f"{lang}: main set needs more rows than selected for {key}")
   main_alloc[lang]=(mf,ms)
 targets={}; reservoirs={}; seen=Counter(); rngs={}
 for lang,(first,second) in allocations.items():
  for key in counts[lang]:
   n=first.get(key,0)+second.get(key,0)
   if n:
    k=(lang,*key); targets[k]=n; reservoirs[k]=[]; rngs[k]=random.Random(seed_for(seed,lang,*key,"reservoir"))
 offset=0
 for b in pf.iter_batches(columns=["lang",family_col,variant_col],batch_size=100000):
  langs,fams,vars_=[b.column(i).to_pylist() for i in range(3)]
  for i,(lang,fam,var) in enumerate(zip(langs,fams,vars_)):
   k=(str(lang),str(fam),str(var)); n=targets.get(k,0)
   if n:
    seen[k]+=1; r=reservoirs[k]; idx=offset+i
    if len(r)<n: r.append(idx)
    else:
     j=rngs[k].randrange(seen[k])
     if j<n: r[j]=idx
  offset+=b.num_rows
 if offset!=total_rows: raise SystemExit("Parquet row count changed between passes")
 chosen={}
 for lang,(first,second) in allocations.items():
  for (target_lang,fam,var),n in targets.items():
   if target_lang!=lang or not n: continue
   k=(lang,fam,var); indexes=reservoirs[k]
   if len(indexes)!=n: raise SystemExit(f"Reservoir underfilled: {k}")
   random.Random(seed_for(seed,lang,fam,var,"pool-split")).shuffle(indexes)
   if main_alloc:
    mf,ms=main_alloc[lang]; a=mf.get((fam,var),0); b=a+ms.get((fam,var),0)
    for idx in indexes[:a]: chosen[idx]=(lang,"first_balanced",fam,var,"main")
    for idx in indexes[a:b]: chosen[idx]=(lang,"second_proportional",fam,var,"main")
    for idx in indexes[b:]: chosen[idx]=(lang,"extra",fam,var,"extra")
   else:
    cut=first.get((fam,var),0)
    for idx in indexes[:cut]: chosen[idx]=(lang,"first_balanced",fam,var,"main")
    for idx in indexes[cut:]: chosen[idx]=(lang,"second_proportional",fam,var,"main")
 # Third pool (optional): extra rows for some languages, drawn uniformly from candidates the
 # two pools left unused. The two pools above are unchanged by it; prepare-training keeps
 # these rows for training only, so validation and test stay frozen.
 extra_cfg=cfg.get("train_extra",{}); extra_n={str(k):int(v) for k,v in extra_cfg.get("languages",{}).items()}
 if set(extra_n)-allowed: raise SystemExit(f"train_extra names unknown languages: {sorted(set(extra_n)-allowed)}")
 extra_rows=Counter(); extra_short={}
 if extra_n:
  unused={lang:[] for lang in extra_n}; offset=0
  for b in pf.iter_batches(columns=["lang",family_col,variant_col],batch_size=100000):
   langs,fams,vars_=[b.column(i).to_pylist() for i in range(3)]
   for i,(lang,fam,var) in enumerate(zip(langs,fams,vars_)):
    if lang in unused and offset+i not in chosen: unused[lang].append((offset+i,str(fam),str(var)))
   offset+=b.num_rows
  for lang,n in extra_n.items():
   if n<=0: raise SystemExit(f"{lang}: train_extra must be positive")
   if len(unused[lang])<n and extra_cfg.get("allow_short"): extra_short[lang]={"wanted":n,"found":len(unused[lang])}; n=len(unused[lang])
   if len(unused[lang])<n: raise SystemExit(f"{lang}: train_extra wants {n} rows, {len(unused[lang])} unused")
   for idx,fam,var in random.Random(seed_for(str(extra_cfg.get("seed",seed)),lang,"train-extra")).sample(unused[lang],n):
    chosen[idx]=(lang,"third_train_extra",fam,var,"extra" if main_alloc else "main"); extra_rows[lang]+=1
 writers={}; written=Counter(); offset=0
 try:
  for b in pf.iter_batches(batch_size=32768):
   by_lang={}
   for i in range(b.num_rows):
    meta=chosen.get(offset+i)
    if meta: by_lang.setdefault(meta[0],[]).append((i,meta))
   for lang,items in by_lang.items():
    table=pa.Table.from_batches([b.take(pa.array([x[0] for x in items],type=pa.int64()))])
    for name,vals in [("selection_pool",[x[1][1] for x in items]),("selection_family",[x[1][2] for x in items]),("selection_variant",[x[1][3] for x in items]),("release_set",[x[1][4] for x in items])]: table=table.append_column(name,pa.array(vals))
    path=output_dir/f"{lang}.parquet"
    if lang not in writers: writers[lang]=pq.ParquetWriter(path,table.schema,compression="zstd")
    writers[lang].write_table(table)
    for _,meta in items: written[(lang,meta[1],meta[2],meta[3])]+=1
   offset+=b.num_rows
 finally:
  for w in writers.values(): w.close()
 expected=len(languages)*(first_n+second_n)+sum(extra_rows.values())
 if len(chosen)!=expected or sum(written.values())!=expected: raise SystemExit("Selected/output row count mismatch")
 details={}; sets=Counter((meta[0],meta[4]) for meta in chosen.values())
 for lang,(first,second) in allocations.items():
  f1=Counter(); f2=Counter(); variants=[]
  for (fam,var),n in sorted(counts[lang].items()):
   a=first.get((fam,var),0); z=second.get((fam,var),0); f1[fam]+=a; f2[fam]+=z
   variants.append({"family":fam,"variant":var,"candidates":n,"first_pool":a,"remaining_after_first":n-a,"second_pool":z})
  path=output_dir/f"{lang}.parquet"
  if pq.ParquetFile(path).metadata.num_rows!=first_n+second_n+extra_rows[lang]: raise SystemExit(f"{lang}: Parquet row count mismatch")
  details[lang]={"candidate_rows":sum(counts[lang].values()),"first_pool_rows":sum(first.values()),"second_pool_rows":sum(second.values()),"train_extra_rows":extra_rows[lang],"selected_rows":sum(first.values())+sum(second.values())+extra_rows[lang],"main_rows":sets[(lang,"main")],"extra_rows":sets[(lang,"extra")],"families":[{"family":f,"first_pool":f1[f],"second_pool":f2[f]} for f in sorted(f1)],"variants":variants,"file":path.name,"file_sha256":sha256(path)}
 manifest={"schema_version":1,"source_scoring_run_id":source_run_id,"input_file":input_path.name,"input_sha256":sha256(input_path),"input_rows":total_rows,"languages":details,"selection":{"first_pool_per_language":first_n,"second_pool_per_language":second_n,"total_per_language":first_n+second_n,"family_column":family_col,"variant_column":variant_col,"first_pool_rule":"equal source families, then equal variants within each family; capacity shortfalls redistributed equally","second_pool_rule":"proportional to candidates remaining after first pool (largest remainder)","sampling":"uniform random without replacement; no score or quality ranking","seed":seed,"train_extra":{"languages":extra_n,"seed":str(extra_cfg.get("seed",seed)),"short":extra_short,"rule":"uniform random among candidates unused by both pools; training split only"} if extra_n else None,"main":{"first_pool_per_language":int(main_cfg["first_pool_per_language"]),"second_pool_per_language":int(main_cfg["second_pool_per_language"]),"rule":"the two-pool allocation at the main sizes; main rows are a uniform random prefix of each (family, variant) sample; release_set marks main and extra rows"} if main_alloc else None}}
 if config_path and Path(config_path).is_file(): manifest["config_sha256"]=sha256(config_path)
 (output_dir/"selection-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return manifest

def main():
 p=argparse.ArgumentParser(description=__doc__); p.add_argument("--consensus",required=True,type=Path); p.add_argument("--output-dir",required=True,type=Path); p.add_argument("--config",type=Path,default=Path("config/langid32.toml")); p.add_argument("--source-run-id",default="")
 a=p.parse_args(); cfg=load_config(a.config); m=run_selection(a.consensus,a.output_dir,cfg,a.source_run_id,a.config)
 print(json.dumps({"source_scoring_run_id":m["source_scoring_run_id"],"languages":len(m["languages"]),"selected_rows":sum(x["selected_rows"] for x in m["languages"].values())},sort_keys=True))
if __name__=="__main__": main()
