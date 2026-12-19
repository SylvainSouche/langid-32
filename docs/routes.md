# Three ways to work with langid-32

One command, `langid32`, does the work in all three. It asks before it starts a build or publishes.

| | You | Dataset | Models |
|---|---|---|---|
| **A** | own the GitHub repository | built on GitHub, published to your Hugging Face account | trained on your computer |
| **B** | clone it, no GitHub account needed | downloaded from Hugging Face, or built on your computer | trained on your computer |
| **C** | fork it | as A, on your fork and your Hugging Face account | as A |

Install, in a clone, with Python 3.12:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e ".[train]"
```

## A. Your repository

Once, to check the keys and the Hugging Face token (it changes nothing that is already set):

```sh
langid32 setup
```

Then, for each new dataset:

```sh
langid32 dataset build
langid32 dataset status
langid32 dataset fetch
langid32 train
langid32 dataset publish
```

- **build** starts the pipeline on GitHub, with the version of the code that is on `main`. For the 34
  languages it adds one commit to `main`, which changes `pipeline-trigger.json` only. The last full build
  took about 5½ hours. `--profile debug` makes a small one.
- **fetch** downloads the build and decrypts it on your computer, so you can look at it or train on it first.
- **publish** sends the last build to Hugging Face. A build never publishes by itself.
- **train** shows the models and asks which ones to train. `langid32 train a2` does not ask.

The commands need [`gh`](https://cli.github.com), logged in with `gh auth login`.

## B. A clone, without GitHub

```sh
langid32 dataset download
langid32 train
```

To build the dataset yourself instead of downloading it:

```sh
pip install -e ".[train,build]"
langid32 dataset build --where local --profile test
```

`test` is a trial with up to 600 sentences per language, enough for a toy model. `debug` takes 2,000, `release` 30,000 and `release-40k`
40,000. After a stop, the same command continues where it was.

A full build takes more than two days on one processor: see the [limits](#limits).

## C. A fork

1. Fork the repository on GitHub, as a public repository, and clone your fork.
2. Open the **Actions** tab of the fork and accept the workflows: GitHub keeps them off in a new fork.
3. Create a Hugging Face dataset, and a token with write access.
4. Run the setup in your clone:

```sh
langid32 setup --dataset <your account>/<your dataset> --contact <your address>
```

Then do as in A. The setup saves the [keys](#keys-and-encrypted-files) on your fork. Your dataset card
has your addresses, and credits this project and every source.

## Keys and encrypted files

The files a public repository makes on GitHub can be downloaded by anyone who is logged in. Before
publication they are therefore encrypted (AES-256-GCM). `langid32 setup` makes the keys: nobody has to
invent or copy one.

| Name on GitHub | What it does | Where else it is |
|---|---|---|
| `LANGID32_CHECKPOINT_KEY` (secret) | protects the files passed from one step to the next | nowhere: only GitHub needs it |
| `EXPORT_LANGID32_LEY` (secret) | protects the finished build, which you can open | on your computer, in `~/.langid32.key` |
| `HF_TOKEN` (secret) | publishes to your Hugging Face account; `gh` asks for it and does not show it | your Hugging Face account |
| `HF_DATASET_REPO` (variable) | where to publish | |
| `LANGID32_CONTACT` (variable) | address for removal requests, printed on the card | |

**Download and decrypt a build**, to look at it or train on it before publishing, or without publishing:

```sh
langid32 dataset fetch
```

It takes the last build, opens it with `~/.langid32.key` and writes it in `datasets/build-<run>/`, laid out
as on Hugging Face.

**On a second computer**, copy `~/.langid32.key` there by a safe way, or put its content in the environment
variable `EXPORT_LANGID32_LEY`. GitHub never shows a secret again, so it cannot be read back from there.

**Key lost, or shared by mistake:**

```sh
langid32 setup --new-export-key
```

Builds made with the old key can then no longer be fetched, and their 34 languages can no longer be
published. Publish them before the change, or build again. If the old key was shared, also delete the old
builds on GitHub: whoever has that key can open them until they expire.

Never put a key in a file of the repository, in an issue or in a log.

**By hand**, without `langid32 setup`. Each key is a random text of 32 characters or more:

```sh
(umask 077; python -c "import secrets; print(secrets.token_urlsafe(48))" > ~/.langid32.key)
gh secret set EXPORT_LANGID32_LEY --repo <you>/langid-32 < ~/.langid32.key
python -c "import secrets; print(secrets.token_urlsafe(48))" | gh secret set LANGID32_CHECKPOINT_KEY --repo <you>/langid-32
gh secret set HF_TOKEN --repo <you>/langid-32
```

and to open a file:

```sh
gh run download <run> --repo <you>/langid-32 --name langid-32-selected-corpus-encrypted --dir encrypted
mkdir opened
EXPORT_LANGID32_LEY="$(cat ~/.langid32.key)" python ci/checkpoint.py unpack --key-env EXPORT_LANGID32_LEY \
  --archive encrypted/selected-corpus.bin --root opened
