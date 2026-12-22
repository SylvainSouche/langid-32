"""Language clusters: one presence output for a group of close languages plus a lean among them.

A cluster such as nb|nn or hr|bos_Latn|srp_Latn gets its own presence output, trained on every
text of any member, so what the members share is rewarded rather than pulled apart. The
members' own outputs become leans: trained only on texts of the cluster, they learn what tells
the members apart. A member's reported score is presence x lean.

Out-of-scope members (codes such as bos_Latn) have no output of their own: they raise the
cluster's presence and pull the in-scope members' leans down. A text with two members of one
cluster (a mix of nb and nn sentences) trains presence only: its lean is unknown.
"""
from __future__ import annotations

import numpy as np

ID_PREFIXES = ("crop:", "balance:")


def resolve(specs: list[str], classes: list[str], mode: str, other_col: int) -> list[dict]:
    """Clusters from specs such as "nb,nn" or "hr,bos_Latn,srp_Latn".

    Each cluster: name, public (member columns in the reported scores), internal (the same
    members in the model's outputs) and oos (out-of-scope member codes).
    """
    clusters, seen = [], set()
    for spec in specs:
        members = [m.strip() for m in spec.split(",") if m.strip()]
        public = [classes.index(m) for m in members if m in classes]
        oos = [m for m in members if m not in classes]
        unknown = [m for m in oos if "_" not in m]
        if unknown:
            raise ValueError(f"cluster {spec!r}: {unknown} are neither classes nor out-of-scope codes")
        if not public or len(members) < 2:
            raise ValueError(f"cluster {spec!r} needs two members, one of them in scope")
        if seen & set(members):
            raise ValueError(f"cluster {spec!r} shares a member with another cluster")
        seen |= set(members)
        if other_col in public:
            raise ValueError("'other' cannot be a cluster member")
        shift = mode != "single"
        internal = [p - (shift and other_col >= 0 and p > other_col) for p in public]
        clusters.append({"name": "|".join(members), "public": public, "internal": internal, "oos": oos})
    return clusters


def row_oos_codes(ids: list[str]) -> list[str | None]:
    """The out-of-scope language code of each row (ids oos:<code>:...), None for other rows."""
    codes = []
    for row_id in ids:
        for prefix in ID_PREFIXES:
            while row_id.startswith(prefix):
                row_id = row_id[len(prefix):]
        codes.append(row_id.split(":", 2)[1] if row_id.startswith("oos:") else None)
    return codes


def targets(base: np.ndarray, labels: np.ndarray, codes: list[str | None], clusters: list[dict],
            other_col: int, leans: bool = True, shared: bool = False) -> np.ndarray:
    """Internal targets with leans in the member columns and one presence column per cluster.

    base: internal targets without clusters; labels: the public label rows; -1 = not trained.
    leans=False leaves every member column untrained (clusters learnt as wholes).
    A code may list several languages (bos_Latn+srp_Latn: a sentence valid in both).
    shared=True: a text with several members of a cluster (a sentence valid in each, or a mix) trains
    each present member's lean to 1 and the others to 0, instead of leaving the leans untrained.
    """
    out = base.astype(np.float32, copy=True)
    extra = np.zeros((len(labels), len(clusters)), dtype=np.float32)
    other = labels[:, other_col] == 1 if other_col >= 0 else np.zeros(len(labels), bool)
    unknown_other = other & np.array([c is None for c in codes], dtype=bool)
    for k, cluster in enumerate(clusters):
        member = labels[:, cluster["public"]]
        oos_hits = (np.array([sum(c in cluster["oos"] for c in (code or "").split("+")) for code in codes])
                    * other) if cluster["oos"] else np.zeros(len(labels), int)
        in_oos = oos_hits > 0
        hits = (member == 1).sum(1)
        present = (hits > 0) | in_oos
        # An out-of-scope sentence of unknown language (in a mix) may belong to the cluster.
        maybe = unknown_other if cluster["oos"] else np.zeros(len(labels), bool)
        unsure = (member < 0).any(1)
        extra[:, k] = np.where(present, 1.0, np.where(unsure | maybe, -1.0, 0.0))
        lean = (member == 1).astype(np.float32)
        several = hits + oos_hits > 1
        no_lean = ~present | unsure | (several & (not shared)) | (present & maybe & ~in_oos)
        lean[no_lean] = -1.0
        if not leans:
            lean[:] = -1.0
        out[:, cluster["internal"]] = lean
    return np.concatenate([out, extra], axis=1)


