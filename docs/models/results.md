# Results of the three models

The three models on the same 193,262 texts kept out of training, read with the same
[rule](../evaluation-policy.md#3-decision-rule). Percentages. Targets marked \* are lower for some languages
([objectives](objectives.md#targets)).

| | Target | A1 | A2 | B2 |
|---|---:|---:|---:|---:|
| Text in one language, exactly right | 98\* | 94.4 | 98.1 | **98.9** |
| Macro-F1 | – | 94.3 | 96.4 | **98.3** |
| Mix of 2: languages found | 95 | 92.1 | 93.3 | **98.1** |
| Mix of 2: exactly right | 85 | 80.0 | 84.4 | **95.3** |
| Mix of 3: languages found | 90 | 88.0 | 91.3 | **98.2** |
| Mix of 4: languages found | 90 | 83.7 | 88.4 | **98.2** |
| Mix of 5: languages found | 90 | 79.8 | 85.3 | **97.8** |
| Languages that reach their detection target, 50 characters or more | 34 of 34 | 30 | **34** | **34** |
| Same, under 50 characters | 34 of 34 | 21 | 30 | **31** |
| False positives within the target, 34 languages and `other` | 35 of 35 | 18 | 24 | **31** |
| Close pairs that reach their target | 11 of 11 | 2 | 10 | **11** |
| `other` answered, languages seen in training | 95 | 86.3 | 96.9 | **98.2** |
| `other` answered, languages never seen | 80 | 82.5 | 90.3 | **98.6** |
| Names added to a sentence, still exactly right | 95 | 92.4 | **96.7** | 96.5 |
| Text made of names only, nothing named | 95 | 81.3 | 4.1 | **88.2** |
| First 20 characters, exactly right | – | 65.7 | **83.2** | 82.6 |
| First 50 characters, exactly right | – | 89.7 | 94.7 | **95.1** |
| **Targets met** | **124** | **72** | **103** | **116** |

**None of the three is accepted**: that takes all 124 targets.

What was measured: the published [A2](https://huggingface.co/SylvainSouche/langid-32-a2) and
[B2](https://huggingface.co/SylvainSouche/langid-32-b2), and A1, which is not published; all in 8 bits. A1 was trained without the
[shared labels](../shared-labels.md) that the two others learned from, so its figures for Croatian are not directly comparable.

## Reading them

- **B2 is the most accurate**, and the only one that handles mixes of short sentences well: it sees the order of the text.
- **On mixes of long sentences, A2 is better.** The mixes of the table have sentences of 80 bytes at most, in training as in the test. In
  mixes of 2 with 200 to 300 characters in all, B2 is exactly right 76.5% of the time and A2 88.0%. Read sentence
  by sentence, B2 goes from 78.0 to 96.8 on 500 such mixes of 200 characters or more ([how](https://huggingface.co/SylvainSouche/langid-32-b2#longer-texts)).
- **A2 is nearly as good on text in one language**, and about 30 times faster on a laptop.
- **A1 is the smallest and the fastest**, and clearly behind on short text and close languages.
- **Names only:** A2 nearly always gives an answer, mostly `other`, because of the way it computes it
  ([design](design.md#a2-embeddings-of-character-groups)).

## The 8 close languages

A2 and B2 also have a score for 8 languages outside the 34. `detect` answers `other` for them; `detect_close` names them. How often each is
named, measured with `evaluation/eval_all_languages.py`, B2 / A2:

| Language | Alone, 50 characters or more | Alone, under 50 | In a mix of 2 |
|---|---:|---:|---:|
| Aragonese | 99.5 / 97.7 | 96.2 / 92.3 | 67.0 / 31.7 |
| Asturian | 99.3 / 98.2 | 87.6 / 88.7 | 61.7 / 23.3 |
| Bosnian | 89.6 / 93.2 | 94.7 / 95.8 | 21.7 / 21.0 |
| Cantonese | 99.5 / 92.7 | 99.6 / 90.2 | 55.7 / 17.0 |
| Faroese | 99.1 / 98.9 | 95.5 / 93.2 | 54.0 / 30.7 |
| Galician | 99.3 / 99.3 | 91.3 / 89.1 | 53.4 / 26.0 |
| Occitan | 99.2 / 99.5 | 90.8 / 90.8 | 58.7 / 34.3 |
| Serbian, Latin script | 98.8 / 98.9 | 98.8 / 98.8 | 32.0 / 17.7 |

Alone, most are recognised about as well as the 34. In a mix they are not: their scores are not trained on mixes. Bosnian is the hardest,
because it shares most of its sentences with Croatian and Serbian. The model pages have the detail.

## Known weaknesses

- **Croatian.** A1 detects 89.2% of it, 50 characters or more. A2 and B2 detect 97.0%, but still name Croatian too often on
  Bosnian and Serbian text.
- **Chinese in traditional characters.** The character-group models often take it for Cantonese. On FLORES+, the best answer is Chinese for:

  | | A1 | A2 | B2 |
  |---|---:|---:|---:|
  | Simplified characters | 97.4 | 97.2 | 98.1 |
  | Traditional characters | 88.6 | 88.5 | 97.1 |

The detail, with the likely reasons for each target missed, is on the pages of
[A2](https://huggingface.co/SylvainSouche/langid-32-a2) and [B2](https://huggingface.co/SylvainSouche/langid-32-b2). The comparison with other tools is in
[existing identifiers](landscape.md).

## Speed

| Texts per second, one thread, GitHub machine | A1 | A2 | B2 |
|---|---:|---:|---:|
| Python runtime (NumPy); for B2, ONNX in 8 bits | 3,089 | 2,670 | 166 |
