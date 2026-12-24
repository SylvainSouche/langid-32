# Privacy treatment

After selection and before anything is kept for publication, `corpus/post_treat_jql_corpus.py` removes every sentence
that contains one of these:

- an `@` followed by a name of two characters or more (`@[A-Za-z0-9_-]{2,}`): email addresses and account names;
- an email address with spaces around the `@`, or spelled out;
- a self-introduction followed by a name, such as "My name is …";
- four digits or more in a row;
- a number that looks like a phone number: seven digits or more, with the usual prefixes and separators;
- a postal code in a known format.

The rule on four digits is broad on purpose: it also removes years and dates. It recognises patterns, not people, and
does not prove that a text is anonymous.

**Whole sentences are removed.** None is edited or masked, and none is replaced: a language can end up with fewer
sentences than were selected.

**What is recorded.** The manifest gives the number of sentences removed for each reason, their identifiers and the
hashes of the files, without any text. The removed sentences are encrypted apart, with `EXPORT_LANGID32_LEY`, for the
curator to review. They are never published.

**Other checks.** The same kinds of filters also apply when sentences are collected and gathered. Sentences can be
excluded by hand in `config/privacy-manual-exclusions.json`, and publication stops if one of them is present. After each
publication, the workflow *PII scan published language corpus* reads the published files again.

To have a text removed, see [notice and takedown](notice-and-takedown.md).
