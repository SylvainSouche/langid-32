---
title: langid-32 live
emoji: 🌍
colorFrom: blue
colorTo: gray
sdk: static
app_file: index.html
license: mit
models:
  - SylvainSouche/langid-32-a2
short_description: Which languages are in your text? Scores as you type
hf_oauth: true
hf_oauth_scopes:
  - gated-repos
---

# langid-32 live

Type a text and see the score of each of 34 languages, of "other or unclear" and of 8 close languages, as you type.

[langid-32 A2](https://huggingface.co/SylvainSouche/langid-32-a2) runs in your browser, in its 8-bit version: your text is not
sent anywhere. The model is gated, so the page asks you to sign in to Hugging Face and downloads the model with your own
access. It only asks for the right to read gated repositories you have access to, and forgets it when you close the tab.

`model.js` does the same calculation as `runtime.py` in the [GitHub project](https://github.com/SylvainSouche/langid-32): on
20,000 test texts, both name the same languages.
