from __future__ import annotations
import importlib.util,json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
SPEC=importlib.util.spec_from_file_location("select_jql_consensus",ROOT/"corpus/select_jql_consensus.py")
assert SPEC and SPEC.loader
SELECT=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(SELECT)

def test_equal_allocation_redistributes_shortfalls():
 assert SELECT.allocate_equal({"a":1,"b":10,"c":10},9)=={"a":1,"b":4,"c":4}

def test_second_pool_is_proportional_to_remaining_candidates():
 first,second=SELECT.allocate_language({("A","a1"):6,("A","a2"):6,("B","b1"):12},6,6)
 assert first=={("A","a1"):2,("A","a2"):1,("B","b1"):3}
 assert second=={("A","a1"):1,("A","a2"):2,("B","b1"):3}

def _config():
 from langid32.common.settings import load_config
 c=load_config(ROOT/"config/langid32.toml"); c["project"]["languages"]=["fr"]
 c["candidate"]["selection"]["first_pool_per_language"]=6
 c["candidate"]["selection"]["second_pool_per_language"]=6
 c["candidate"]["selection"].pop("train_extra",None)
 return c

def _input(path,n=24):
 rows=[]; i=0
 for fam,var,count in [("family_a","news",6),("family_a","wiki",6),("family_b","main",12)]:
  for _ in range(count):
   rows.append({"id":f"fr-{i}","lang":"fr","sentence":f"Phrase française {i}.","source":fam,"source-variant":var,"jql_consensus":float(i)}); i+=1
 pd.DataFrame(rows[:n]).to_parquet(path,index=False)

def test_two_pools_write_balanced_and_proportional_parquet(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); out=tmp_path/"out"
 m=SELECT.run_selection(src,out,_config(),"12345"); df=pd.read_parquet(out/"fr.parquet")
 assert len(df)==12 and df.id.is_unique
 first=df[df.selection_pool=="first_balanced"]
 assert first.groupby("source").size().to_dict()=={"family_a":3,"family_b":3}
 assert sorted(first[first.source=="family_a"].groupby("source-variant").size().tolist())==[1,2]
 second=df[df.selection_pool=="second_proportional"]
 assert second.groupby(["source","source-variant"]).size().to_dict()=={("family_a","news"):1,("family_a","wiki"):2,("family_b","main"):3}
 assert m["languages"]["fr"]["selected_rows"]==12
 assert json.loads((out/"selection-manifest.json").read_text())["source_scoring_run_id"]=="12345"

def test_selection_reproducible_with_same_seed(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); a=tmp_path/"a"; b=tmp_path/"b"
 SELECT.run_selection(src,a,_config(),"12345"); SELECT.run_selection(src,b,_config(),"12345")
 x=pd.read_parquet(a/"fr.parquet").sort_values("id").reset_index(drop=True)
 y=pd.read_parquet(b/"fr.parquet").sort_values("id").reset_index(drop=True)
 pd.testing.assert_frame_equal(x,y)

def test_selection_fails_if_second_pool_cannot_be_filled(tmp_path):
 src=tmp_path/"short.parquet"; _input(src,11)
 try: SELECT.run_selection(src,tmp_path/"out",_config())
 except SystemExit as exc: assert "cannot fill both pools" in str(exc)
 else: raise AssertionError("selection must fail rather than underfill")

def test_train_extra_adds_unused_rows_and_keeps_two_pools(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); base=tmp_path/"base"; extra=tmp_path/"extra"
 SELECT.run_selection(src,base,_config(),"1")
 c=_config(); c["candidate"]["selection"]["train_extra"]={"languages":{"fr":5},"seed":"extra-v1"}
 m=SELECT.run_selection(src,extra,c,"1")
 x=pd.read_parquet(base/"fr.parquet"); y=pd.read_parquet(extra/"fr.parquet")
 assert len(y)==17 and y.id.is_unique and m["languages"]["fr"]["train_extra_rows"]==5
 two=y[y.selection_pool!="third_train_extra"].sort_values("id").reset_index(drop=True)
 pd.testing.assert_frame_equal(two,x.sort_values("id").reset_index(drop=True))   # pools unchanged
 assert set(y[y.selection_pool=="third_train_extra"].id).isdisjoint(set(x.id))

def test_train_extra_fails_when_too_few_unused_rows(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); c=_config()
 c["candidate"]["selection"]["train_extra"]={"languages":{"fr":13}}
 try: SELECT.run_selection(src,tmp_path/"out",c)
 except SystemExit as exc: assert "unused" in str(exc)
 else: raise AssertionError("must fail rather than underfill the extra pool")

def test_train_extra_can_take_what_is_left_and_says_so(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); c=_config()
 c["candidate"]["selection"]["train_extra"]={"languages":{"fr":13},"allow_short":True}
 m=SELECT.run_selection(src,tmp_path/"out",c)
 assert m["languages"]["fr"]["train_extra_rows"]==12
 assert m["selection"]["train_extra"]["short"]=={"fr":{"wanted":13,"found":12}}

def test_main_set_is_cut_inside_the_selection_with_its_own_allocation(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); out=tmp_path/"out"; c=_config()
 c["candidate"]["selection"]["main"]={"first_pool_per_language":3,"second_pool_per_language":3}
 m=SELECT.run_selection(src,out,c,"1"); df=pd.read_parquet(out/"fr.parquet")
 assert len(df)==12 and df.release_set.value_counts().to_dict()=={"main":6,"extra":6}
 main=df[df.release_set=="main"]; extra=df[df.release_set=="extra"]
 first,second=SELECT.allocate_language({("family_a","news"):6,("family_a","wiki"):6,("family_b","main"):12},3,3)
 got=lambda pool:{k:v for k,v in main[main.selection_pool==pool].groupby(["source","source-variant"]).size().to_dict().items()}
 assert got("first_balanced")=={k:v for k,v in first.items() if v}
 assert got("second_proportional")=={k:v for k,v in second.items() if v}
 assert set(extra.selection_pool)=={"extra"}
 assert m["languages"]["fr"]["main_rows"]==6 and m["languages"]["fr"]["extra_rows"]==6
 assert m["selection"]["main"]["first_pool_per_language"]==3
 # The whole selection is the same rows as without a main set.
 plain=tmp_path/"plain"; SELECT.run_selection(src,plain,_config(),"1")
 p=pd.read_parquet(plain/"fr.parquet")
 assert set(p.id)==set(df.id) and set(p.release_set)=={"main"}

def test_main_set_must_fit_inside_the_selection(tmp_path):
 src=tmp_path/"pool.parquet"; _input(src); c=_config()
 c["candidate"]["selection"]["main"]={"first_pool_per_language":7,"second_pool_per_language":3}
 try: SELECT.run_selection(src,tmp_path/"out",c)
 except SystemExit as exc: assert "within the selection pools" in str(exc)
 else: raise AssertionError("main larger than the selection must fail")