```

## Choosing and changing a model

`langid32 models` lists them. Their settings are in [`config/models.toml`](../config/models.toml): change
them there, or for one training with `--set`.

For each model the command prepares the training files (once for each dataset), trains, makes an 8-bit
copy, scores both on the test and exports them for the runtime, which needs NumPy only. The result is in
`models/<model>-<dataset>/`:

| File | |
|---|---|
| `a2.l32`, `a2-int8.l32` | the model to use, full and 8-bit |
| `test-report.md`, `test-report-int8.md` | its results on the test |
| `training/`, or `step-1/` and `step-2/` | training files, to continue from |

## Examples

**A quick trial, to see that everything works.** A toy model, not a useful one:

```sh
langid32 dataset download
langid32 train a1 --set max-epochs=2 --set max-train-per-language=300 --name trial
```

**Identify a language** with a trained model:

```python
from langid32.runtime import LanguageIdentifier

model = LanguageIdentifier("models/trial/a1-int8.l32")
print(model.detect(["Où est la gare ?", "Gdje je kolodvor?"]))
```

**A smaller A2**, next to the standard one:

```sh
langid32 train a2
langid32 train a2 --set hidden-dimension=256 --name a2-smaller
```

**See the steps before starting hours of work:**

```sh
langid32 train b2 --dry-run
```

**Train on a new build before publishing it**, then publish:

```sh
langid32 dataset build --profile release-40k
langid32 dataset status
langid32 dataset fetch
langid32 train a2
langid32 dataset publish
```

**Build again only the other languages**, then publish only them:

```sh
langid32 dataset build --part out_of_scope
langid32 dataset publish --part out_of_scope
```

**Use an earlier version of the dataset**, or someone else's:

```sh
langid32 dataset download --revision <commit>
langid32 dataset download --repo <account>/<dataset>
```

**A model of your own, kept in the settings.** Add to `config/models.toml`, then `langid32 train tiny`:

```toml
[model.tiny]
about = "half the memory of a1"
route = "a1"
[model.tiny.settings]
ngram-buckets = 32768
[[model.tiny.step]]
stop-metric = "macro_f1"
```

**Change how many sentences near languages get**, or add one: edit `config/near-languages.toml`
([how](near-languages.md)).

**Change a source or a filter**, in your repository or your fork: edit `config/langid32-40k.toml`, push it to
`main`, then `langid32 dataset build`. The card of the new dataset describes the new settings by itself. A
source that is not yet in `config/sources.toml` needs its licence and attribution there, or the
publication stops.

## Limits

**Building**

- **Time on one computer.** The slowest step scores the quality of every candidate sentence, about 4
  million in the last full build. GitHub shared them between 20 machines and took about 2½ hours for this
  step, 5½ hours in all. One processor scores 3 to 40 sentences per second: that is what two of GitHub's
  machines did with the same sentences. The full build therefore takes from one day to two weeks on a
  processor. A graphics card is used when there is one; its speed has not been measured.
- **Checked at small scale only.** The `test` profile (about 500 sentences per language) was built, then
  used to train a small A1, on a clean GitHub machine: 2 to 2½ hours to collect the sources, then 25 minutes
  with a fast processor, or about 4½ hours with a slow one. The full build has not been run on one computer.
- **Space and downloads.** A local build downloads the sources in full, whatever the profile. The `test`
  profile took 23 GB, kept in `builds/` until you delete it; a full build needs more.
- **A source can be down.** It is set aside and tried again after the others. If it still fails, the build
  stops there: run the same command later, and it continues from that source.
- **Python versions.** The scoring step needs Python 3.11 and fixed versions of its tools. The command
  makes a separate environment for it, with [`uv`](https://docs.astral.sh/uv) or an installed Python 3.11.
- **One build at a time** on a repository: the command refuses a second one.
- **On GitHub, the code of `main` is used**, not the changes in your folder: push them first.
- **The smallest build on GitHub is `debug`**; `test` is for a local build.

**Results**

- **Two builds do not give the same sentences**: see [what changes from one run to the next](reproducibility.md).
- **Files of a build are kept 30 days** on GitHub. Publish or fetch it before, or build again.
- **Even text lengths.** They [need long passages](text-lengths.md) that are not in the published dataset. A
  local build collects them with `--even-lengths`. A training from a downloaded or fetched dataset does
  without.
- **Other languages missing from a build.** `fetch` then takes those of the published dataset, and says so.

**Training**

- **The command trains on your computer only.** The repository also has a workflow that trains on GitHub,
  started by hand in the Actions tab. Those machines have no graphics card and stop after six hours, and
  it uses the settings of `config/langid32.toml`, not the models of `config/models.toml`.
- **The 34 languages are fixed** in the settings and the tests. Adding one is more than a change of setting.
- **Other names for settings.** `--set` takes the options of `langid32-train`; `langid32-train --help` lists them.
