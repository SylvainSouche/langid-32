#!/usr/bin/env python3
"""Go or no-go for the Croatian / Bosnian / Serbian labeller: config/benchmark/exyu-expectation.toml.

Scores every system on the sets of exyu_tests.py. Each names a language at 0.5 or more; the word lists
name every language they do not rule out. Writes <output>.json and prints a table and the verdicts.
--half sealed is for the final decision only.
"""
import argparse, collections, json, sys, tomllib
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "corpus")]
from exyu_rows import fits, key
from exyu_tests import LANGUAGES, flores, setimes


def model_scores(path: str, texts):
    from langid32.training import clusters
    from langid32.training.inference import LanguageIdentifier, predict_outputs
    m = LanguageIdentifier(path, device="cpu")
    raw = predict_outputs(m.model, texts, m.route, m.hyper, m.device)
    if m.classes == list(LANGUAGES):
        return raw
    raw, _ = clusters.split(raw, m.hyper)           # neighbours mode: our languages, then the close ones
    codes = [c for c in m.classes if c != "other"] + list(m.hyper["oos_groups"])
    return raw[:, [codes.index(c) for c in ("hr", "bos_Latn", "srp_Latn")]]


def measure(d: pd.DataFrame, named: np.ndarray) -> dict:
    col = {l: named[:, k] for k, l in enumerate(LANGUAGES)}
    out = {"wrong": {}, "shared": {}, "own SETimes": {}, "own FLORES+": {}}
    r = (d["set"] == "respelled").to_numpy()
    for (o, w), i in d[r].groupby(["valid", "wrong"]).indices.items():
        out["wrong"][f"{o} read as {w}"] = float(col[w][np.flatnonzero(r)[i]].mean())
    everyone = np.array([all(col[l][n] for l in v.split("+")) for n, v in enumerate(d.valid)])
    for s in ("shared", "own SETimes", "own FLORES+"):
        m = (d["set"] == s).to_numpy()
        for v, i in d[m].groupby("valid").indices.items():
            out[s][v] = float(everyone[np.flatnonzero(m)[i]].mean())
    s = (d["set"] == "shared").to_numpy()
    out["shared overall"] = float(everyone[s].mean())
    out["shared, 8+ words"] = float(everyone[s & (d.text.str.split().str.len() >= 8).to_numpy()].mean())
    out["wrong overall"] = float(np.mean(list(out["wrong"].values())))
    out["balanced"] = (1 - out["wrong overall"] + out["shared overall"]) / 2
    return out


def verdict(m: dict, references: dict, bars: dict) -> list[tuple[str, bool, str]]:
    hb = {k: v for k, v in m["wrong"].items() if "sr" not in k}
    sr = {k: v for k, v in m["wrong"].items() if "sr" in k}
    worst = lambda x, f: f(x.items(), key=lambda kv: kv[1])
    show = lambda kv: f"{kv[0]} {kv[1]:.1%}"
    own = {**{f"{k} SETimes": v for k, v in m["own SETimes"].items()}, **{f"{k} FLORES+": v for k, v in m["own FLORES+"].items()}}
    best = worst({k: v["balanced"] for k, v in references.items()}, max)
    return [("wrong, Serbian side", max(sr.values()) <= bars["wrong"]["serbian_side"], "worst " + show(worst(sr, max))),
            ("wrong, Croatian-Bosnian", max(hb.values()) <= bars["wrong"]["croatian_bosnian"], "worst " + show(worst(hb, max))),
            ("shared, overall", m["shared overall"] >= bars["shared"]["overall"], f"{m['shared overall']:.1%}"),
            ("shared, each group", min(m["shared"].values()) >= bars["shared"]["each_group"], "lowest " + show(worst(m["shared"], min))),
            ("own language", min(own.values()) >= bars["own"]["each"], "lowest " + show(worst(own, min))),
            ("better than every reference", m["balanced"] >= best[1] + bars["better"]["lead"], f"{m['balanced']:.1%}, best reference {show(best)}")]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--setimes", type=Path, required=True)
    p.add_argument("--flores", type=Path, required=True, help="FLORES+ devtest folder")
    p.add_argument("--words", type=Path, required=True)
    p.add_argument("--labellers", nargs="*", default=[], help="name=checkpoint, judged")
    p.add_argument("--references", nargs="*", default=[], help="name=checkpoint, or name=scores.parquet (key, hr, bs, sr)")
    p.add_argument("--half", choices=("work", "sealed"), default="work")
    p.add_argument("--expectation", type=Path, default=HERE.parent / "config/benchmark/exyu-expectation.toml")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    bars = tomllib.loads(a.expectation.read_text())
    d = pd.DataFrame(setimes(a.setimes, a.half) + flores(a.flores))
    texts = d.text.tolist()
    words = {w: frozenset(v.split("+")) for w, v in json.loads(a.words.read_text()).items()}
    listed = [fits(t, words)[0] for t in texts]
    results = {"word lists": measure(d, np.array([[l in left for l in LANGUAGES] for left in listed]))}
    references = ["word lists"]
    for spec in a.references + a.labellers:
        name, path = spec.split("=", 1)
        if path.endswith(".parquet"):
            table = pd.read_parquet(path).set_index("key")
            found = table.reindex([key(t).hex() for t in texts])
            missing = found.hr.isna().to_numpy()
            if missing[d["set"] != "own FLORES+"].any():
                sys.exit(f"{name}: {missing.sum()} sentences without a score")
            scores = found[list(LANGUAGES)].fillna(0).to_numpy()
        else:
            scores = model_scores(path, texts)
        results[name] = measure(d, scores >= .5)
        if spec in a.references: references.append(name)
    line = lambda m: [m["wrong overall"], m["shared overall"], m["shared, 8+ words"], *m["own SETimes"].values(), m["balanced"]]
    print(f"{a.half} half, {len(d)} rows\n{'':26} wrong shared 8+words  own bs/hr/sr       balanced")
    for n, m in results.items():
        print(f"{n:26} " + " ".join(f"{x:6.1%}" for x in line(m)))
    verdicts = {}
    for spec in a.labellers:
        name = spec.split("=", 1)[0]
        verdicts[name] = verdict(results[name], {r: results[r] for r in references}, bars)
        print(f"\n{name}: {'GO' if all(v[1] for v in verdicts[name]) else 'NO-GO'}")
        for bar, met, detail in verdicts[name]:
            print(f"  {'met   ' if met else 'MISSED'} {bar:28} {detail}")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps({"half": a.half, "bars": bars, "results": results,
                                    "verdicts": {k: [[b, bool(x), t] for b, x, t in v] for k, v in verdicts.items()}}, indent=1) + "\n")


if __name__ == "__main__":
    main()
