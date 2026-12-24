> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../README.md).

# Two-pool JQL language selection

**Status:** approved policy; implemented as a separate downstream GitHub Actions workflow.

The selection workflow consumes only the encrypted, globally bottom-quartile-pruned JQL pool from a successful scoring run. It does not rerun scoring, alter the JQL scores, or publish a public dataset. The selection step is separate from acquisition and JQL pruning so that the full candidate pool is assessed before any per-language sample is drawn.

## Profile targets

All selection limits live in the three TOML profiles. The same script and workflow are used for every profile; only configuration values change.

| Profile | First balanced pool | Second proportional pool | Total per language |
|---|---:|---:|---:|
| Test | 10 | 10 | 20 |
| Debug | 1,000 | 1,000 | 2,000 |
| Release | 15,000 | 15,000 | 30,000 |

There are 34 configured language labels. The test profile is a genuine end-to-end smoke test against the real successful scoring artifact, but emits only 20 rows per language.

## Pool 1: equal source-family allocation

For each language, allocate the first-pool target equally across the source families present in that language. Within each family, divide that family's allocation equally across its available categories/variants.

- The source column is the normalized source-family key.
- The source-variant column is the category/variant key within that family.
- If a family or variant does not have enough candidates, allocate its available capacity and redistribute the shortfall equally across the remaining eligible families/variants.
- Do not let a category with many rows receive a larger share merely because it has more candidates.

## Pool 2: proportional allocation from the actual remainder

After Pool 1 has been selected, calculate the remaining candidate count for every source-family/variant group. Allocate the second-pool target in proportion to those **post-Pool-1 remaining counts**, using largest-remainder rounding.

This is deliberately not proportional to the original candidate counts. Pool 1 changes the remaining population; the second allocation must use that changed population.

## Sampling contract

- Sample uniformly at random without replacement from each group.
- There is no JQL-score ranking, quality ranking, language subcategory preference, recency preference or other distinction during selection.
- A centrally configured seed makes the same input and policy reproducible.
- Fail closed if either pool cannot be filled for any language, if required input columns are missing, or if record IDs are duplicated/empty. Never silently underfill or pad.

## Outputs and privacy boundary

The action writes one Parquet file per language. Each row retains the candidate record and adds its pool, family and variant selection metadata. A machine-readable manifest records candidate counts, pool allocations, family/variant counts, file hashes, the input hash and source scoring run ID.

The Parquet files and manifest are packaged into the encrypted corpus checkpoint. Only the metadata-only manifest is uploaded separately in plaintext. Plaintext workspaces are removed in an always-run cleanup step. The encrypted artifact is not a public corpus release; manual privacy review remains mandatory before any external publication or redistribution.

## Workflow and verification

Workflow: [Select two-pool JQL language corpus](../../../.github/workflows/select-jql-language-corpus.yml).

The workflow validates that the source artifact belongs to the requested successful scoring run, downloads that exact artifact, decrypts the upstream scoring checkpoint with the LANGID32_CHECKPOINT_KEY secret, then encrypts the selected export with the separately managed EXPORT_LANGID32_LEY secret. The Hugging Face publisher decrypts only with EXPORT_LANGID32_LEY. This separation lets the export key be shared with the reviewer without rotating or exposing the upstream checkpoint key., runs the configured selection, verifies all 34 per-language row counts, encrypts the outputs and uploads the encrypted corpus plus metadata-only manifest.

The first end-to-end test-profile execution succeeded on 2026-12-04:
- Selection workflow run [47298560611](https://github.com/SylvainSouche/langid-32/actions/runs/47297787978).
- CI run [47298560622](https://github.com/SylvainSouche/langid-32/actions/runs/47297787908).
- Commit 599e55a5cc23fd65b0a25aac3f9c3fae8450b36f.
- 34 Parquet files represented in the manifest; 20 selected rows per language (680 total), split 10 + 10.
- Encrypted corpus and metadata-only manifest artifacts uploaded successfully.

The test profile validates the workflow and data path. It does not validate release-scale throughput or authorize public release.
