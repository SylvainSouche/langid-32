> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Near languages and corpus sizes

Some languages are easily taken for one another: Bokmål and Danish, Croatian and Bosnian, Spanish and
Galician. They need more sentences than the others, and the close languages outside the 34 need as many
as ours, or the model learns them badly and calls them ours.

[`config/near-languages.toml`](../../../config/near-languages.toml) lists these groups and the number of
sentences of each member. It is the only place where these sizes are set.

```toml
[group.iberian.ours]
es = 60000
[group.iberian.outside]
glg_Latn = { sentences = 45000, every_epoch = true, tested = 400 }
ext_Latn = 4000
```

| Setting | Meaning |
|---|---|
| `ours` | Languages of the 34. Sentences at final selection; never under the size of the profile (40,000 in `release-40k`) |
| `outside` | Languages that must be answered `other`. Sentences that passed every check |
| `every_epoch` | All its training sentences are used at each pass over the data, as for our languages. Otherwise they share the sample of 160,000 other-language sentences (`training.out_of_scope.max_rows_per_epoch`) |
| `tested` | At most this many sentences in validation, and as many in the test |

## What follows this file

- **Selection.** Every language first gets the 40,000 of the profile, drawn as before. The rest comes
  at random from the candidates left over and is used for training only: the test does not change. If
  too few candidates are left, all are taken and `selection-manifest.json` gives the missing number.
  Only the `release-40k` profile uses the file: `[near_languages]` in `config/langid32-40k.toml`.
- **Collection of the other languages.** Same filters for all. A language with several `sources` in
  `config/out-of-scope.toml` asks each one for the same number; what one cannot supply is asked from the next.
- **Training.** `every_epoch` applies to every model, unless `other-always` is given for one training.
- **Dataset card.** The sizes in the card come from the manifests of the run.

Larger sizes make training longer. With those of 17 December 2026, one pass over the data reads about a
third more sentences than in round 15, and other languages are about 29% of them instead of 20%
(estimated from the sentences round 15 kept at each step).

## Change a size, a member or a group

1. Edit the file. To add a language outside the 34, first describe it in `config/out-of-scope.toml`
   with `group = "neighbour"`.
2. Check the sizes against the candidates of an earlier selection:
   `python -m langid32.common.near_languages --candidates <selection-manifest.json>`
3. Push, then start the two workflows on that branch. *Select two-pool JQL language corpus* draws our
   languages from candidates already scored. *Material for even text lengths* collects the others, and
   checks the selection named in `selection_run_id` for sentences in another language. Neither publishes.

Mistakes stop the build at once: a language in two groups, a neighbour without a group, a size under
the profile's.

How a model separates the members of a group (`clusters` in `config/models.toml`) and the measures of
the evaluation are set elsewhere and do not depend on these sizes.
