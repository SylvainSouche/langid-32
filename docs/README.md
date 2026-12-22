# Documentation index

<!-- objective: copy of docs/objective.md -->
**Objective.** Produce language identification models with a reproducible, automatic process. The
[GitHub project](https://github.com/SylvainSouche/langid-32) provides the tools, the platform that
curates the text, and the definitions of the sources and of the pipeline. From these it produces both
the [datasets](https://huggingface.co/datasets/SylvainSouche/langid-32) and the
[models](https://github.com/SylvainSouche/langid-32/blob/main/docs/models/README.md).

You can use it in three ways:
- **the GitHub project**, to produce your own datasets and models;
- **the datasets**, for any use you see fit;
- **the models**, to identify languages.
<!-- /objective -->

- [Three ways to work with the project](routes.md): the `langid32` command
- [What changes from one run to the next](reproducibility.md)

## Corpus creation
- [Pipeline contract](pipeline-contract.md): stage order and acceptance rules
- [Source register](source-register.md), [attribution](source-attribution-register.md), [exclusions](source-exclusion-registry.md), [catalogue](source-catalogue-matrix.md), [corpus inventory](corpus-inventory.md), [FineWeb2](fineweb2-inventory.md), [source inventory files](source-inventory/README.md)
- [Corpus policy v6](corpus-policy-v6.md), [JQL scoring](jql-edu-annotation.md), [selection](jql-language-selection.md)
- [Privacy treatment](privacy-post-treatment.md), [web-text controls](web-text-release-controls.md), [licensing](huggingface-licensing.md), [terms of use](terms-of-use.md), [notice and takedown](notice-and-takedown.md)
- [Draft dataset card](huggingface-dataset-card.md)

## Training
- [Training pipeline](training-pipeline.md)
- [Sentences valid in several languages](shared-labels.md): an option for Croatian, Bosnian and Serbian
- [Model routes](model-design.md) and [model documentation](models/README.md)

## Evaluation
- [Evaluation policy](evaluation-policy.md)
- [Objectives](models/objectives.md), [results](models/results.md), [comparison with other tools](models/landscape.md), [synthesis](models/synthesis.md)
- [Benchmark report](https://github.com/SylvainSouche/langid-32/tree/benchmark-results): all models on all tests, with a page per model ([how to rebuild it](../evaluation/README.md#benchmark-report))
- [First-round result files](results/)

## Shared and CI
- [Configuration](configuration.md): the settings of every stage
- [Public artifact policy](public-repository-artifact-policy.md)

## Historical
Kept for traceability; their figures and script paths are out of date.
- [README before the split](archive/readme-2026-12-14.md)
- [Candidate audit v4](candidate-audit-v4.md), [v5](candidate-audit-v5.md), [corpus status of 17 November](corpus-status-2026-11-17.md)
- [FineWeb inventory](fineweb-inventory.md), [34k JQL sample](jql-assessment-34k.md)
- [Leipzig API audit](leipzig-rest-api-audit-2026-11-18.md), [integration preflight](integration-preflight-2026-11-18.md), [source literature](source-literature-and-quote-register-2026-11-18.md)
