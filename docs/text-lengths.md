# Text lengths

Round 14 read almost every long Bosnian text as Croatian (B2: 99% of real paragraphs). None of the
443,730 training rows in other languages had more than 300 characters, against 24% of the rows in our
languages, so the models learned that a long text is in scope. Joining sentences that a model
recognised correctly one by one made it change its mind, which confirms the cause.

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

**Building it.** The workflow `even-lengths.yml` collects long passages and checks the sentences, and
keeps the result encrypted. Then, where the models are trained:

```sh
python training/prepare_training_dataset.py --input-dir <34 languages> --out-of-scope-dir <published set> \
  --even-lengths --long-texts out/long --sentence-check out/sentence-check.json \
  --train-out-of-scope-dir out/out_of_scope --keep-out-of-scope bos_Latn srp_Latn --output-dir <training data>
```

The byte model reads 512 bytes, about 260 characters of Cyrillic or Greek, so it sees the start of the
longest texts only. This is the same for our languages and for the others in the same script.
