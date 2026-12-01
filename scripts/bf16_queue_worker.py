#!/usr/bin/env python3
"""FIFO BF16 workers: CAS queue, expiring leases, durable result acknowledgement."""
from __future__ import annotations
import argparse, base64, json, os, platform, random, re, subprocess, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path
API="https://api.github.com"
QUEUE=".github/bf16-shard-queue.json"
LEASE=300
RETRIES=180
def request(method,path,token,payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(API+path,data=data,method=method,headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json","User-Agent":"langid32-bf16-fifo"})
    try:
        with urllib.request.urlopen(req,timeout=30) as r:
            raw=r.read(); return r.status,json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        body=e.read().decode(errors="replace")
        if e.code in (404,409,422): return e.code,{"message":body}
        raise RuntimeError(f"GitHub API {e.code}: {body}") from e
def get(repo,path,branch,token):
    status,obj=request("GET",f"/repos/{repo}/contents/{path}?ref={branch}",token)
    if status==404:return None,None
    if status!=200:raise RuntimeError(f"GET {path}: HTTP {status}")
    return json.loads(base64.b64decode(obj["content"]).decode()),obj["sha"]
def put(repo,path,branch,token,obj,sha=None,message="BF16 queue update"):
    payload={"message":message,"content":base64.b64encode((json.dumps(obj,sort_keys=True,indent=2)+"\n").encode()).decode(),"branch":branch}
    if sha:payload["sha"]=sha
    return request("PUT",f"/repos/{repo}/contents/{path}",token,payload)
def backoff(i):time.sleep(min(3.0,.12*(1.12**min(i,35)))*random.uniform(.65,1.35))
def mutate(repo,branch,token,run,fn):
    for i in range(RETRIES):
        state,sha=get(repo,QUEUE,branch,token)
        if state is None:raise RuntimeError("Queue disappeared")
        if state.get("run_id")!=run:raise RuntimeError(f"Queue run mismatch: {state.get('run_id')} != {run}")
        changed,result=fn(state)
        if not changed:return result
        status,_=put(repo,QUEUE,branch,token,state,sha,f"Update BF16 FIFO queue {run}")
        if status in (200,201):return result
        backoff(i)
    raise RuntimeError(f"CAS contention persisted after {RETRIES} retries")
def initialize(repo,branch,token,run,total):
    state={"run_id":run,"total_shards":total,"claims":{},"completed":{},"failed":{},"attempts":{}}
    for i in range(RETRIES):
        _,sha=get(repo,QUEUE,branch,token)
        status,_=put(repo,QUEUE,branch,token,state,sha,f"Initialize BF16 FIFO queue {run}")
        if status in (200,201):print(f"BF16_QUEUE_INITIALIZED run={run} total={total}",flush=True);return
        backoff(i)
    raise RuntimeError("Could not initialize BF16 queue")
def claim(repo,branch,token,run,owner):
    now=time.time()
    def fn(s):
        claims=s.setdefault("claims",{}); done=s.setdefault("completed",{}); failed=s.setdefault("failed",{})
        for n in range(int(s["total_shards"])):
            k=str(n)
            if k in done or k in failed:continue
            lease=claims.get(k)
            if lease and float(lease.get("expires_at",0))>now:continue
            attempt=int(s.setdefault("attempts",{}).get(k,0))+1;s["attempts"][k]=attempt
            claims[k]={"owner":owner,"claimed_at":now,"expires_at":now+LEASE,"attempt":attempt}
            return True,("claimed",n,attempt)
        if len(done)+len(failed)>=int(s["total_shards"]):return False,("done",None,None)
        expiries=[float(v.get("expires_at",now+10)) for k,v in claims.items() if k not in done and k not in failed]
        return False,("wait",min(expiries,default=now+10),None)
    return mutate(repo,branch,token,run,fn)
def persist(repo,branch,token,run,shard,record):
    path=f"bf16-shard-results/{run}/shard-{shard:04d}.json"
    status,_=put(repo,path,branch,token,record,None,f"Persist BF16 shard {shard}")
    if status in (200,201):return
    if status==422:
        existing,_=get(repo,path,branch,token)
        if existing==record:return
        raise RuntimeError(f"Conflicting durable result for shard {shard}")
    raise RuntimeError(f"Result persistence failed for shard {shard}: HTTP {status}")
def finish(repo,branch,token,run,shard,owner,ok,reason=""):
    def fn(s):
        k=str(shard); lease=s.setdefault("claims",{}).get(k)
        if not lease or lease.get("owner")!=owner:raise RuntimeError(f"Shard {shard} lease ownership changed")
        s["claims"].pop(k,None)
        if ok:s.setdefault("completed",{})[k]={"owner":owner,"completed_at":time.time()}
        elif int(s.setdefault("attempts",{}).get(k,0))>=3:s.setdefault("failed",{})[k]={"reason":reason,"failed_at":time.time()}
        return True,ok
    return mutate(repo,branch,token,run,fn)
def hardware():
    d={"cpu_model":platform.processor(),"platform":platform.platform(),"logical_cpus":os.cpu_count(),"cpu_flags":[]}
    p=Path("/proc/cpuinfo")
    if p.exists():
        t=p.read_text(errors="replace");m=re.search(r"^model name\s*:\s*(.+)$",t,re.M);f=re.search(r"^flags\s*:\s*(.+)$",t,re.M)
        if m:d["cpu_model"]=m.group(1).strip()
        if f:d["cpu_flags"]=f.group(1).split()
    d["cpu_has_bf16_isa"]=any(x in d["cpu_flags"] for x in ("avx512_bf16","amx_bf16"))
    return d
def main():
    p=argparse.ArgumentParser();p.add_argument("--init",action="store_true");a=p.parse_args()
    repo=os.environ["GITHUB_REPOSITORY"];token=os.environ["GH_TOKEN"];branch=os.environ.get("QUEUE_BRANCH","main");run=os.environ["GITHUB_RUN_ID"];total=int(os.environ.get("BF16_TOTAL_SHARDS","256"))
    if a.init:initialize(repo,branch,token,run,total);return
    hw=hardware();print("BF16_WORKER_HARDWARE "+json.dumps(hw,sort_keys=True),flush=True)
    Path("bf16-worker-results.jsonl").write_text("",encoding="utf-8")
    if not hw["cpu_has_bf16_isa"]:print("BF16_WORKER_UNSUPPORTED: no BF16 ISA; no shard claimed",flush=True);return
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    try:torch.mm(torch.ones((64,64),dtype=torch.bfloat16),torch.ones((64,64),dtype=torch.bfloat16))
    except Exception as e:print(f"BF16_WORKER_UNSUPPORTED: PyTorch BF16 smoke test failed: {e}",flush=True);return
    replica=os.environ.get("BENCHMARK_REPLICA","unknown");owner=f"{run}-{replica}-{uuid.uuid4().hex[:8]}";start=time.monotonic();deadline=start+5.8*3600;bench=Path(__file__).resolve().parent/"benchmark_cpu_bf16.py"
    while time.monotonic()<deadline:
        state,shard,attempt=claim(repo,branch,token,run,owner)
        if state=="done":print("BF16_QUEUE_ALL_DONE",flush=True);break
        if state=="wait":time.sleep(min(10,max(2,float(shard)-time.time())));continue
        t=time.monotonic();wd=Path("bf16-shards")/f"shard-{shard:04d}";wd.mkdir(parents=True,exist_ok=True)
        print(f"BF16_SHARD_START shard={shard} attempt={attempt} cpu={hw['cpu_model']}",flush=True)
        proc=subprocess.run([sys.executable,str(bench)],cwd=wd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=40,check=False)
        for line in proc.stdout.splitlines():print(f"SHARD_{shard} {line}",flush=True)
        rp=wd/"bf16-benchmark-result.json";result=json.loads(rp.read_text()) if rp.exists() else {"error":"missing result"}
        ok=proc.returncode==0 and bool(result.get("results"))
        record={"shard":shard,"attempt":attempt,"worker_replica":replica,"worker_owner":owner,"worker_hardware":hw,"wall_seconds":time.monotonic()-t,"returncode":proc.returncode,"result":result}
        if ok:persist(repo,branch,token,run,shard,record)
        finish(repo,branch,token,run,shard,owner,ok,f"returncode={proc.returncode}; {result.get('error','')}")
        with open("bf16-worker-results.jsonl","a",encoding="utf-8") as f:f.write(json.dumps(record,sort_keys=True)+"\n")
        print(f"BF16_SHARD_DONE shard={shard} success={ok} elapsed={record['wall_seconds']:.2f}s",flush=True)
    summary={"run_id":run,"replica":replica,"hardware":hw,"worker_elapsed_seconds":time.monotonic()-start}
    Path("bf16-worker-summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("BF16_WORKER_SUMMARY "+json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
