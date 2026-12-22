# Word lists

`hr-bs-sr.json` lists 25,962 word forms that are not used in all of Croatian (`hr`), Bosnian (`bs`), Serbian in Latin
script (`sr`) and Montenegrin (`me`), each with the languages it fits: `"uslov": "bs+sr+me"`. It is read by the option
`[training.shared_labels]` ([documentation](../../docs/shared-labels.md)).

A word is listed because usage shows it: it is much rarer in the parliament debates and on the national websites of the
language it rules out. Names of people and national institutions are left out.

| Source | Used for | Licence |
|---|---|---|
| ParlaMint 5.0: parliaments of Croatia, Bosnia and Herzegovina, Serbia | word frequencies | CC BY 4.0 |
| CLASSLA-web 2.0: .hr, .ba, .rs and .me websites | word frequencies | CC0 |
| hrLex 1.3, srLex 1.3 | word forms and web frequencies | CC BY-SA 4.0 |
| Wiktionary; Croatian Wikibooks (differential dictionary); English and Serbo-Croatian Wikipedia (comparison tables) | which words are a matter of language, not of topic | CC BY-SA |
| Rječnik bosanskog jezika (Institut za jezik, Sarajevo); Pravopis crnogorskoga jezika (Podgorica, 2009) | checking that a word exists; not reproduced | – |
| Sag69/bosnian-dataset | checking that a word exists | MIT |

The list is distributed under CC BY-SA 4.0. The scripts that make it are `corpus/exyu_*.py`.
