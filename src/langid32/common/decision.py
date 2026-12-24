"""The one rule that turns scores into named languages. Nothing in it is tuned.

A language is named when its score is at least CONFIDENCE (0.5) and at least LEAD (0.2) above
every language left out: 52% Bokmål against 48% Nynorsk is a coin toss and names neither, while
a mix in which both reach 0.9 names both. The two values were fixed in advance, for every model,
language and outside tool (2026-12-16; docs/evaluation-policy.md, section 3). Measured figures, such
as the false positive rate, therefore describe the model and never the choice of a cut-off.

langid32.runtime holds its own copy, because that file must work alone; a test compares them.
"""
from __future__ import annotations

import numpy as np

CONFIDENCE = 0.5
LEAD = 0.2


def decide(scores: np.ndarray, derived: int | None = None) -> np.ndarray:
    """Named languages, one row of booleans per text.

    derived: the column of an "other" computed from the languages' own scores (1 - the highest).
    It repeats what they say, so it does not compete with them; it can still be named itself.
    """
    scores = np.asarray(scores, dtype=np.float32)
    if scores.size == 0:
        return np.zeros(scores.shape, dtype=bool)
    confident = scores >= CONFIDENCE
    rivals = np.where(confident, -1.0, scores)
    if derived is not None:
        rivals[:, derived] = -1.0
    return confident & (scores - rivals.max(1, keepdims=True) >= LEAD)
