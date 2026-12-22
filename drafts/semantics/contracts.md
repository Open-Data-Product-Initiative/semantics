# Contracts

## Purpose

The optional `product.contract` section identifies contracts associated with a data product. A contract may focus on the data offered for consumption or on the product more broadly. FLUID describes a product using a contract that can include exposed data, builds, orchestration and governance; ODCS and DCS are existing supported data contract types. A product MAY identify contracts of different types and scopes.

## Contract profiles

`product.contract` is an optional collection of named contract profiles or a reference to an external profile package. An inline collection MUST contain `default`; additional profiles MAY use publisher-defined names. `default` does not override other profiles or automatically govern every interface.

> Example excerpt: FLUID and ODCS contracts, with an optional build reference, checksum and Data Access binding. The digest is illustrative and does not describe the placeholder build URL.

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

> Example excerpt: reference one profile or the complete collection in a separate file.

```yaml
# One external profile
product:
  contract:
    default:
      $ref: ./contracts/default-profile.yaml

---
# Complete external collection, including default
product:
  contract:
    $ref: ./contracts/profiles.yaml
```

An individual Contract profile can reference an external ODPS Contract profile, use a URL to identify its contract, or embed contract content under `spec`. A reference at the collection level instead identifies a complete package of named profiles that includes `default`.

Named Contract profiles can also be referenced from other parts of the data product specification. For example, a Data Access profile can use `$ref` to identify the Contract profile associated with that interface.

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **contract** | element | - | OPTIONAL collection of named Contract objects, or a reference to a complete profile package, for example `contract: {$ref: './contract-profiles.yaml'}`. An inline collection MUST include `default`. Each Contract object MUST contain at least one of the properties below and permits no others. |
| **scope** | attribute | data, product | OPTIONAL publisher-declared primary focus. Omission means unspecified; a consumer MUST NOT infer scope from `type` or profile name. Either scope may include the other concern. Schema validation does not verify the assertion. |
| **type** | attribute | [ODCS](https://bitol-io.github.io/open-data-contract-standard/), [DCS](https://github.com/datacontract/datacontract-specification), [FLUID](https://open-data-protocol.github.io/fluid/) | OPTIONAL contract specification. Type and scope are independent; none of these types implies a scope. |
| **id** | attribute | string | OPTIONAL identifier of the contract instance. Its identifier and uniqueness conventions are defined by its publisher or contract specification. |
| **version** | attribute | string | OPTIONAL version of the specification identified by `type`, not the product version or the contract instance revision. Quote version strings in YAML. |
| **url** | URL | valid URL | OPTIONAL URL identifying the contract document or a contract-management entry; a management URL does not necessarily identify immutable document bytes. `url` and `spec` may both be supplied; this proposal defines no precedence. |
| **spec** | object | - | OPTIONAL inline contract content interpreted according to the selected contract specification. When also supplying `url`, a portable publication should explain their relationship and identify the authoritative revision. Do not include credentials or sensitive implementation details in public documents or inline contracts. |
| **buildURL** | URL | valid URL | OPTIONAL URL for a build artifact associated with the contract. It MAY be supplied without a checksum and MAY be the same as `url`. If a checksum is supplied, it MUST resolve to the specific downloadable artifact. |
| **hashType** | attribute | SHA-256, SHA-384, SHA-512 | OPTIONAL digest algorithm. If present, `checksum` and `buildURL` are REQUIRED. |
| **checksum** | attribute | hexadecimal string | OPTIONAL full hexadecimal digest of the build artifact at `buildURL`: 64, 96 or 128 characters for SHA-256, SHA-384 or SHA-512 respectively. Uppercase and lowercase are equivalent. If present, `hashType` and `buildURL` are REQUIRED. Hash the exact downloaded artifact bytes after HTTP content decoding and before parsing or unpacking; no content normalization is performed. |
| **$ref** | URI-reference | - | OPTIONAL reference to an individual ODPS Contract profile, for example `default: {$ref: './contract-profile.yaml'}`; use `url` for a raw contract document. Relative references resolve against the document containing them. Other properties in the referencing profile override properties of the same name in the referenced profile; object values are replaced, not merged. Validate the resulting profile after resolution. |
