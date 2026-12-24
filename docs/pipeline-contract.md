# How the dataset is built

The steps from public sources to the published dataset, and the rules every build follows. To start a build, see
[three ways to work with the project](routes.md). The numbers are in [`config/`](configuration.md), the sources in the
[source register](source-register.md).

## The steps

| Step | What it does | Where |
|---|---|---|
| 1. Collect | Downloads every active source again and keeps up to a fixed number of sentences per source and language | `langid32-pipeline.yml`, `corpus/stages/01-acquisition/` |
| 2. Gather | Merges the sources, checks language and privacy, removes duplicates | same workflow, `corpus/stages/02-candidate/` |
| 3. Score | Three models score every candidate; the lowest quarter is removed | `score-jql-assessment.yml` |
| 4. Select | Draws the same number of sentences for every language | `select-jql-language-corpus.yml` |
| 5. Treat | Removes sentences that may hold personal data | same workflow |
| 6. Publish | Sends the result to Hugging Face, only when asked | `publish-jql-language-corpus-to-hf.yml` |
| 7. Scan | Looks for names and phone numbers in the published files | `pii-scan.yml` |

Each of the steps 1 to 5 starts the next one when it succeeds. Sentences in other languages, the label `other`, are
collected by a separate workflow, `out-of-scope-corpus.yml`.

## 1. Collect

- Every build starts from the sources, never from the files of an earlier build. Only a retry of the same run can reuse
  what that run has already collected.
- Every source has the same target for each language: 20,000 sentences in the `release` profile, 30,000 in
  `release-40k`. A source that has less gives all it has, and the shortfall is reported.
- No source is limited to a list of languages. A language is missing from a source only when the source does not have
  it: Common Voice 22 has no Croatian.
- Filters for quality, length and personal data apply before the target is counted.
- The version, address, licence and file hashes of each source are recorded, with the origin of each sentence.

## 2. Gather

In this order:
1. Text is normalised (Unicode NFC, spaces) and damaged encoding is repaired.
2. Sentences outside the limits of length, script and quality are dropped, and so are those with personal data.
3. Language identifiers drop sentences filed under the wrong language. They never give a sentence its label. The
   three checks are described in the [configuration](configuration.md#language-checks).
4. Sentences on the [exclusion list](source-exclusion-registry.md) are dropped, with the rest of their document.
5. Duplicates within a language are reduced to one. **A text found under several languages is removed from all of
   them**: no language wins by coming first.

## 3. Score

Each candidate gets a score of educational value from three models, the Gemma, Mistral and Llama heads of
[JQL-Edu](https://arxiv.org/abs/2505.22232), on the Snowflake Arctic Embed M v2.0 embedding.

- Every candidate is scored by all three. Sampling is not allowed.
- The scores of each model are put on the same scale over all languages and sources together. The consensus is their
  mean, less half of their standard deviation: candidates the three models disagree on rank lower.
- **The lowest quarter is removed, over the whole pool**, not per language or per source.
- The models were not trained on Arabic, Japanese, Korean, Chinese, Bokmål and Nynorsk. These are scored like the
  others and marked as such.

The score says nothing about language, truth, privacy or rights. It is used here only: it plays no part in the selection.

## 4. Select

Each language gets two pools of equal size, drawn at random without replacement:

| Profile | First pool | Second pool | Per language |
|---|---:|---:|---:|
| `test` | 10 | 10 | 20 |
| `debug` | 1,000 | 1,000 | 2,000 |
| `release` | 15,000 | 15,000 | 30,000 |
| `release-40k` | 20,000 | 20,000 | 40,000 |

- **First pool:** the same share for each source, then for each part of a source. What a source cannot supply is shared
  among the others.
- **Second pool:** in proportion to what is left in each source after the first pool.

The build stops if a language cannot fill its pools. It never pads. With `release-40k`, 30,000 sentences per language are
published as the main set and 10,000 as the extra set, and [languages that are easily confused](near-languages.md) get
more sentences, for training only.

A local build of the `test` profile keeps more sentences than this table: see [the guide](routes.md#b-a-clone-without-github).

## 5. Treat, publish, scan

[Privacy treatment](privacy-post-treatment.md) removes whole sentences and does not replace them, so the published
languages have slightly different sizes. A build never publishes by itself: `langid32 dataset publish` does, after you
have looked at the result. The dataset card and `ATTRIBUTION.md` are written from the data being published
(`corpus/release_documents.py`). Publication stops if a source has no attribution, if a file differs from the one that
was treated, or if a sentence excluded by hand is present.

## Rules for the files on GitHub

The repository is public, so anyone logged in to GitHub can download the files a workflow keeps.

- **Text is uploaded only encrypted** (AES-256-GCM, `ci/checkpoint.py`). The [keys](routes.md#keys-and-encrypted-files)
  are never committed, printed or uploaded.
- Files in clear hold counts, hashes, identifiers and scores only. Logs never print a sentence.
- Decrypted text is deleted from the machine at the end of each job.
- Files passed between steps are kept 7 days, results 30 days.

## Starting a build on GitHub

The pipeline has one trigger: a commit to `main` that changes `pipeline-trigger.json` and nothing else.
`langid32 dataset build` writes that commit. The file holds the hashes of the chosen profile, of the source register and
of this page. The first job stops the build when they differ from the files on `main`, so changing any of the three
cancels an older trigger. Changes to code or documentation never start a build.

A job on GitHub stops after six hours. Collection has 330 minutes in all. Scoring is cut into 256 parts, shared by up
to 20 machines; a part that is too slow is given to another machine, and the parts are joined only when all are there.
