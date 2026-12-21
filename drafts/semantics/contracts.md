# Contracts

> **ODPS 4.3 development proposal.** Normative terms such as MUST and MAY describe the proposed behavior, not an approved or published requirement.

## Purpose

The optional `product.contract` section identifies contracts associated with a data product. A contract may focus on the data offered for consumption or on the product more broadly. FLUID describes a product using a contract that can include exposed data, builds, orchestration and governance; ODCS and DCS are existing supported contract types. A product MAY identify contracts of different types and scopes. Recognizing FLUID as a type identifies the format; it does not endorse an implementation, require its use, or establish membership in the ODPS family.

`scope` describes a contract's **primary focus in this product**, not an exclusive boundary. A product-focused contract may include data rules. A data-focused contract may include information beyond the data schema. Scope does not determine legal effect, ownership, priority or the contract specification; those remain separate decisions.

## Contract profiles

`product.contract` remains an optional collection of named contract profiles or a reference to an external profile package. An inline collection MUST contain `default`; additional profiles MAY use publisher-defined names. The required `default` identifies the default profile; it does not, by itself, make that contract override the other profiles or state that it governs every interface. `default` MAY have either scope or an unspecified scope.

> Example: named data contracts. This existing ODCS-only pattern remains valid; `scope` is optional.

```yaml
product:
  contract:
    default:
      id: CONTRACT-001
      type: ODCS
      version: "3.1.0"
      url: https://example.org/contracts/default.odcs.yaml
    internal:
      id: CONTRACT-002
      type: ODCS
      version: "3.1.0"
      url: https://example.org/contracts/internal.odcs.yaml
```

> Example: FLUID and ODCS contracts, with an optional build reference, checksum and Data Access binding. The digest is illustrative and does not describe the placeholder build URL.

```yaml
product:
  contract:
    default:
      id: commerce.nested-events
      scope: product
      type: FLUID
      version: "0.7.7"
      url: https://example.org/contracts/nested-events.fluid.yaml
      buildURL: https://example.org/builds/nested-events.tgz
      hashType: SHA-256
      checksum: "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
    ordersData:
      id: commerce.nested-events.orders
      scope: data
      type: ODCS
      version: "3.1.0"
      url: https://example.org/contracts/orders.odcs.yaml
  dataAccess:
    default:
      outputPortType: SQL
      contract:
        $ref: '#/product/contract/ordersData'
```

An individual Contract profile can reference an external ODPS Contract profile, use a URL to identify its contract, or embed contract content under `spec`. A reference at the collection level instead identifies a complete package of named profiles that includes `default`.

> Example: an external profile and inline contract content.

```yaml
product:
  contract:
    default:
      $ref: https://example.org/contracts/default-profile.yaml
    internal:
      id: CONTRACT-002
      type: ODCS
      version: "2.2.2"
      spec:
        apiVersion: "2.2.2"
        kind: DataContract
```

> Example: a reference to an external package containing named profiles, including `default`.

```yaml
product:
  contract:
    $ref: https://example.org/contracts/contract-profiles.yaml
```

| Property | Type | Proposed meaning |
|---|---|---|
| `scope` | string | OPTIONAL primary focus: `data` or `product`. Omission means unspecified; do not infer a value from `type` or profile name. |
| `type` | string | OPTIONAL specification used for the contract: `ODCS`, `DCS`, or `FLUID`. Scope and type are independent. |
| `id` | string | OPTIONAL identifier of the contract instance. Its identifier and uniqueness conventions are defined by its publisher or contract specification. |
| `version` | string | OPTIONAL version of the specification identified by `type`, not the product version or the contract instance revision. Quote version strings in YAML. |
| `url` | URI | OPTIONAL URL identifying the contract document or a contract-management entry. A management URL does not necessarily identify immutable document bytes. |
| `spec` | object | OPTIONAL inline contract content. Its interpretation is determined by the selected contract specification. |
| `buildURL` | URI | OPTIONAL URL identifying a build artifact associated with this contract. |
| `hashType` | string | OPTIONAL digest algorithm: `SHA-256`, `SHA-384` or `SHA-512`. Requires `checksum` and `buildURL`. |
| `checksum` | string | OPTIONAL full hexadecimal digest of the build artifact identified by `buildURL`. Requires `hashType` and `buildURL`. |
| `$ref` | URI reference | OPTIONAL reference to an individual ODPS Contract profile. It is not automatically a reference to an arbitrary raw FLUID or ODCS document. |

