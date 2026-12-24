# References

Works cited by the model documents. Each entry says what this project takes from it.

## Language identification: method lineage

- **[Cavnar1994]** W. B. Cavnar, J. M. Trenkle. *N-Gram-Based Text Categorization*.
  SDAIR 1994. Character n-gram profiles for language identification; the starting point of
  the character n-gram routes (A1, A2).
- **[Dunning1994]** T. Dunning. *Statistical Identification of Language*. Technical report
  MCCS-94-273, New Mexico State University, 1994. Byte/character n-gram Markov models; shows
  that very short strings can be identified from character statistics alone.
- **[Baldwin2010]** T. Baldwin, M. Lui. *Language Identification: The Long and the Short of
  the Matter*. NAACL 2010. Accuracy falls sharply on short texts and with many close
  languages; the reason short text and close pairs are reported separately here.
- **[Lui2012]** M. Lui, T. Baldwin. *langid.py: An Off-the-shelf Language Identification
  Tool*. ACL 2012 (system demonstrations). Naive Bayes over byte n-grams selected for
  cross-domain stability; a baseline and the "off-the-shelf, multi-domain" goal.
- **[Lui2014]** M. Lui, J. H. Lau, T. Baldwin. *Automatic Detection and Language
  Identification of Multilingual Documents*. TACL 2, 2014. Identifies the set of languages
  in a document and their shares; the precedent for predicting language presence rather
  than one label.
- **[Jauhiainen2019]** T. Jauhiainen, M. Lui, M. Zampieri, T. Baldwin, K. Lindén.
  *Automatic Language Identification in Texts: A Survey*. JAIR 65, 2019. Survey of methods,
  features and evaluation practice.
- **[Joulin2017]** A. Joulin, E. Grave, P. Bojanowski, T. Mikolov. *Bag of Tricks for
  Efficient Text Classification*. EACL 2017. fastText: averaged word and character n-gram
  embeddings with a linear classifier; the architecture of lid.176, GlotLID, OpenLID and
  NLLB-LID, and the closest relative of A2.
- **[Joulin2016zip]** A. Joulin, E. Grave, P. Bojanowski, M. Douze, H. Jégou, T. Mikolov.
  *FastText.zip: Compressing Text Classification Models*. arXiv:1612.03651, 2016. Product
  quantisation and vocabulary pruning; the technique behind `lid.176.ftz` (under 1 MB,
  against 131 MB for `lid.176.bin`) and the reference for compressing A1/A2.
- **[Weinberger2009]** K. Weinberger, A. Dasgupta, J. Langford, A. Smola, J. Attenberg.
  *Feature Hashing for Large Scale Multitask Learning*. ICML 2009. The hashing trick used by
  A1 and A2 (fixed-size feature space, no vocabulary file).
- **[Zhang2018]** Y. Zhang, J. Riesa, D. Gillick, A. Bakalov, J. Baldridge, D. Weiss.
  *A Fast, Compact, Accurate Model for Language Identification of Codemixed Text*.
  EMNLP 2018. CMX: hashed character n-gram embeddings, a small feed-forward network, built
  for mixed-language text with a small footprint; the closest published precursor of A2's
  design and of the "small and mix-aware" goal. Shares its approach with Google's CLD3.
- **[CLD2]** D. Sites. *Compact Language Detector 2*. Google, 2013, open-source library
  (no paper). Quadgram tables compiled into C++; reports up to three languages with text
  shares. A baseline and the speed reference.
- **[TinyLD]** Kevin Destrem. *TinyLD*. Open-source JavaScript library, MIT (no paper).
  <https://github.com/komodojp/tinyld>
- **[ELD]** Nito T.M. *Efficient Language Detector (Nito-ELD)*, JavaScript version. Open-source library, Apache-2.0
  (no paper). <https://github.com/nitotm/efficient-language-detector-js>
- **[CLD3]** Google. *Compact Language Detector v3*. Open-source library, 2016 (no paper).
  Embeddings of hashed character n-grams fed to a small feed-forward network; the model is
  compiled into the library. Measured through the `gcld3` binding, built on a
  separate machine because it has no wheels for current Python (`src/langid32/common/cld3_remote.py`).

## Recent large-coverage identifiers (baselines)

- **[NLLB2022]** NLLB Team. *No Language Left Behind: Scaling Human-Centered Machine
  Translation*. arXiv:2207.04672, 2022. Includes the 218-language fastText identifier
  (NLLB-LID), released under CC BY-NC 4.0.