def split(raw: np.ndarray, hyper: dict) -> tuple[np.ndarray, np.ndarray]:
    """Model outputs (probabilities) -> (outputs with member scores, presence).

    A member's score is presence x lean.
    """
    clusters = hyper.get("clusters") or []
    if not clusters or raw.size == 0:
        return raw, np.zeros((len(raw), len(clusters)), dtype=np.float32)
    presence = raw[:, -len(clusters):]
    out = raw[:, :-len(clusters)].copy()
    for k, cluster in enumerate(clusters):
        out[:, cluster["internal"]] *= presence[:, k:k + 1]
    return out, presence.astype(np.float32)


def grow_state(state: dict, own: dict, clusters: list[dict]) -> dict:
    """A checkpoint's weights for a model with cluster outputs added (fine-tuning).

    Output layers grow by one row per cluster, started from the cluster's first member.
    """
    grown = {}
    for key, value in state.items():
        target = own[key]
        if target.shape == value.shape:
            grown[key] = value
        elif target.shape[1:] == value.shape[1:] and target.shape[0] == value.shape[0] + len(clusters):
            fresh = target.clone()
            fresh[:value.shape[0]] = value
            for k, cluster in enumerate(clusters):
                fresh[value.shape[0] + k] = value[cluster["internal"][0]]
            grown[key] = fresh
        else:
            raise ValueError(f"--init-from: {key} has shape {tuple(value.shape)}, model wants {tuple(target.shape)}")
    return grown


def presence_labels(labels: np.ndarray, sources: list[str], clusters: list[dict], other_col: int) -> np.ndarray:
    """Per row and cluster: 1 = a member is present, 0 = none is, -1 = unknown.

    Out-of-scope rows are recognised by their source (oos:<code> or oos-heldout:<code>); an
    out-of-scope row of unknown language (in a mix) leaves clusters with such members unknown.
    """
    codes = np.array([s.split(":", 1)[1] if s.startswith(("oos:", "oos-heldout:")) else "" for s in sources],
                     dtype=object)
    other = labels[:, other_col] == 1 if other_col >= 0 else np.zeros(len(labels), bool)
    out = np.zeros((len(labels), len(clusters)), dtype=np.int8)
    for k, cluster in enumerate(clusters):
        member = labels[:, cluster["public"]]
        present = (member == 1).any(1) | (np.array([bool(set(c.split("+")) & set(cluster["oos"])) for c in codes], dtype=bool)
                                               if cluster["oos"] else False)
        unknown = (member < 0).any(1) | ((other & (codes == "")) if cluster["oos"] else False)
        out[:, k] = np.where(present, 1, np.where(unknown, -1, 0))
    return out


def member_f1(predicted: np.ndarray, labels: np.ndarray, presence: np.ndarray,
              clusters: list[dict]) -> float:
    """Macro-F1 of the cluster members' own columns (hr; nb, nn), counted on the validation rows
    where their cluster is present (out-of-scope members such as Bosnian/Serbian included, so a
    member's false positives count). The stop metric of a trained cluster branch: it moves only
    those columns, which global macro-F1 dilutes among 35 classes."""
    values = []
    for k, cluster in enumerate(clusters):
        rows = presence[:, k] == 1
        for column in cluster["public"]:
            known = rows & (labels[:, column] >= 0)
            gold, guess = labels[known, column] == 1, predicted[known, column]
            tp = float((gold & guess).sum())
            denominator = 2 * tp + float((~gold & guess).sum()) + float((gold & ~guess).sum())
            values.append(2 * tp / denominator if denominator else 0.0)
    return float(np.mean(values)) if values else 0.0
