# ODPS 4.3 semantics specification — Development version

> **Development version — not a released standard.** This specification and its schemas are under development and may change.

Status: **unreleased development draft**. ODPS 4.2 under `source/` remains authoritative for that release. This isolated directory is the working location until the project promotes the draft into its 4.3 release branch and publishing workflow. The 4.3 schema URL in examples is deliberately illustrative, not a published endpoint. No release or deployment is implied.

## Contract profiles

This development draft also proposes `FLUID` as a contract type, an optional `scope` of `data` or `product`, an optional `buildURL` with optional paired `hashType`/`checksum` build-integrity metadata, and `version` as the contract specification version for named Contract profiles. Existing 4.2 profiles using `contractVersion` or `contractURL` require migration to `version` and `url`. [Contracts](contracts.md) defines their proposed behavior, compatibility and open questions. Examples show [FLUID as the default](examples/fluid-and-odcs.yaml), [ODCS as the default](examples/odcs-and-fluid.yaml), and [multiple build-bearing Contract profiles selected by Data Access and pricing plans](examples/contract-build-profiles.yaml). The proposal does not declare FLUID part of the ODPS family, prove that a referenced build ran, or prove that contracts agree.

## Purpose and scope

**Data Semantics** is a top-level product component, alongside Data Access and Data SLA. `product.semantics` optionally identifies semantic descriptions of the product and its payloads. Each inline description contains a format identifier; optional `spec` contains the semantic document as text. A description without `spec` supplies metadata without semantic content. A standalone `$ref` can instead point to a semantic document or a complete ODPS profile. The format is one of the media types listed in the development specification and enforced by the schema. Optional `version` identifies the semantic document, not the product, vocabulary or source system. Neither syntax validity nor a source reference proves semantic correctness, review or approval.

`sources` is an optional named map at `product.semantics.sources`. Each entry requires `name`, and may have `type`, `url`, `apiURL` and `description`. A document's optional, nonempty `sources` array names the source systems used for it. Names are scoped to this semantics object and must exist in that map. They are not an exhaustive vocabulary inventory or a claim about every statement. Do not put credentials or sensitive sample data in metadata. Source-only and empty semantics objects are invalid: `productSemantics` and/or `payloads` must be present. Payload collections require `default`, including after external resolution. A product document can exist independently of payloads, access and sources.

An optional [payload assessment](data-semantics.md#payload-semantics-assessment) uses a payload profile wrapper with an `artifact` document or standalone reference and separate `assessment`. `artifactVersion` can identify the version of a referenced artifact. Scores are method-specific and do not imply semantic correctness, review or approval. The checker validates the assessment envelope and compares versions when both are inline; it does not verify assessment claims, reports, scope or the version of referenced artifacts.

An optional interoperable assessment report development profile is defined by
[`schema/assessment-report.json`](schema/assessment-report.json), the
[field-coverage method](methods/field-coverage-v1.md), and an
[illustrative report](examples/assessment-report.json). The profile and method
are ODPS draft proposals, not published standards; other assessment reports
remain valid. The report records context sources and ordered process phases,
including per-field inputs, searches, candidate identifiers, model suggestions
and outcomes when available. Sensitive details may be explicitly redacted.
Validate the profile's structure and counts locally with
`python3 drafts/semantics/assessment_report.py drafts/semantics/examples/assessment-report.json`.
Install the declared `requirements-dev.txt` dependencies, including
`jsonschema[format]`, before running the checker. If the RFC 3339 date-time
checker is unavailable, the report checker fails rather than silently skipping it.
This independent check does not prove all phases were reported, resolve references,
verify evidence, or prove semantic correctness, review or calibration. The example method URI uses the
reserved `example` namespace as a placeholder, not a published identifier.

## Access bindings

A data access profile may bind one payload using a reference object:

```yaml
semantics:
  $ref: '#/product/semantics/payloads/default'
```

For an API with multiple payloads use `semantics.bindings`, a nonempty array. Each entry has `operationId`, `semantics` (the reference object), and optionally `status` and `mediaType`. The [example](examples/product.yaml) shows two operations. `operationId` identifies an operation in the access profile's API specification, such as an OpenAPI operationId; it must be unique in that specification. `status` is a quoted three-digit HTTP status or `default`, where `default` means the response named `default` in the API specification, not all statuses. `mediaType` is the response representation's media type. When a selector is omitted the binding applies to every value of that dimension. For the same operation bindings must not overlap: for example, a binding with no status overlaps one for status `200`. If a single binding covers multiple responses, its semantic profile must correctly describe each covered payload. Unlisted operations or responses make no semantic claim. The access reference must point to exactly one named profile under the effective `product.semantics.payloads`; escape JSON Pointer tokens (`~` as `~0`, `/` as `~1`). Selectors do not reproduce the API definition. This proposal does not validate that operation IDs, status codes or media types exist in the API specification; consumers should report that check as not performed unless they inspect it.

## References and portability

An individual product or payload description may be a standalone `{$ref: ...}` to a semantic document or a complete envelope; `product.semantics` itself may likewise reference a complete semantics object. Reference objects have no siblings. Relative URIs resolve against the document containing that reference. Within a referenced profile, nested `$ref` values use that profile's document as their base. A fragment in an external `$ref` is a JSON Pointer into the referenced file; fragments in a local `$ref` refer to its containing file. Resolution must detect cycles and preserve each document's base URI.

Access bindings are a deliberate exception: their internal pointers resolve against the **effective ODPS document**, after the external `product.semantics` object is loaded at that location. This ensures that `#/product/semantics/payloads/default` works for inline and external semantics. Named source links in external profiles are checked against the effective parent semantics object. Reference resolution does not imply fetching remote resources during basic shape validation. Missing local artifacts are errors when artifact checking is requested; remote or unsupported content and unavailable checks must be reported as unresolved or not checked. Content parsing is separate from envelope validation.

A portable package should include local referenced profiles and artifacts with their relative paths preserved or consistently rewritten, and disclose unresolved external dependencies. Remote concepts can remain dependencies even when local files are included. The schema does not define a packaging implementation, semantic correctness, a mapping language, a data-contract dependency, a required vocabulary service, or a mandatory RDF format. Existing `product.details.<language>.standards` retains its existing meaning and is not a conformity assertion.

## Development and checks

`build_schema.py` derives `schema/odps.json` from the released 4.2 canonical JSON and generates its YAML representation. Rebuild with `python3 drafts/semantics/build_schema.py`; review both generated outputs. `validate.py` provides a local reference and cross-reference check without network access. It parses Turtle when RDFLib is installed, and reports unsupported formats, missing parsers and remote resolution as not checked; it is a development checker, not a production resolver or SDK feature. For referenced `.yaml`, `.yml` and `.json` files the development checker recognizes profile-shaped content and reports other content as ambiguous and not checked. It recognizes Turtle content by `.ttl`. This checker limitation does not prescribe file extensions for the specification. External Data Access packages/profiles are reported as not checked. It does not resolve API specifications or verify operation selectors against them. Run:

```sh
python3 -m unittest discover -s drafts/semantics/tests -v
python3 drafts/semantics/validate.py drafts/semantics/examples/product.yaml
python3 scripts/validate_spec_alignment.py
```

JSON-LD and other format parsing, remote resolution, SDK generation, package creation and validation of selectors against an API specification are follow-up work outside this repository's current tooling. The published schema and the project's normal generation and deployment scripts target 4.2; promoting 4.3 requires an explicit release integration and publishing decision.
