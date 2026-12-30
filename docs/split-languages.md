# Finding where each language is

`detect` names the languages of a text. `split_languages` also says where each one is: it cuts the text into pieces of one
language each, and gives the language and the score of every piece. Use it on longer texts and on texts that change language.

## Use it

```sh
pip install numpy onnxruntime "git+https://github.com/SylvainSouche/langid-32"
```

Download `a2-int8.safetensors` from [A2](https://huggingface.co/SylvainSouche/langid-32-a2) and `b2-int8.onnx` from
[B2](https://huggingface.co/SylvainSouche/langid-32-b2), then:

```python
from langid32.runtime import load
from langid32.segment import split_languages

a2, b2 = load("a2-int8.safetensors"), load("b2-int8.onnx")
split_languages("Il m'a dit: see you tomorrow at the office, puis il est parti sans attendre ma réponse.", a2, b2)
# [("Il m'a dit: ", 'fr', 0.93),
#  ('see you tomorrow at the office, ', 'en', 0.93),
#  ('puis il est parti sans attendre ma réponse.', 'fr', 1.0)]
```

- **The pieces put end to end give the text back exactly**, spaces included.
- **The language is `None`** when nothing scores 0.5, as for a list of numbers. It can be a group, such as `nb|nn`, when the model cannot
  choose between close languages.
- **One model is enough:** `split_languages(text, a2)` is about ten times faster, and a little less accurate.
- **There is no limit of length:** the text is read in small parts, so the 512 bytes that B2 reads per call do not matter.

## Which one to use

| You have | Use |
|---|---|
| A text in one language, short or long | A2 or B2 with `detect`, in one call (B2 reads the first 512 bytes) |
| Several languages, well punctuated, and you only need their names | `detect`, [sentence by sentence](https://huggingface.co/SylvainSouche/langid-32-b2#longer-texts) |
| Changes of language inside a sentence or without punctuation, or you need their place | `split_languages` |

## How it works

1. **Cut** the text into sentences and lines.
2. **Score** groups of 3 and 7 words around each word, with the first model.
3. **Find the most likely sequence of languages** (Viterbi). Each change has a cost, lower after punctuation or when the script changes. A
   change can then move by up to 3 words.
4. **Confirm:** when the sentence read whole seems to be in one language, a piece in another language is kept only if both models agree.
5. **Name** each piece with the second model. Neighbours in the same language are joined, and a piece whose words fit no language joins one of its
   neighbours.

## Results

Percentage of texts where the languages found are exactly right, with the 8-bit files. The texts are joined from test sentences in 33
languages (without Croatian).

**Changes of language**, 300 texts per row. The languages must also be in the right order:

| Text | Sentence by sentence, B2 | `split_languages`, A2 | `split_languages`, A2 + B2 |
|---|---:|---:|---:|
| 2 to 4 sentences, each in another language | 94.0 | 89.7 | **94.7** |
| 3 sentences in one language | 94.7 | 89.7 | **95.3** |
| 2 to 4 sentences, without punctuation between them | 2.0 | 77.3 | **84.0** |
| 5 to 8 foreign words inside a sentence | 0 | 78.7 | **80.7** |
| 2 or 3 foreign words inside a sentence | 0 | **29.0** | **29.0** |

**Longer texts**, 300 to 500 per row, all well punctuated:

| Text | A2, one call | B2, one call | Sentence by sentence, B2 | `split_languages`, A2 | `split_languages`, A2 + B2 |
|---|---:|---:|---:|---:|---:|
| 2 languages, 200 characters or more, within 512 bytes | 89.4 | 78.0 | **96.8** | 90.0 | 94.8 |
| A second language that starts after 512 bytes | 17.7 | 0 | **87.7** | 76.7 | 84.7 |
| One language, 8 sentences | **100.0** | **100.0** | 89.8 | 78.5 | 88.2 |

On a laptop, with one thread, a text of about 220 characters takes 84 ms with A2 + B2, and 7 ms with A2 alone.

## Limits

- **Short insertions are mostly missed:** two or three foreign words are found 29% of the time. Single borrowed words stay in the language of
  the sentence.
- **Each sentence is one more chance of a mistake.** Out of 100 texts of 8 sentences in one language, 12 get a wrong language. Treat a language found in one
  short piece with caution.
- **These texts are artificial:** joined sentences and inserted fragments. Texts that people really write in two languages can be harder.
- **All languages outside the 34 are `other`**, so two of them side by side are not separated.

The settings, at the top of [`segment.py`](../src/langid32/segment.py), were chosen on validation sentences.
