# Sentences valid in several languages

"Dobar dan" is correct in Croatian, Bosnian and Serbian. A corpus files each sentence under one language, so a model
trained on it learns that a sentence is Croatian *or* Bosnian *or* Serbian, even when nothing in the text can tell. This
option gives such training sentences every language they fit. It is **off by default**.

## Switching it on

In the configuration file used for the build (`config/langid32.toml`, or the profile you train with):

```toml
[training.shared_labels]
enabled = true
```

| Where | What to run |
|---|---|
| On your computer | `langid32 train a2-shared` or `langid32 train b2-shared` |
| On GitHub | commit the setting on a branch, then run the workflow *Prepare dataset and train three language-ID routes* on that branch |

| Setting | Meaning |
|---|---|
| `enabled` | `true` applies everything below; `false` changes nothing at all |
| `words` | the word list: which of the languages each telling word fits |
| `sentences` | optional file of sentences found in several of the countries, added to training. Not published; empty by default |
| `neighbour_outputs` | close languages that get an output of their own. They are still answered "other" |
| `clusters` | groups of languages the model can name together |

## What it does

1. **Reads each Croatian, Bosnian and Latin-script Serbian sentence with the [word list](../config/word-lists/README.md).** Every
   telling word rules languages out: *tisuća* leaves Croatian only, *uslov* leaves Bosnian and Serbian. Without a telling word,
   the sentence fits all three.
2. **Labels it with every language left.** Croatian is one of our 34 languages; Bosnian and Serbian are "other". A sentence
   valid in Croatian and Serbian is labelled both Croatian and "other".
3. **Drops a training sentence filed under a language its words rule out**, such as a Serbian text on a Bosnian site.
4. **Trains the model to name several of these languages at once**, instead of choosing.

The test sentences are never relabelled or removed. When scoring, a second answer the list finds right is accepted, for every
model, with or without this option ([evaluation policy](evaluation-policy.md#1-what-the-models-predict)). Validation sentences are relabelled, so
validation scores with and without the option cannot be compared. The counts are in `dataset-manifest.json`, under `shared_labels`.

## Limits

- The list decides by usage. A word that Bosnian websites really use, such as *Europa* or *točka*, does not rule out Bosnian,
  even where a dictionary prefers another form.
- It reads words, not grammar: a sentence that differs only by its construction counts as valid in all three.
- An excerpt cut from a sentence for training keeps the sentence's labels, even if the telling word is cut off.
- Norwegian is not covered by the list: Bokmål and Nynorsk sentences keep the labels of their source.
