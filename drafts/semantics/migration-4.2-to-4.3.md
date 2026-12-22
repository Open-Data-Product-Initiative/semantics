# ODPS 4.2 → 4.3 Migration Guide

## Contract profiles

To migrate an ODPS 4.2 product, update its `version` and schema reference to the 4.3 draft, then apply these changes to every inline and external ODPS Contract profile. Preserve the values of renamed properties.

> Example: updating an existing Contract profile.

```yaml
# ODPS 4.2
contract:
  default:
    type: ODCS
    contractVersion: '3.1.0'
    contractURL: https://example.org/contracts/orders.yaml

---
# ODPS 4.3
contract:
  default:
    type: ODCS
    version: '3.1.0'
    url: https://example.org/contracts/orders.yaml
```

| Change | Migration action |
|---|---|
| `contractVersion` → `version` | Rename when present. The value remains the version of the contract specification identified by `type`. |
| `contractURL` → `url` | Rename when present. The URL can continue to identify the contract document or its management entry. |
| Contract `id` | No value change is required. The draft describes it as a contract identifier rather than specifically a UUID. |
| Contract `type` | Existing `ODCS` and `DCS` values remain valid. `FLUID` is an additional optional value. |
| `scope` | New and optional: `data` or `product` identifies the primary focus. If omitted, scope is unspecified. |
| `buildURL`, `hashType`, `checksum` | New and optional. If using integrity metadata, provide `buildURL`, `hashType` and `checksum` together; `buildURL` can also be used alone. |
| Named profiles and `$ref` | No structural change: an inline collection still requires `default`, and existing profile and package references remain valid. The rename applies inside referenced ODPS profiles and packages as well. |
| Data Access reference | No structural change. The 4.3 draft describes the reference as associating a Contract profile with an interface; review any workflow that assumes the reference alone establishes governance. |
| Inline `spec` | No structural change. It can hold content interpreted according to the contract specification. Do not rename fields inside the embedded contract unless that contract's own specification requires it. |
