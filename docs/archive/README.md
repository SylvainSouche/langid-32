# Archive: how the project got here

Earlier versions of the documentation, trials, audits and measurements. This is the material for an article on the work.
**It is not needed to use the project, and much of it no longer holds**: for today, see the [documentation](../README.md).

Each page is kept as it was, with a note at the top and its links repaired. Script paths are those of the time; a file that no longer exists is
marked, and can be found in the history of the repository. A date in a file
name is the date of that version.

## The story in order

| When (2026) | What happened | Where |
|---|---|---|
| November | First candidates for the dataset, and what their audits found | [audit v4](corpus/candidate-audit-v4.md), [audit v5](corpus/candidate-audit-v5.md), [status on 17 November](corpus/corpus-status-2026-11-17.md), [policy v6](corpus/corpus-policy-v6.md) |
| November | Search for sources: languages, licences, access | [source register](sources/source-register-2026-12-16.md), [literature and licence quotes](sources/source-literature-and-quote-register-2026-11-18.md), [inventory](sources/inventory/README.md) |
| November | First check of all sources together | [preflight](corpus/integration-preflight-2026-11-18.md) |
| Late November | Quality scores: a first sample, then every candidate | [first sample](corpus/jql-assessment-34k.md), [method](corpus/jql-edu-annotation.md), [selection](corpus/jql-language-selection.md) |
| Early December | Privacy treatment, and rules for files in a public repository | [privacy](corpus/privacy-post-treatment-2026-12-06.md), [public files](corpus/public-repository-artifact-policy.md), [web text](corpus/web-text-release-controls.md) |
| 6 December | First three models, compared with eight tools | [first round](models/first-round/README.md), [results](models/results-2026-12.md), [tools](models/landscape-2026-12.md) |
| 6–11 December | Training rounds 1 to 7: what changed, why, and what it gave | [history](models/history.md) |
| December | Rounds 1 to 13 in one page: what worked, and what stopped paying | [synthesis](models/synthesis.md) |
| December | Making the models lighter: ideas and trials | [evolution](models/evolution.md) |

## By theme

**Dataset** (`corpus/`): the pages above, and the full versions of the
[pipeline contract](corpus/pipeline-contract-2026-12-16.md), the [configuration](corpus/configuration-2026-12-22.md) and
[near languages](corpus/near-languages-2026-12-17.md); the [corpus inventory](corpus/corpus-inventory.md); a
[draft dataset card](corpus/huggingface-dataset-card.md); the [front page of 14 December](corpus/readme-2026-12-14.md).

**Sources** (`sources/`): [attributions](sources/source-attribution-register.md), [catalogue](sources/source-catalogue-matrix.md),
[FineWeb](sources/fineweb-inventory.md), [FineWeb-2](sources/fineweb2-inventory.md) and the
[Leipzig interface](sources/leipzig-rest-api-audit-2026-11-18.md).

**Models** (`models/`): the first [design](models/model-design.md) and its [reasons](models/routes.md); the
[objectives](models/objectives-2026-12.md) with how far each was allowed to move and the log of changes; the
[evaluation policy](models/evaluation-policy-2026-12-22.md) with the tuned limits it replaced; [training](models/training-pipeline-2026-12-16.md);
[text lengths](models/text-lengths-2026-12-16.md); [reproducibility](models/reproducibility-2026-12-16.md); the first
[overview](models/overview-2026-12-07.md); the first [page of the published model](models/a2-model-page-2026-12-24.md).

## Not written up yet

An article will need these, which no page tells as a story:

- **Rounds 8 to 13** have only their summary in the [synthesis](models/synthesis.md).
- **Rounds 14 to 18** have no account at all: the fixed decision rule in place of tuned limits, even text lengths, larger sizes for
  close languages, one score per close language, sentences with several right answers, and the first published model. The
  [merged pull requests](https://github.com/SylvainSouche/langid-32/pulls?q=is%3Apr+is%3Amerged) 31 to 40 describe the
  changes, and the [results page](https://github.com/SylvainSouche/langid-32/tree/benchmark-results) holds the comparison with other tools.
