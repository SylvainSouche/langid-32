# Text lengths

A model must not learn a language from the length of its texts. If the long texts of the training data are all in our 34
languages, a model learns that a long text is in scope, and names one of ours in a long text written in another language.
This option gives every language the same mix of lengths.

**One scale.** The same sentence needs 32 characters in Chinese for 100 in English. Lengths are counted
in English-equivalent characters: characters divided by a factor per language, measured on FLORES+,
where every language has the same sentences (`config/text-lengths.toml`).

**One target.** Every language, inside or outside the 34, gets the same share of its training rows in
each band. Where it has too many sources to choose from, they share each band evenly.

| English-equivalent characters | 10–40 | 40–80 | 80–120 | 120–200 | 200–300 | 300–500 |
|---|---:|---:|---:|---:|---:|---:|
| Share of the rows | 10% | 25% | 20% | 20% | 10% | 15% |
| Of which joined sentences | 0% | 0% | 0% | 10% | 40% | 50% |

**How the rows are made** (`src/langid32/training/lengths.py`): as found; cut out of a web passage;
joined from sentences of one source; or, when a short band has nothing left, a run of words. Joined
texts come at about the same rate in every language, so that joining is not a clue either. A sentence
that four detectors place in another language is neither cut out nor joined, and leaves training
(`corpus/check_published_sentences.py`).

**What does not change.** The number of rows per language, and the validation and test rows: they are
the same, byte for byte, as without this step. A separate test by length, `length-test.parquet`, is made
from rows of the test split only.

**Frozen Bosnian and Serbian test rows.** Some test sentences in these languages are not published.
`config/frozen-rows/` lists their fingerprints, without text, and `corpus/collect_frozen_rows.py` collects them again, so
that anyone can rebuild the same test.

**Building it.** The workflow `even-lengths.yml` collects long passages and checks the sentences, and
keeps the result encrypted. Then, where the models are trained:

```sh
python corpus/collect_frozen_rows.py complete --published <published out_of_scope> --rows out/frozen --out <out-of-scope set>
python training/prepare_training_dataset.py --input-dir <published data> --out-of-scope-dir <out-of-scope set> \
  --even-lengths --long-texts out/long --sentence-check out/sentence-check.json \
  --train-out-of-scope-dir out/out_of_scope --output-dir <training data>
```

The byte model reads 512 bytes, about 260 characters of Cyrillic or Greek, so it sees the start of the
longest texts only. This is the same for our languages and for the others in the same script.