The existing Contract object permits the fields above without requiring `type` or `scope`, and remains closed to unspecified properties. This proposal does not introduce a new requirement for existing profiles. When `scope` is present, it MUST be exactly `data` or `product`. A consumer MUST treat an absent scope as unspecified, not as `data`, and MUST NOT infer scope from the contract type. A `scope` assertion is supplied by the publisher; schema validation alone does not verify it.

Use `version` to state the version of the contract specification named by `type`. This is the specification version, not the revision of the individual contract or product.

For a contract with both data and product concerns, the publisher chooses the primary focus in this ODPS context; neither value prevents the contract from covering the other concern. If no primary focus can be chosen, omit `scope`. A contract's scope is independent of its `type`: do not assume every FLUID contract is product-scoped or every ODCS or DCS contract is data-scoped.

`url` and `spec` retain their existing purposes. This proposal does not impose precedence or an exclusivity constraint when both are supplied. A portable publication should state how they relate and how to identify the authoritative revision. Do not include credentials or sensitive implementation details in a public document or an inline contract.

## Optional build reference and integrity metadata

A Contract profile MAY identify a build artifact associated with that contract using `buildURL`. The profile's `url` identifies the contract document or management entry; `buildURL` identifies the build artifact. The two URLs MAY be the same when one artifact serves both purposes. `buildURL` is optional for any contract type and MAY appear without a checksum. The specification does not define how a build is created or guarantee that the contract and build are consistent.

A profile MAY provide `hashType` and `checksum` to identify the exact build artifact at `buildURL`. The fields are optional as a pair: when either is present, both and `buildURL` MUST be present. A contract `url` is not required to supply a build reference or checksum. `hashType` MUST be `SHA-256`, `SHA-384` or `SHA-512`; `checksum` MUST be the full hexadecimal digest (64, 96 or 128 hexadecimal characters respectively). Uppercase and lowercase hexadecimal are equivalent. The pair applies to the build artifact only, not the contract at `url`; this model does not define a contract-artifact checksum.

When integrity metadata is present, `buildURL` MUST resolve to the specific downloadable build artifact being identified, not merely a management page or mutable representation chosen through content negotiation. The digest covers the artifact's exact downloaded bytes after HTTP content decoding, before parsing or unpacking; no YAML, JSON or line-ending normalization is performed. For an archive it covers the archive bytes as a whole. Referenced external files are not covered unless included in that archive. If a URL cannot serve a stable artifact, omit the pair or use a stable build artifact URL. A `spec` embedded inline and the ODPS profile's `$ref` are not covered by this pair.

The pair describes an expected artifact. An implementation that checks it retrieves the specified build artifact, applies the named algorithm to those bytes and compares the entire digest; it reports a match, mismatch, or a check that could not be performed. Ordinary ODPS schema validation checks field syntax and dependencies only; it does not retrieve or hash artifacts. A checksum does not establish the source's authenticity, prove that a build was deployed or executed, or establish that it serves an access interface.

## Data Access bindings

A Data Access profile MAY use its existing reference-only `contract` object to identify one named Contract profile. Several access profiles MAY reference the same Contract profile. For example, `#/product/contract/ordersData` can identify a data-focused ODCS contract for an orders interface, while a separate product-focused FLUID profile describes the product.

Named Contract profiles can each identify an associated build. An access profile can select a Contract profile using its existing `contract` reference; a pricing plan can in turn reference that access profile. Several profiles may identify the same contract URL when different builds use that contract. This is a declared association, not evidence that the selected build was deployed or served a request.

> Example: two access profiles select Contract profiles with different associated builds.

