# Product implementation

> **ODPS 4.3 development proposal.** These fields describe an implementation artifact; they do not execute or deploy it.

An ODPS product MAY identify one build artifact directly under `product`. This reference is independent of Contract profiles: a product MAY have a build reference with or without a FLUID, ODCS or other contract. The reference does not assert that a build was generated from a particular contract or that it is deployed or serving the product.

> Example: a build artifact and a FLUID contract are described separately. The checksum is illustrative and does not describe the placeholder URL.

```yaml
product:
  buildURL: https://example.org/builds/smart-meters.tgz
  hashType: SHA-256
  checksum: "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
  contract:
    default:
      scope: product
      type: FLUID
      version: "0.7.7"
      url: https://example.org/contracts/smart-meters.fluid.yaml
```

| Property | Type | Proposed meaning |
|---|---|---|
| `product.buildURL` | URI | OPTIONAL URL identifying a build artifact for the product. |
| `product.hashType` | string | OPTIONAL digest algorithm: `SHA-256`, `SHA-384` or `SHA-512`. Requires `product.checksum` and `product.buildURL`. |
| `product.checksum` | string | OPTIONAL full hexadecimal digest of the build artifact identified by `product.buildURL`. Requires `product.hashType` and `product.buildURL`. |

`buildURL` MAY be supplied without a checksum. `hashType` and `checksum` are optional as a pair: when either is present, both and `buildURL` MUST be present. `hashType` MUST be `SHA-256`, `SHA-384` or `SHA-512`; `checksum` MUST be the full hexadecimal digest, respectively 64, 96 or 128 characters. Uppercase and lowercase hexadecimal are equivalent. The pair identifies the build artifact, not a contract document or data output.

When integrity metadata is present, `buildURL` MUST resolve to the specific downloadable build artifact being identified, not merely a management page or mutable representation chosen through content negotiation. The digest covers the artifact's exact downloaded bytes after HTTP content decoding, before parsing or unpacking; no YAML, JSON or line-ending normalization is performed. For an archive it covers the archive bytes as a whole. Referenced external files are not covered unless included in that archive. If a URL cannot serve a stable artifact, omit the pair or use a stable build artifact URL.

An implementation that verifies the pair retrieves the build, applies the named algorithm to those bytes and compares the full digest. It reports a match, mismatch or check that could not be performed. Basic ODPS schema validation checks syntax and dependencies only; it does not retrieve or hash artifacts. A checksum does not establish the source's authenticity, prove that the build was deployed or executed, or establish which contract produced it.

The `hashType` and `checksum` fields under `product.dataAccess.<profile>` retain their existing meaning for a file delivered through that access interface. They do not identify the product build unless that is also the file actually delivered there. The product-level fields are independent of Data Access and do not bind a build to an individual access profile.

This draft provides one optional product-level build reference. It does not define multiple build profiles, environment selection, derivation from a contract, deployment state, or execution evidence. The earlier 4.3 development draft placed build fields inside a Contract profile; move those fields directly under `product` when updating such draft documents. ODPS 4.2 remains unchanged.
