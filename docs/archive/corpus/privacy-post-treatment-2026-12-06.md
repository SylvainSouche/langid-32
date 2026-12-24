> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Privacy post-treatment of selected language Parquets

The selection export now has a mandatory, row-level privacy post-treatment. It runs after two-pool selection and before the export archive is encrypted. The same script can be run against an already-created encrypted export using the dedicated post-treatment workflow.

A complete Parquet row is removed when its sentence contains any of the following:

- An at-sign token matching `@[A-Za-z0-9_-]{2,}` (emails and social handles).
- Four or more consecutive digits.
- A phone-like numeric sequence containing at least seven digits, including common international prefixes and separators.
- A recognized postal-code format, including common UK, US, Canadian, Japanese-style and other numeric postal forms.

The four-consecutive-digit rule is intentionally broad: years, dates and other legitimate numeric references are removed too. This is the requested conservative policy, not semantic PII detection.

The script preserves retained rows and their original `id` values; it never edits or redacts sentence text. The treatment manifest records input/output counts, rejection counts by reason, removed row IDs and output file hashes. It contains no sentence text. When `--suppressed-output-dir` is supplied, the script also writes one Parquet per language containing the complete excluded rows plus a `suppression_reasons` column, and a separate metadata manifest with hashes and counts.

The treatment does not top up the corpus. Per-language outputs are therefore smaller than or equal to their pre-treatment Parquets. There is no padding, replacement sampling or silent restoration to 30,000 rows. If future release requirements demand a fixed count, the clean candidate pool must be filtered before selection and the selection rerun from that pool.

Workflow: the [selection workflow](../../../.github/workflows/select-jql-language-corpus.yml) runs this script on every export before encryption, with `config/privacy-manual-exclusions.json`, and uploads the removed rows separately (encrypted) for curator review.

Suppressed-row Parquets may contain personal or sensitive information. They are encrypted separately with `EXPORT_LANGID32_LEY` and uploaded only as the restricted Actions artifact `langid-32-suppressed-rows-encrypted` for manual review. They are never included in the Hugging Face publication allowlist. The retained corpus is separately encrypted and is the only content eligible for publication. Before uploading, the publish workflow re-checks each Parquet's hash against the treatment manifest and fails if any manually excluded row id is present. After every publication the `PII scan published language corpus` workflow scans the published files again.
