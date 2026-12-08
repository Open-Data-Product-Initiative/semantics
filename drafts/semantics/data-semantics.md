# Data Semantics

> **Development version.** This proposed ODPS 4.3 component may change before release.

The OPTIONAL `product.semantics` object describes the meaning of the data product and its payloads. It is a top-level product component alongside Data Access and Data SLA. Semantic descriptions can be included under `spec` or referenced as separate files with `$ref`. Named payload profiles let Data Access interfaces identify the description that applies to the data they deliver.

A semantics object MUST contain `productSemantics`, `payloads`, or both. `sources` MAY identify the systems used to create those descriptions. If `payloads` is present, it MUST include a profile named `default`. A product description can be used on its own, without payloads, Data Access or source systems.

## Attributes and elements

Data Semantics is OPTIONAL for a product. When supplied, the `semantics` object MUST contain a product description, payload profiles, or both. The requirements below apply when the relevant object is provided.

> Example of the required fields when describing the product:

```yml
product:
  semantics:
    productSemantics:
      format: text/turtle
```

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **semantics** | object or reference object | OPTIONAL for a product | Top-level Data Semantics component. When included, provide an inline object or a reference to a complete semantics object. |
| **productSemantics** | object or reference object | OPTIONAL; provide this, `payloads`, or both | Semantic description of the product as a whole. This example uses an inline document; a standalone `$ref` is also permitted. |
| **format** | string | - | Identifies the semantic document format. One of:<ul><li><code>text/turtle</code></li><li><code>application/rdf+xml</code></li><li><code>application/ld+json</code></li><li><code>application/n-triples</code></li><li><code>application/trig</code></li><li><code>application/n-quads</code></li><li><code>application/json</code></li><li><code>application/yaml</code></li></ul> Media type names follow [RFC 6838](https://www.rfc-editor.org/rfc/rfc6838.html). See the Semantic document formats table below for the format specifications. |
| **spec** | string | OPTIONAL | Complete semantic document as text. Minimum 1 character; no maximum length is specified. To reference external content, use a standalone `$ref` instead. |
| **version** | string | OPTIONAL | Version of this semantic document, distinct from the product, vocabulary and source-system versions. Minimum 1 character; no maximum length or versioning standard is specified. |
| **description** (document) | string | OPTIONAL | Human-readable summary of the document. Minimum 1 character; no maximum length is specified. |
| **sources** (document) | array of strings | OPTIONAL | At least one unique identifier defined in `product.semantics.sources`; each identifier has at least 1 character. No maximum list or identifier length is specified. |
| **sources** (semantics) | object | OPTIONAL | Named source systems shared by the descriptions. Each key is a source identifier, such as `enterpriseGlossary`. The object MUST contain at least one entry when present; no maximum number or key length is specified. |
| **payloads** | object | OPTIONAL | Named payload semantic profiles. No maximum number or profile-name length is specified. Include `productSemantics`, `payloads`, or both. MUST include `default`; additional profiles MAY describe other payloads. Each value uses inline semantic document fields, a reference to an external semantic document or profile, or the assessment wrapper described below. |
| **default** | object or reference object | REQUIRED when `payloads` is present | The default named payload profile. The requirement also applies after an external semantics object is resolved. |
| **$ref** | URI-reference | REQUIRED in a reference object | References an external semantics object, semantic document or complete product or payload profile. A reference object has no sibling fields. Minimum 1 character; no maximum length is specified. URI references follow [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html); internal JSON Pointer fragments follow [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html). |

A product or payload description MAY instead be a standalone `$ref` to an external semantic document or a complete external profile. A reference object MUST contain only `$ref`; a referenced product profile MUST meet the inline document requirements above, and a referenced payload profile MAY also use the wrapper below.

## Payload semantics assessment

A named payload profile MAY use a wrapper containing an `artifact` and an optional `assessment`. The required `artifact` is either an inline semantic document or a standalone `$ref` to a semantic document or complete inline document profile. The wrapper is a payload profile, so access bindings target its name as usual. An externally referenced complete payload profile MAY itself contain the wrapper. A reference object, including `artifact` and `report` references, MUST contain only `$ref`. Existing unwrapped payload profiles remain valid.

| Element | Type | Description |
|---|---|---|
| **artifact** | semantic document or reference object | REQUIRED in the wrapper. The semantic artifact being assessed; separate from the assessment. |
| **artifactVersion** | string | OPTIONAL version of a referenced artifact. Use the inline document's `version` for an inline artifact; if both are supplied, they MUST identify the same version. Minimum 1 character. |
| **assessment** | object | OPTIONAL compact assessment of this artifact and a defined payload scope at a particular time. All assessment attributes below are OPTIONAL. |
| **overallScore** | integer | Method-defined summary score, 0–100 inclusive. |
| **coverage** | integer | Coverage of assessed fields by semantic descriptions or vocabulary mappings, as defined by the method, 0–100. |
| **mappingConfidence** | integer | Method-based estimate of confidence in field-to-concept mappings, 0–100. |
| **semanticCompleteness** | integer | Extent to which information needed to interpret applicable fields is available, 0–100. |
| **consistency** | integer | Extent to which assessed semantics and available sources are free of detected contradictions, 0–100. |
| **structuralValidity** | string | Exactly `valid`, `invalid`, or `notEvaluated`. |
| **traceability** | integer | Extent to which mappings and descriptions have identifiable evidence or provenance, 0–100. |
| **summary** | string | Concise description of deficiencies, uncertainty, and problems. Minimum 1 character. |
| **method** | URI-reference | Identifier or reference for the method and its version; minimum 1 character. |
| **assessedAt** | string | Assessment timestamp in RFC 3339 `date-time` format. |
| **report** | reference object | Optional standalone `$ref` to a detailed report containing, for example, scope, field-level evidence, mappings, indicators and findings. |

An omitted numeric value means not assessed or unavailable, not zero. Omitted `structuralValidity` means no result was supplied; `notEvaluated` explicitly records that the check was not performed. Coverage concerns only the fields actually assessed: a sample establishes coverage only for fields observed in that sample. Mapping confidence is an estimate, not measured accuracy or a calibrated probability unless evaluation evidence supports that interpretation. Completeness depends on the field and use case: a measurement may need a unit while an identifier may not. Structural validity concerns syntax and applicable validation rules; a structurally valid artifact is not necessarily semantically correct.

An assessment refers to the artifact version and scope at the assessment time. Record the time with `assessedAt`, identify the scope in the method, summary, or report, and identify the assessed version using an immutable artifact reference, the inline document's `version`, or `artifactVersion`. If these details are absent, consumers cannot establish the exact version, scope, or time. If the artifact or scope changes, an earlier assessment MUST NOT be assumed to apply. ODPS does not prescribe weights, a formula, or comparability between different methods. A summary does not imply human review or approval; assessment and summary generation may be automated.

### Candidate matching methods

Implementations may let a user select a matching method. The `assessment.method` field identifies the method and its version using a URI-reference; it is not a fixed enumeration of these examples. A detailed report can record the selected method, input scope, normalization, model and version where applicable, per-candidate scores, vocabulary provenance, and review decisions. These examples are informative and do not require a particular provider, language model, vocabulary, SDK command, threshold, or automatic approval.

Different methods measure different things:

| Method | Calculation or evidence | Interpretation and limits |
|---|---|---|
| Exact label match | Compare labels after a documented normalization; the normalized labels are equal or unequal. | A lexical match identifies candidates, not equivalent meanings. Several concepts can share a label. |
| [Normalized Levenshtein similarity](https://xlinux.nist.gov/dads/HTML/Levenshtein.html) | For normalized strings `a` and `b`, `1 - d(a,b) / max(length(a), length(b))`, where `d` is the minimum number of single-character insertions, deletions and substitutions. Define the result as `1` if both strings are empty. Multiply by 100 if presenting a 0–100 scale. | Measures spelling similarity on the normalized strings, not semantic equivalence. An ontology-matching example uses this normalization of edit distance. |
| Embedding cosine similarity | For nonzero text embedding vectors `u` and `v`, `(u · v) / (||u|| ||v||)`. Record the embedding model, version, input text and preprocessing. | Estimates similarity in the model's vector space. The result is typically between -1 and 1; it is not itself a probability of a correct mapping. Similar or related concepts need not be interchangeable. |
| Vocabulary mapping relation | Inspect explicit relations such as SKOS `exactMatch` or `closeMatch` between concepts. | A declared relation is semantic evidence with the scope and provenance of its source. An identical label is not a `skos:exactMatch` assertion; SKOS mapping properties relate concepts, not an unnamed JSON field directly to a concept. |

The formulas do not define `mappingConfidence` by themselves. If a method combines evidence or converts a similarity into an assessment score, document the calculation and any thresholds, including treatment of missing definitions, ambiguous candidates and unassessed fields. A configured language model may assist an assessment, but its output or self-reported confidence is not automatically calibrated. Establish accuracy or probability claims using an independently reviewed reference set and an explicit evaluation or calibration method. Do not treat metrics from different models, versions, methods or scopes as directly comparable without evidence.

For a sample payload, a field-level candidate can have a lexical similarity score while its semantic confidence is unavailable. Keep that score and its method in the detailed report; omit `mappingConfidence` from the ODPS assessment unless a method has actually assessed the field-to-concept mappings. An assessment-level confidence value summarizes the defined scope using its stated method; it is distinct from scores for individual candidates. A generated suggestion is not an accepted mapping merely because it has a score. Report which decisions were reviewed or accepted when that information is available.

References: [ontology matching workshop proceedings](https://moex.inria.fr/files/reports/ISWC2019-OM-ws.pdf) for normalized Levenshtein similarity; [Sentence Transformers semantic textual similarity documentation](https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html) for embedding-based similarity; and [W3C SKOS Reference, mapping properties](https://www.w3.org/TR/skos-reference/#mapping) for declared concept relationships.

```yaml
product:
  semantics:
    payloads:
      default:
        $ref: ./semantics/default.ttl
      weather-observation:
        artifact:
          $ref: https://example.org/semantics/weather-observation.ttl
        artifactVersion: '1.0'
        assessment:
          overallScore: 76
          coverage: 90
          mappingConfidence: 78
          semanticCompleteness: 65
          consistency: 85
          structuralValidity: valid
          traceability: 80
          summary: >-
            Two observed fields have no vocabulary mapping. Four mappings are
            uncertain. The unit for air_temp and the meaning of status values
            are missing.
          method: https://example.org/methods/payload-semantics-assessment/1.0
          assessedAt: '2026-11-28T10:00:00Z'
          report:
            $ref: https://example.org/reports/weather-observation.json
```

The scores are illustrative and do not define a calculation. The sample's observed-field scope is stated in the summary; a detailed report can make it explicit. The reference does not convey a media type: transport metadata or content can identify the format.

### Design rationale

The [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/) distinguishes dimensions, metrics, measurements and provenance, informing the separation of indicators, method and evidence. It does not prescribe these ODPS dimensions, calculations or weights. [SHACL](https://www.w3.org/TR/shacl/) validates RDF graphs against defined constraints; conformance does not establish semantic correctness. The [Ontology Alignment Evaluation Initiative](https://oaei.ontologymatching.org/) evaluates matching systems, including reference-alignment comparisons using precision and recall; such reference-based accuracy is different from an estimate in a live assessment. The [FHIR mapping quality scoping review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13687643/) illustrates the distinction between coverage, semantic correctness, terminology accuracy and structural conformance in a domain-specific research framework, not a universal standard. None of these sources prescribes this ODPS profile or its scores.

### Additional examples

> Example of optional source systems and external payload profiles:

```yml
product:
  semantics:
    sources:
      enterpriseGlossary:
        name: Enterprise glossary
        type: vocabulary-service
        url: https://example.org/glossary
    productSemantics:
      format: text/turtle
      sources: [enterpriseGlossary]
      spec: |
        @prefix ex: <https://example.org/> .
        ex:Accounts a ex:DataProduct .
    payloads:
      default:
        $ref: ./semantics/account.ttl
      transactions:
        $ref: ./semantics/transactions.ttl
```

A product or payload description MAY include `spec` alongside `format`, or use `$ref` to an external semantic document or profile. An inline description without `spec` provides metadata but no semantic content. The optional `sources` list refers to names defined in the top-level `product.semantics.sources` object.

> Example of an external Data Semantics object:

```yml
product:
  semantics:
    $ref: ./semantics/semantics.yaml
```

The external file contains the complete `sources`, `productSemantics` and/or `payloads` object. A reference object MUST contain only `$ref`.

> Example of an external payload profile:

```yml
product:
  semantics:
    sources:
      enterpriseGlossary:
        name: Enterprise glossary
    payloads:
      default:
        $ref: ./semantics/account-profile.yaml
```

> Contents of `account-profile.yaml`:

```yml
format: text/turtle
version: '1.0'
sources: [enterpriseGlossary]
spec: |
  @prefix ex: <https://example.org/> .
  ex:Account a ex:Payload .
```

This profile's `$ref` identifies an external ODPS profile containing the inline semantic document. A `$ref` can instead identify a semantic document directly, as in the preceding example. See the [complete external profile example](semantics-examples/product.yaml).



### Semantic source fields

A source describes a system used to create or support a semantic description. It is not a list of all concepts or vocabularies, and it does not assert approval or conformance. Avoid credentials in metadata.

| Element name | Type | Options | Description |
|---|---|---|---|
| **name** | string | REQUIRED for each source system | Human-readable source system name, when `sources` is provided. Minimum 1 character; no maximum length is specified. |
| **type** | string | OPTIONAL | Extensible description of the system type, such as `vocabulary-service` or `semantic-repository`. Minimum 1 character; no maximum length is specified. |
| **url** | URI-reference | OPTIONAL | Location of a human-readable service or repository. URI-reference per [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html); minimum 1 character, no maximum length specified. |
| **apiURL** | URI-reference | OPTIONAL | Machine-readable service endpoint. URI-reference per [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html); minimum 1 character, no maximum length specified. |
| **description** | string | OPTIONAL | Explanation of the source system's role. Minimum 1 character; no maximum length is specified. |


### Semantic document formats

The `format` field identifies the serialization of an inline semantic document and MUST use one of the following media types. Listing a format does not mean every validator can parse it.

| Format | Media type | Typical file extension | Description |
|---|---|---|---|
| [Turtle](https://www.w3.org/TR/turtle/) | `text/turtle` | `.ttl` | Human-readable RDF graph serialization. |
| [RDF/XML](https://www.w3.org/TR/rdf-syntax-grammar/) | `application/rdf+xml` | `.rdf`, `.owl` | XML serialization of an RDF graph. |
| [JSON-LD](https://www.w3.org/TR/json-ld11/) | `application/ld+json` | `.jsonld` | JSON-based linked-data format that can represent RDF. |
| [N-Triples](https://www.w3.org/TR/n-triples/) | `application/n-triples` | `.nt` | Line-oriented RDF graph serialization. |
| [TriG](https://www.w3.org/TR/trig/) | `application/trig` | `.trig` | Turtle-based RDF dataset serialization, including named graphs. |
| [N-Quads](https://www.w3.org/TR/n-quads/) | `application/n-quads` | `.nq` | Line-oriented RDF dataset serialization. |
| [JSON](https://www.rfc-editor.org/rfc/rfc8259.html) | `application/json` | `.json` | General-purpose JSON; the semantic document's own model defines its meaning. |
| [YAML](https://www.rfc-editor.org/rfc/rfc9512.html) | `application/yaml` | `.yaml`, `.yml` | General-purpose YAML; the semantic document's own model defines its meaning. |

RDF is a data model; Turtle, RDF/XML and other RDF formats are different ways to serialize it. JSON and YAML alone do not define semantic relationships. A source vocabulary, documented model or other semantic specification is needed to interpret their content. `spec` remains a string: inline JSON and YAML are written as text within the string, not as nested YAML or JSON objects.

> Examples of references to semantic documents in different formats:

```yml
product:
  semantics:
    payloads:
      default:
        $ref: ./semantics/accounts.jsonld
      orders:
        $ref: ./semantics/orders.rdf
      inventory:
        $ref: ./semantics/inventory.json
      transactions:
        $ref: ./semantics/transactions.yaml
```

A standalone `$ref` points to the document; its format can be identified from its content or transport metadata. File extensions are common conventions, not a guaranteed format declaration. If the format or sources must be recorded in ODPS, reference an ODPS profile containing `format`, `spec` and the optional metadata.


## Data Access bindings

A Data Access profile MAY refer to a named payload profile. Use one reference when the interface delivers a single payload; several access profiles may reference the same semantic profile.

> Example of a single payload binding:

```yml
product:
  dataAccess:
    default:
      outputPortType: API
      semantics:
        $ref: '#/product/semantics/payloads/default'
```

For interfaces with multiple payloads, `bindings` identifies each applicable profile by API operation and, where needed, response status and media type. Each binding MUST include an `operationId` unique within the API specification and a `semantics` reference to one named profile under `#/product/semantics/payloads/`. The API specification remains the authority for the operation and response definitions.

> Example of bindings for two API responses:

```yml
product:
  dataAccess:
    default:
      outputPortType: API
      specsURL: https://example.org/openapi.yaml
      semantics:
        bindings:
          - operationId: getAccount
            status: '200'
            mediaType: application/json
            semantics:
              $ref: '#/product/semantics/payloads/default'
          - operationId: listTransactions
            status: '200'
            mediaType: application/json
            semantics:
              $ref: '#/product/semantics/payloads/transactions'
```

| Element name | Type | Options | Description |
|---|---|---|---|
| **semantics** | reference object or object | OPTIONAL | On a Data Access profile, either a single reference to a named payload profile or an object containing `bindings`. |
| **bindings** | array | REQUIRED for multiple selectors | List of at least one operation-to-payload binding; no maximum number is specified. Each entry contains `operationId` and `semantics` and may include `status` and `mediaType`. |
| **operationId** | string | REQUIRED in each access binding | Identifier of an operation in the interface's API specification. Minimum 1 character; no maximum length is specified. |
| **status** | string | OPTIONAL | Three-digit HTTP status in the range `100`–`599`, or `default` for the response named `default` in the API specification. HTTP status codes are defined by [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-15). |
| **mediaType** | string | OPTIONAL | Media type of the response representation, such as `application/json`; see [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.3). Minimum 1 character; no maximum length is specified. The schema does not validate media-type syntax. |
| **semantics** (binding) | reference object | REQUIRED in each access binding | Reference to one named semantic payload profile. |

An omitted `status` or `mediaType` selects all values of that dimension. Bindings for the same operation MUST NOT overlap: for example, a binding without `status` overlaps one for `'200'`. A profile that applies to several responses must describe each covered payload. Unlisted operations and responses make no semantic claim. Escape `~` as `~0` and `/` as `~1` in profile names used in JSON Pointer references.

## Reference resolution and validation

Resolve each relative `$ref` URI against the document containing it. Fragments in references to ODPS objects use JSON Pointer into the referenced or containing document. Resolution MUST detect cycles and preserve the base URI of each loaded document.

Data Access bindings are resolved against the **effective product document** after an external `product.semantics` object is loaded. Thus `#/product/semantics/payloads/default` targets the same effective location whether the semantics object is inline or external. Source names in external profiles are checked against that effective semantics object's `sources`.

A direct reference to a semantic document has no sibling fields: its format and other metadata must be determined from the referenced artifact or its transport. Use a referenced ODPS profile with `format`, `spec` and optional metadata when those details must be carried in ODPS. Structural validation does not require network access. When checked, malformed references, missing local files and unknown source names are errors. An inline profile with a format outside the list is invalid. If a listed format has no available parser, content validation is reported as not checked; unreachable remote resources are reported as unresolved. Syntax validity does not establish semantic correctness, approval or conformance. Validation against the API specification is a separate check.

Include local semantic documents and profile files when creating a portable package, preserving or consistently rewriting relative paths. Identify unresolved external dependencies. The schema does not require a particular vocabulary service, RDF format, data contract or generation tool. The existing `product.details.<language>.standards` field retains its existing meaning and is not a conformity assertion.
