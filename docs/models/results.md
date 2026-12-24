# Results of the three models

The three models on the same 193,262 texts kept out of training, read with the same
[rule](../evaluation-policy.md#3-decision-rule). Percentages. Targets marked \* are lower for some languages
([objectives](objectives.md#targets)).

| | Target | A1 | A2 | B2 |
|---|---:|---:|---:|---:|
| Text in one language, exactly right | 98\* | 94.4 | 98.1 | **98.6** |
| Macro-F1 | – | 94.3 | 96.4 | **98.3** |
| Mix of 2: languages found | 95 | 92.1 | 93.3 | **97.9** |
| Mix of 2: exactly right | 85 | 80.0 | 84.4 | **94.8** |
| Mix of 3: languages found | 90 | 88.0 | 91.3 | **97.9** |
| Mix of 4: languages found | 90 | 83.7 | 88.4 | **97.9** |
| Mix of 5: languages found | 90 | 79.8 | 85.3 | **97.5** |
| Languages that reach their detection target, 50 characters or more | 34 of 34 | 30 | **34** | 32 |
| Same, under 50 characters | 34 of 34 | 21 | 30 | **32** |
| False positives within the target, 34 languages and `other` | 35 of 35 | 18 | 24 | **32** |
| Close pairs that reach their target | 11 of 11 | 2 | **10** | **10** |
| `other` answered, languages seen in training | 95 | 86.3 | **96.9** | 96.6 |
| `other` answered, languages never seen | 80 | 82.5 | 90.3 | **97.7** |
| Names added to a sentence, still exactly right | 95 | 92.4 | **96.7** | 96.0 |
| Text made of names only, nothing named | 95 | 81.3 | 4.1 | **89.1** |
| First 20 characters, exactly right | – | 65.7 | **83.2** | 82.5 |
| First 50 characters, exactly right | – | 89.7 | 94.7 | **95.3** |
| **Targets met** | **124** | **72** | **103** | **115** |

**None of the three is accepted**: that takes all 124 targets.

What was measured: A2 is the [published model](https://huggingface.co/SylvainSouche/langid-32-a2), in 8 bits. A1 (8 bits)
and B2 (32 bits) are not published. They were trained without the
[shared labels](../shared-labels.md) that A2 learned from, so their figures for Croatian are not directly comparable.

## Reading them

- **B2 is the most accurate**, and the only one that handles mixed text well: it sees the order of the text.
- **A2 is nearly as good on text in one language**, and about 30 times faster on a laptop.
- **A1 is the smallest and the fastest**, and clearly behind on short text and close languages.
- **Names only:** A2 nearly always gives an answer, mostly `other`, because of the way it computes it
  ([design](design.md#a2-embeddings-of-character-groups)).

## Known weaknesses

- **Croatian.** It is the lowest language for A1 (89.2% detected, 50 characters or more) and for B2 (83.7%). A2 detects
  at least 97.0% of every language, but still names Croatian too often on Bosnian and Serbian text.
- **Chinese in traditional characters.** The character-group models often take it for Cantonese. On FLORES+, the best answer is Chinese for:

  | | A1 | A2 | B2 |
  |---|---:|---:|---:|
  | Simplified characters | 97.4 | 97.2 | 97.3 |
  | Traditional characters | 88.6 | 88.5 | 96.2 |

The detail for A2, with the likely reasons for each target it misses, is on its
[page](https://huggingface.co/SylvainSouche/langid-32-a2). The comparison with other tools is in
[existing identifiers](landscape.md).

## Speed

| Texts per second, one thread, GitHub machine | A1 | A2 | B2 |
|---|---:|---:|---:|
| Python runtime (NumPy); for B2, ONNX in 8 bits | 3,089 | 2,670 | 166 |