```yaml
product:
  contract:
    default:
      type: FLUID
      version: "0.7.7"
      url: https://example.org/contracts/standard.fluid.yaml
      buildURL: https://example.org/builds/standard.tgz
    premium:
      type: FLUID
      version: "0.7.7"
      url: https://example.org/contracts/premium.fluid.yaml
      buildURL: https://example.org/builds/premium.tgz
  dataAccess:
    default:
      outputPortType: API
      contract:
        $ref: '#/product/contract/default'
    premium:
      outputPortType: API
      contract:
        $ref: '#/product/contract/premium'
```

The [complete example](examples/contract-build-profiles.yaml) also shows pricing plans referencing these access profiles. Each Data Access profile can currently reference only one Contract profile; it cannot simultaneously point to a separate FLUID profile for the build and an ODCS profile for the interface. If both bindings are needed, that is a separate design decision.

A reference is not restricted by `scope` or `type`: a Data Access profile MAY reference a product-scoped contract when that contract is the one the publisher wishes to associate with that interface. The reference expresses an association; it does not assert which parts of a multi-exposure FLUID document apply, validate the content, or prove compliance. A single Data Access profile currently has one such `contract` reference, not a list. This proposal does not define multiple contract bindings, an exposure selector, or a machine-readable relationship between FLUID and an ODCS document.

See complete examples of [FLUID as default](examples/fluid-and-odcs.yaml) and [ODCS as default](examples/odcs-and-fluid.yaml). The existing examples cover [named profiles](examples/contracts/contract-profiles.yml), [Data Access bindings](examples/contracts/contract-access-reference.yml), [an external individual profile](examples/contracts/contract-external-profile.yml), [inline contract content](examples/contracts/datacontract-inline.yml), and [an external profile package](examples/contracts/contract-profiles-package.yml). Example URLs are placeholders. A profile's `url` locates the contract or its management record; a Data Access `$ref` points to the ODPS profile, not directly to the contract URL. JSON Pointer escaping, document-relative references, external profile packages and default-profile requirements retain the existing ODPS 4.2 rules.

## Consistency and interpretation

ODPS does not assign priority between overlapping contracts. Publishers should specify whether an ODCS document is generated from FLUID or maintained separately, which versions apply, how discrepancies are resolved, and who is responsible. Merely listing both profiles does not state that they agree, that one is derived from the other, or that either is legally binding.

An implementation MAY perform additional type-specific validation and consistency checks, but MUST distinguish those results from basic ODPS schema validation. In particular, ODPS structural validation does not resolve remote URLs or verify FLUID `exposeId` mappings, generated artifacts, deployment, execution, or contract compliance. Consumers should report checks they did not perform rather than report success for them.

## Compatibility and adoption

ODPS 4.3 uses `version` and `url` in each Contract profile. This is a breaking change for ODPS 4.2 profiles using `contractVersion` or `contractURL`: migrate those properties to `version` and `url` respectively without changing their values. Apply the same changes within external Contract profiles and profile packages. A 4.2 validator will not accept the new 4.3 property or necessarily accept the new type and scope; select the appropriate schema for the document version. Profiles that omit both renamed properties need no migration for this change.

Earlier 4.3 development drafts placed these fields directly under `product` or attached the checksum to the contract at `url`. Move build fields into the applicable Contract profile and calculate the digest for the actual build artifact; do not reuse a contract checksum as a build checksum. The 4.3 product object is open to additional properties, so structural schema validation alone may not flag misplaced product-level build fields; they have no defined build meaning there.

`FLUID` is the current type identifier in this proposal. A future name or governance change requires a separate decision defining compatibility, aliases and any migration; no future name or equivalence is assumed. Origin, attribution, governance and participation are matters for the contributors and the TSC to agree, not consequences of adding a type.

## Decisions for review

1. Confirm `scope` and its values as a description of primary focus, including the handling of omitted and mixed-focus cases.
2. Confirm `version` as the contract specification version and the addition of `FLUID` as a contract type.
3. Decide whether a single Data Access contract reference is sufficient when both product and data contracts apply.
4. Consider explicit FLUID exposure mappings, derivation between contracts, and whether an access profile needs separate references to an ODCS data contract and a FLUID build profile. A Contract reference declares an association; it does not prove which build served a request.
5. Reconcile the draft with the current ODPS 4.3 semantics work and obtain the normal TSC review before release.
