"""Open one of our checkpoints or an external tool behind the same interface."""
from __future__ import annotations

from pathlib import Path

from langid32.common.baselines import BaselineIdentifier


def load_identifier(spec: str | Path, classes: list[str] | None = None, device: str | None = None):
    """A trained checkpoint path, or 'baseline:<name>[:top1]' (needs the data's classes)."""
    spec = str(spec)
    if spec.startswith("baseline:"):
        parts = spec.split(":")
        if classes is None:
            raise ValueError("Baselines need the class list of the data they are scored on")
        return BaselineIdentifier(parts[1], classes, parts[2] if len(parts) > 2 else "tuned")
    from langid32.training.inference import LanguageIdentifier
    return LanguageIdentifier(spec, device=device)
