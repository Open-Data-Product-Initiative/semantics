# Contracts

## Purpose

The optional `product.contract` section identifies contracts associated with a data product. A contract may focus on the data offered for consumption or on the product more broadly. FLUID describes a product using a contract that can include exposed data, builds, orchestration and governance; ODCS and DCS are existing supported data contract types. A product MAY identify contracts of different types and scopes.

`scope` describes a contract's **primary focus in this product**, not an exclusive boundary. A product-focused contract may include data rules. A data-focused contract may include information beyond the data schema. Scope does not determine legal effect, ownership, priority or the contract specification; those remain separate decisions.

## Contract profiles

`product.contract` remains an optional collection of named contract profiles or a reference to an external profile package. An inline collection MUST contain `default`; additional profiles MAY use publisher-defined names. The required `default` identifies the default profile; it does not, by itself, make that contract override the other profiles or state that it governs every interface. `default` MAY have either scope or an unspecified scope.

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

Named Contract profiles can also be referenced from other parts of the data product specification. For example, a Data Access profile can use `$ref` to identify the Contract profile associated with that interface.

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **contract** | element | - | OPTIONAL collection of named Contract objects, or a `$ref` to an external profile package. An inline collection MUST include `default`. Each named Contract object permits only the properties listed below; `type` and `scope` are optional. |
| **scope** | attribute | data, product | OPTIONAL publisher-declared primary focus. Omission means unspecified, not `data`; a consumer MUST NOT infer scope from `type` or profile name. For mixed concerns, choose the primary focus or omit `scope`; either value may include the other concern. Schema validation does not verify the assertion. |
| **type** | attribute | [ODCS](https://bitol-io.github.io/open-data-contract-standard/), [DCS](https://github.com/datacontract/datacontract-specification), [FLUID](https://open-data-protocol.github.io/fluid/) | OPTIONAL contract specification. Type and scope are independent; none of these types implies a scope. |
| **id** | attribute | string | OPTIONAL identifier of the contract instance. Its identifier and uniqueness conventions are defined by its publisher or contract specification. |
| **version** | attribute | string | OPTIONAL version of the specification identified by `type`, not the product version or the contract instance revision. Quote version strings in YAML. |
| **url** | URL | valid URL | OPTIONAL URL identifying the contract document or a contract-management entry; a management URL does not necessarily identify immutable document bytes. `url` and `spec` may both be supplied; this proposal defines no precedence. |
| **spec** | object | - | OPTIONAL inline contract content interpreted according to the selected contract specification. When also supplying `url`, a portable publication should explain their relationship and identify the authoritative revision. Do not include credentials or sensitive implementation details in public documents or inline contracts. |
| **buildURL** | URL | valid URL | OPTIONAL URL for a build artifact associated with the contract. It MAY be supplied without a checksum and MAY be the same as `url`. If a checksum is supplied, it MUST resolve to the specific downloadable artifact. |
| **hashType** | attribute | SHA-256, SHA-384, SHA-512 | OPTIONAL digest algorithm. If present, `checksum` and `buildURL` are REQUIRED. |
| **checksum** | attribute | hexadecimal string | OPTIONAL full hexadecimal digest of the build artifact at `buildURL`: 64, 96 or 128 characters for SHA-256, SHA-384 or SHA-512 respectively. Uppercase and lowercase are equivalent. If present, `hashType` and `buildURL` are REQUIRED. Hash the exact downloaded artifact bytes after HTTP content decoding and before parsing or unpacking; no content normalization is performed. |
| **$ref** | URI-reference | - | OPTIONAL reference to an individual ODPS Contract profile. It is not automatically a reference to an arbitrary raw FLUID or ODCS document. |
