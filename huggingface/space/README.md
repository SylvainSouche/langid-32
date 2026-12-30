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
  - SylvainSouche/langid-32-b2
short_description: Which languages are in your text? Scores as you type
hf_oauth: true
hf_oauth_scopes:
  - gated-repos
---

# langid-32 live

Type a text and see the score of each of 34 languages, of "other or unclear" and of 8 close languages, as you type.

Choose the model in the list: [A2](https://huggingface.co/SylvainSouche/langid-32-a2), the fastest, or
[B2](https://huggingface.co/SylvainSouche/langid-32-b2), the most accurate. Both run in your browser, in their 8-bit version:
your text is not sent anywhere. The models are gated, so the page asks you to sign in to Hugging Face and downloads them with
your own access; each has its own conditions to accept, once. The page only asks for the right to read gated repositories you
have access to, and forgets it when you close the tab.

`model.js` does the same calculation as `runtime.py` in the [GitHub project](https://github.com/SylvainSouche/langid-32): both
name the same languages on 20,000 test texts with A2, and on 4,000 with B2.