- **[Burchell2023]** L. Burchell, A. Birch, N. Bogoychev, K. Heafield. *An Open Dataset and
  Model for Language Identification*. ACL 2023. OpenLID (v1/v2): an audited open training
  set and a fastText model for about 200 languages.
- **[Kargaran2023]** A. H. Kargaran, A. Imani, F. Yvon, H. Schütze. *GlotLID: Language
  Identification for Low-Resource Languages*. Findings of EMNLP 2023. fastText model for
  about 2,000 language varieties; the strongest single-language baseline here.
- **[Fedorova2026]** M. Fedorova et al. *OpenLID-v3: Improving the Precision of Closely
  Related Language Identification – An Experience Report*. VarDial 2026,
  [ACL Anthology 2026.vardial-1.23](https://aclanthology.org/2026.vardial-1.23),
  [arXiv:2602.13139](https://arxiv.org/abs/2602.13139). Extends OpenLID-v2 for close
  groups (BCMS, Scandinavian) with a "not a language" class; argues FLORES+ is not enough
  to evaluate close-language identification. Used in the corpus's Bokmål/Nynorsk check.
- **[Lingua]** P. M. Stahl. *Lingua*. Open-source library, version 2.x (no paper).
  Rule-based filters plus n-gram models up to 5-grams for 75 languages.

## Close languages and mixed text

- **[Haas2021]** R. Haas, L. Derczynski. *Discriminating Between Similar Nordic Languages*.
  VarDial 2021. Danish, Swedish, Bokmål, Nynorsk, Faroese and Icelandic; shows the Nordic
  group needs dedicated evaluation.
- **[Fedorova2025]** M. Fedorova et al. *Multi-label Scandinavian Language Identification
  (SLIDE)*. [arXiv:2502.06692](https://arxiv.org/abs/2502.06692), 2025. Multi-label
  identification for da/nb/nn/sv, because one sentence can be valid in several of them;
  the SLIDE-fast model is used in the corpus's Bokmål/Nynorsk check.
- **[Burchell2024]** L. Burchell, A. Birch, R. Thompson, K. Heafield. *Code-Switched
  Language Identification is Harder Than You Think*. EACL 2024,
  [2024.eacl-long.38](https://aclanthology.org/2024.eacl-long.38). Reformulates
  identification of mixed text as sentence-level multi-label tagging and finds current
  tools inadequate; the closest recent statement of this project's multi-label target.

## Neural architecture and training

- **[Vaswani2017]** A. Vaswani et al. *Attention Is All You Need*. NeurIPS 2017. The
  Transformer encoder used by route B.
- **[Xiong2020]** R. Xiong et al. *On Layer Normalization in the Transformer
  Architecture*. ICML 2020. Pre-LayerNorm blocks, which train stably without long warm-up;
  route B uses them.
- **[Xue2022]** L. Xue et al. *ByT5: Towards a Token-Free Future with Pre-trained
  Byte-to-Byte Models*. TACL 10, 2022. Byte-level input instead of a tokeniser; route B
  reads raw UTF-8 bytes for the same reason (no vocabulary, every script covered).
- **[Clark2022]** J. H. Clark, D. Garrette, I. Turc, J. Wieting. *CANINE: Pre-training an
  Efficient Tokenization-Free Encoder for Language Representation*. TACL 10, 2022.
  Character-level encoder without tokenisation; another precedent for route B.
- **[Guo2017]** C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger. *On Calibration of Modern
  Neural Networks*. ICML 2017. Calibration error, which the test report measures.

## Compression and deployment

- **[Hinton2015]** G. Hinton, O. Vinyals, J. Dean. *Distilling the Knowledge in a Neural
  Network*. arXiv:1503.02531, 2015. Distillation from a larger model into a smaller one.
- **[Jacob2018]** B. Jacob et al. *Quantization and Training of Neural Networks for
  Efficient Integer-Arithmetic-Only Inference*. CVPR 2018. 8-bit integer inference and
  quantisation-aware training.

## Evaluation data

- **[Goyal2022]** N. Goyal et al. *The Flores-101 Evaluation Benchmark for Low-Resource and
  Multilingual Machine Translation*. TACL 10, 2022; maintained as FLORES+ by the Open
  Language Data Initiative. Same sentences in every language; the out-of-corpus benchmark.
