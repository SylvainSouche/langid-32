# Documentation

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

**Start here:** [three ways to work with the project](routes.md), with the `langid32` command.

## The dataset
- [How it is built](pipeline-contract.md): the steps and their rules
- [Sources](source-register.md): in use, and examined but not used
- [Languages that are easily confused](near-languages.md) and [lengths of the texts](text-lengths.md)
- [Privacy treatment](privacy-post-treatment.md) and [sentences excluded by hand](source-exclusion-registry.md)
- [Licensing](huggingface-licensing.md), [terms of use](terms-of-use.md), [notice and takedown](notice-and-takedown.md)

## The models
- [Overview](models/README.md), [objectives](models/objectives.md), [design](models/design.md), [results](models/results.md)
- [Existing identifiers](models/landscape.md) and how they compare; [references](models/references.md)
- [Training](training-pipeline.md), and the option for [sentences valid in several languages](shared-labels.md)
- [Evaluation policy](evaluation-policy.md): how the models are judged
- [Finding where each language is](split-languages.md) in a long or mixed text

## Running the project
- [Configuration](configuration.md): every setting
- [What changes from one run to the next](reproducibility.md)
- [Task runner](tasks.md), for trainings on several machines

## Archive
[How the project got here](archive/README.md): earlier versions, trials and measurements. Not needed to use the project.
