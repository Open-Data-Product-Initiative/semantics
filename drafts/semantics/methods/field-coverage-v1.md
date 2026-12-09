# ODPS field coverage method v1 — development proposal

> This is a proposed ODPS-specific method, not a published external standard or an approved ODPS release. The identifier `odps-field-coverage-v1-draft` identifies this method only within the accompanying development report profile; no permanent public method URI has been assigned.

## Scope and prerequisites

The method counts unique field paths in a declared scope. A report describes whether the scope is an observed sample, a complete schema, or a declared set, and identifies its path notation. An observed sample supports claims only about fields actually observed in that sample. It does not establish coverage of all possible records, all fields in a schema, or the whole data product.

Each field must have exactly one search status and one mapping status. The accompanying report also records ordered process phases, the context sources, disclosed or withheld inputs, and the results of searches and assessments at each phase. This is observable provenance, not a demand to disclose hidden model reasoning, raw payload values or credentials. `complete` means the implementation has completed the search it claims to assess without known failures or candidate truncation; it does not promise that a vocabulary contains every possible relevant concept. `partial`, `failed` and `notSearched` are not complete. Report a known candidate limit as `partial`, including when a service does not disclose whether more candidates exist. Do not turn a failed or unperformed search into a zero-candidate success.

`candidateCount` is the count of distinct concept URIs actually returned for a field across its search process, before any candidate details are omitted from the report; repeated appearances of the same URI count once. A per-search `candidateCount` is the analogous distinct count for that search. Neither is a claim about the total number of concepts that might exist in a source. Candidate details may contain a subset, but a selected mapping must identify a listed candidate. A field's mapping status is `proposed`, `accepted`, `rejected`, `unresolved`, or `notEvaluated`. These are field-level outcomes. `accepted` means an acceptance was recorded; it does not by itself identify an actor or prove human review. Use the separate optional review record when known.

## Common calculations

All values below are percentages on a 0–100 scale, rounded to the nearest integer with exact halves rounded upwards. In each report, publish the numerator, denominator, calculated value, and method identifier. For integers `n` and `d > 0`, the reported value is `floor((200*n + d) / (2*d))`.

1. **candidateCoverage**: denominator = the number of fields whose search status is `complete`; numerator = those fields with `candidateCount > 0`. It measures retrieval coverage, not semantic correctness or accepted mappings.
2. **mappingCoverage**: denominator = complete-search fields whose mapping status is not `notEvaluated`; numerator = those fields whose mapping status is `proposed` or `accepted`. It counts proposals as mappings and does not imply approval.
3. **acceptedCoverage**: the same denominator as `mappingCoverage`; numerator = those fields whose mapping status is `accepted`. It counts recorded acceptance, not automatically human review or semantic correctness.

A field excluded from a denominator is not a negative result. The three denominators can differ. Always inspect the field-level statuses and scope alongside a score; an apparently high percentage can cover only a small subset. If the denominator is zero, omit that metric rather than setting its value to zero. Do not silently change the denominator to all observed fields.

The four-field [example](../examples/assessment-report.json) has three complete searches and one partial search. Two complete fields have candidates, two have proposed or accepted mappings, and one has a recorded acceptance. The resulting percentages are 67, 67 and 33. The partial field is excluded from these denominators and remains visible in the field list.

## Relationship to ODPS assessment

This profile supplies a comparable retrieval/mapping count only when the scope, method and field-status rules are followed. The common `mappingCoverage` may be copied to ODPS `assessment.coverage` when the assessment uses this method and describes that it includes proposals; `acceptedCoverage` and `candidateCoverage` must not be substituted for it without stating a different method. A different coverage method is allowed by ODPS, but values from different denominators, scopes or methods are not automatically comparable.

None of these ratios is `mappingConfidence`, precision, recall, semantic accuracy, or a calibrated probability. A lexical score is not semantic equivalence; an LLM self-assessment is not calibrated merely because it is numeric. A claim of calibrated confidence requires a separately identified calibration method and reference set, and a validator cannot prove its validity by checking the references' syntax.

## Validation and limitations

The accompanying JSON Schema validates the report's shape. The optional `assessment_report.py` reference checker also validates unique field and phase identifiers, references to earlier phases and in-scope assessed fields, consistent phase/search statuses and candidate counts, selected-candidate membership, score scales, and the arithmetic in `metrics`. It does not verify that all steps were actually reported, resolve external references, verify vocabulary definitions, prove the completeness of a sample, determine whether a mapping is correct, verify a reviewer's identity, or validate the calibration evidence.

Avoid credentials, raw payload values, and sensitive context in shared reports. Search queries and field paths can themselves be sensitive and should be included only when appropriate. Candidate descriptions must be attributed to their actual sources; model-generated prose is not a vocabulary definition.
