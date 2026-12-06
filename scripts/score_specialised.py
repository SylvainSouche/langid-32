#!/usr/bin/env python3
"""Score corpus sentences with specialised identifiers that only cover a few of our languages.

    slide-fast   SLIDE-fast (ltg, University of Oslo): multi-label da / nb / nn / sv / other,
                 a small MLP over GlotLID sentence vectors. Votes on da, nb, nn, sv.
    prebij       preBIJ (Llama-based BCS model): bs / hr / sr. Votes on hr.

hr means standard Croatian, so bs and sr map to "other". RoBERTo-v2 (absltnull/RoBERTo-v2) was
tried and dropped: it leans to Serbian on plain Latin-script Croatian, so its votes add noise. Output has the same layout as
scripts/score_corpus_with_baselines.py (<out>/<detector>/<lang>.parquet), so its build and
export commands include these detectors.

    .venv/bin/python scripts/score_specialised.py --detectors slide-fast prebij
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

LOCAL = Path(__file__).resolve().parents[1] / "eval-data" / "baselines"   # files fetched with curl
SCHEMA = pa.schema([
    ("id", pa.string()), ("top_label", pa.string()), ("top_class", pa.string()),
    ("top_prob", pa.float32()), ("label_prob", pa.float32()),
    ("second_label", pa.string()), ("second_prob", pa.float32()),
])
SPECIALISED = {
    "slide-fast": {"languages": ["da", "nb", "nn", "sv"], "repo": "ltg/SLIDE-fast",
                   "about": "SLIDE-fast (ltg Oslo, 2025): multi-label da/nb/nn/sv, Apache-2.0"},
    "prebij": {"languages": ["hr"], "repo": "absltnull/prebij",
               "about": "preBIJ: Llama-based bs/hr/sr classifier, MIT"},
}
OURS = {"nb", "nn", "da", "sv", "hr"}


def slide_scorer(device):
    import fasttext
    import torch
    from huggingface_hub import hf_hub_download

    local = LOCAL / "slide-fast" / "pytorch_model.bin"
    state = torch.load(local if local.is_file() else hf_hub_download("ltg/SLIDE-fast", "pytorch_model.bin"),
                       weights_only=True)
    labels = ["nb", "nn", "da", "sv", "other"][:state["output.weight"].shape[0]]
    fasttext.FastText.eprint = lambda *a, **k: None
    # SLIDE was trained on GlotLID v3 sentence vectors (256 dimensions; v4 has 96).
    local = LOCAL / "glotlid-v3.bin"
    glot = fasttext.load_model(str(local if local.is_file() else hf_hub_download("cis-lmu/glotlid", "model_v3.bin")))
    weights = [(state[k], state[k.replace("weight", "bias")]) for k in
               [k for k in state if k.startswith("hidden") and k.endswith("weight")] + ["output.weight"]]

    def run(texts):
        x = torch.from_numpy(np.stack([glot.get_sentence_vector(" ".join(t.split())) for t in texts]))
        for i, (w, b) in enumerate(weights):
            x = x @ w.T + b
            if i < len(weights) - 1:
                x = torch.relu(x)
        return labels, torch.sigmoid(x).numpy()
    return run


def bcs_scorer(repo, device):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    local = LOCAL / repo.split("/")[1].lower()
    source = str(local) if (local / "model.safetensors").is_file() else repo
    tokenizer = AutoTokenizer.from_pretrained(source)
    model = AutoModelForSequenceClassification.from_pretrained(source, dtype=torch.float32).to(device).eval()
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model.config.pad_token_id = tokenizer.pad_token_id
    labels = [model.config.id2label[i] for i in range(model.config.num_labels)]

    def run(texts):
        with torch.no_grad():
            batch = tokenizer(texts, padding=True, truncation=True, max_length=256, return_tensors="pt").to(device)
            return labels, torch.softmax(model(**batch).logits.float(), -1).cpu().numpy()
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=Path("hf-dataset/data"))
    parser.add_argument("--out", type=Path, default=Path("eval-data/lid-scores"))
    parser.add_argument("--detectors", nargs="+", default=list(SPECIALISED))
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--batch", type=int, default=32)
    args = parser.parse_args()
    for detector in args.detectors:
        spec = SPECIALISED[detector]
        run = slide_scorer(args.device) if detector == "slide-fast" else bcs_scorer(spec["repo"], args.device)
        batch = 2000 if detector == "slide-fast" else args.batch
        for language in spec["languages"]:
            target = args.out / detector / f"{language}.parquet"
            if target.is_file():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            table = pq.read_table(args.data / f"{language}.parquet", columns=["id", "sentence"])
            ids, texts = table.column("id").to_pylist(), table.column("sentence").to_pylist()
            order = np.argsort([len(t) for t in texts])          # similar lengths batch together
            rows, started = [None] * len(texts), time.perf_counter()
            for start in range(0, len(texts), batch):
                chunk = order[start:start + batch]
                labels, probs = run([texts[i] for i in chunk])
                for i, p in zip(chunk, probs):
                    rank = np.argsort(-p)
                    top, second = labels[rank[0]], labels[rank[1]]
                    if detector == "slide-fast" and p[rank[0]] < 0.5:   # multi-label: nothing fires
                        top = "other"
                    rows[i] = {"id": str(ids[i]), "top_label": top, "top_class": top if top in OURS else "other",
                               "top_prob": float(p[rank[0]]),
                               "label_prob": float(p[labels.index(language)]) if language in labels else 0.0,
                               "second_label": second, "second_prob": float(p[rank[1]])}
                if start and start % (batch * 100) == 0:
                    print(f"  {detector} {language}: {start}/{len(texts)}", flush=True)
            pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), target.with_suffix(".tmp"))
            target.with_suffix(".tmp").rename(target)
            print(f"{detector} {language}: {len(rows)} sentences, {time.perf_counter() - started:.0f} s", flush=True)


if __name__ == "__main__":
    main()
