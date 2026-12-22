# Data Semantics

**Development version.** This proposed ODPS 4.3 component may change before release.

The optional `product.semantics` component describes the meaning of the product and its payloads.

## Attributes and elements

> Example: a product description, a vocabulary source and named payload profiles.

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

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **semantics** | object | - | OPTIONAL for a product. Top-level component. Supply an inline object or a reference to a complete object. It MUST contain `productSemantics`, `payloads`, or both; a product description can stand alone. |
| **productSemantics** | object | - | OPTIONAL; provide this, `payloads`, or both. Semantic description of the product as a whole. This example uses an inline document; a standalone `$ref` is also permitted. |
| **format** | attribute | string | REQUIRED for an inline document. Semantic document media type; see the supported formats table below. Media type names follow [RFC 6838](https://www.rfc-editor.org/rfc/rfc6838.html). |
| **spec** | attribute | string | OPTIONAL. Complete semantic document as text; without it an inline profile contains metadata only. Minimum 1 character; no maximum length is specified. To reference external content, use a standalone `$ref` instead. |
| **version** | attribute | string | OPTIONAL. Version of this semantic document, distinct from the product, vocabulary and source-system versions. Minimum 1 character; no maximum length or versioning standard is specified. |
| **description** (document) | attribute | string | OPTIONAL. Human-readable summary of the document. Minimum 1 character; no maximum length is specified. |
| **sources** (document) | array | string | OPTIONAL. At least one unique identifier defined in `product.semantics.sources`; each identifier has at least 1 character. No maximum list or identifier length is specified. |
| **sources** (semantics) | object | - | OPTIONAL. Named source systems shared by the descriptions. Each key is a source identifier, such as `enterpriseGlossary`. The object MUST contain at least one entry when present; no maximum number or key length is specified. |
| **payloads** | object | - | OPTIONAL. Named payload semantic profiles. No maximum number or profile-name length is specified. Include `productSemantics`, `payloads`, or both. MUST include `default`; additional profiles MAY describe other payloads. Each value uses inline semantic document fields, a reference to an external semantic document or profile, or the assessment wrapper described below. |
| **default** | object | - | REQUIRED when `payloads` is present. The default named payload profile. The requirement also applies after an external semantics object is resolved. |
| **$ref** | URI-reference | - | REQUIRED in a reference object. References an external semantics object, semantic document or complete product or payload profile. A reference object MUST contain only `$ref`. Referenced product profiles MUST meet inline document requirements; referenced payload profiles MAY use the assessment wrapper. Minimum 1 character; no maximum length is specified. URI references follow [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html); internal JSON Pointer fragments follow [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html). |


## Payload semantics assessment

> Example: assessment of an artifact and the observed fields in its scope. The method URI is a placeholder; the detailed [assessment report](semantics-examples/assessment-report.json) includes a partial search.

```yaml
product:
  semantics:
    payloads:
      default:
        artifact:
          $ref: ./weather-semantics.json
        artifactVersion: '1.0'
        report:
          $ref: ./assessment-report.json
        assessment:
          coverage: 67
          method: urn:example:field-coverage-v1-draft
          assessedAt: '2026-12-09T10:00:00Z'
          summary: >-
            Two of three evaluated fields have proposed or accepted mappings.
            A fourth observed field has only a partial search and is excluded.
```

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **artifact** | object | - | REQUIRED in the wrapper. The semantic artifact being assessed, as an inline document or standalone reference; separate from the assessment. |
| **report** (payload profile) | object | - | OPTIONAL standalone `$ref` to the detailed assessment and process report for this artifact. |
| **artifactVersion** | attribute | string | OPTIONAL version of a referenced artifact. Use the inline document's `version` for an inline artifact; if both are supplied, they MUST identify the same version. Minimum 1 character. |
| **assessment** | object | - | OPTIONAL compact assessment of this artifact and a defined payload scope at a particular time. All assessment attributes below are OPTIONAL. Existing unwrapped profiles remain valid; access bindings target the profile name. |
| **overallScore** | attribute | integer, 0–100 | Method-defined summary score, 0–100 inclusive. |
| **coverage** | attribute | integer, 0–100 | Coverage of assessed fields by semantic descriptions or vocabulary mappings, as defined by the method, 0–100. |
| **mappingConfidence** | attribute | integer, 0–100 | Method-based estimate of confidence in field-to-concept mappings, 0–100. |
| **semanticCompleteness** | attribute | integer, 0–100 | Extent to which information needed to interpret applicable fields is available, 0–100. |
| **consistency** | attribute | integer, 0–100 | Extent to which assessed semantics and available sources are free of detected contradictions, 0–100. |
| **structuralValidity** | attribute | string, `valid`, `invalid`, `notEvaluated` | Exactly `valid`, `invalid`, or `notEvaluated`. |
| **traceability** | attribute | integer, 0–100 | Extent to which mappings and descriptions have identifiable evidence or provenance, 0–100. |
| **summary** | attribute | string | Concise description of deficiencies, uncertainty, and problems. Minimum 1 character. |
| **method** | attribute | URI-reference | Identifier or reference for the method and its version; minimum 1 character. |
| **assessedAt** | attribute | string | Assessment timestamp in RFC 3339 `date-time` format. |


| Interpretation | Meaning |
| --- | --- |
| Missing results | An omitted numeric value means unavailable or not assessed, not zero. Omitted `structuralValidity` means no result supplied; `notEvaluated` explicitly records that the check was not performed. |
| Coverage and completeness | Coverage applies only to assessed fields; a sample covers only observed fields. Completeness depends on the field and use case, such as whether a measurement needs a unit. |
| Confidence and validity | Mapping confidence is an estimate, not measured accuracy or a calibrated probability without supporting evidence. Structural validity checks syntax and applicable rules, not semantic correctness. |
| Scope, version and time | Identify the scope in the method, summary or report; the version using an immutable reference, inline `version` or `artifactVersion`; and the time using `assessedAt`. Missing details prevent establishing the exact scope, version or time. If the artifact or scope changes, an earlier assessment MUST NOT be assumed to apply. |
| Comparability and review | ODPS prescribes no universal formula or weights; results from different methods are not automatically comparable. A summary or acceptance does not imply human review or approval. |

### Interoperable assessment report profile

The optional [assessment report JSON Schema](schema/assessment-report.json) defines an unreleased JSON report profile; existing reports and other methods remain valid.

| Component | Requirements and interpretation |
| --- | --- |
| Profile and reference | `report` uses a standalone `$ref`; it does not itself declare a media type. Transport metadata or a publishing agreement can specify `application/json`. A validator SHOULD use a trusted local schema instead of automatically fetching an arbitrary `profileSchema` URI. |
| Artifact and scope | Record the artifact, available version, scope, path notation, method and assessment time. Resolve relative `profileSchema` and artifact references against the report. Observed and schema-declared types are separate; do not infer one from the other. The profile does not prescribe the semantic artifact representation. |
| `process` and `context` | Record observable steps, not private reasoning. Context records whether source types and field paths were recorded, redacted or unavailable, and whether payload values were sent to the model. An explicitly empty source list differs from unavailable information. Context fields outside the assessed scope do not enter the coverage denominator; optional `pathNotation` describes context paths when needed. |
| `phases` | Phases are ordered and identified, recording kind, status and whether field results were recorded, redacted or unavailable. `dependsOn` refers only to earlier phases. Method, model and timing may be recorded. Producers MUST represent performed steps and use redacted or unavailable states when appropriate. |
| Searches and candidates | Distinguish `queryOrigin` from `searchMethod`, service from cache when known, and successful empty results from failures or unperformed searches. Query text may be included, redacted or unavailable. An omitted candidate list means identifiers were not recorded; an empty list is explicitly empty. Counts and lists MUST NOT be fabricated for failed or unperformed searches. |
| Evidence and outcomes | Record available concept URIs, source labels and definitions, vocabulary provenance, typed scores and proposed, accepted, rejected, unresolved or unevaluated outcomes. A candidate or proposal is not an accepted mapping; model explanations are evidence, not vocabulary definitions. A recorded acceptance does not itself establish human review. |
| Privacy | Query text, model and review details are optional. Payload values, credentials, private prompts and sensitive query or context text MUST NOT be included merely to satisfy this profile; disclose only what the data owner authorizes. |
| Validation | `process`, `fields` and `metrics` MUST conform to the profile schema and applicable arithmetic. Envelope validation alone does not validate a referenced report, resolve its sources or verify its claims. A partial, failed or unperformed search is not a successful zero-candidate search. |
| `suitability` | An assessment phase MAY record `suitable`, `related_but_unsuitable`, `no_suitable_candidate` or `uncertain`. |
| `semanticRelation` | An assessment phase MAY record `equivalent`, `candidate_narrower`, `candidate_broader`, `different` or `unknown`. Classification and confidence do not prove the relationship or mapping is correct. |
| `relatedCandidateUri` | Identifies a candidate used as review evidence and MUST occur in that phase field result's `candidateUris`; it does not select or accept a mapping. |

### Field coverage method v1

`odps-field-coverage-v1-draft` is an ODPS development method, not an external standard or permanent public identifier.

| Report metric | Details |
|---|---|
| `candidateCoverage` | Retrieval coverage; not a mapping or correctness rate. <br>**Numerator:** Those fields with one or more returned candidates. **Denominator:** Fields whose candidate search is `complete`. |
| `mappingCoverage` | Includes proposals; not an approval or correctness rate. <br>**Numerator:** Those fields marked `proposed` or `accepted`. **Denominator:** Complete-search fields with a mapping status other than `notEvaluated`. |
| `acceptedCoverage` | Recorded acceptances; not automatically a human review rate. <br>**Numerator:** Those fields marked `accepted`. **Denominator:** The same evaluated fields as `mappingCoverage`. |

| Rule | Meaning |
| --- | --- |
| Calculation | A report using this method MUST provide numerator, denominator and integer result for each applicable metric. Count unique field paths within scope. For a nonzero denominator, calculate `floor((200 × numerator + denominator) / (2 × denominator))`, rounding halves upward. Omit a metric with a zero denominator. |
| Exclusions | Exclude partial, failed or unperformed searches from denominators and retain them in the detailed report. Exclude unevaluated mappings from the two mapping denominators. This retrieval-assisted method can exclude valid manual mappings without completed searches; other methods may assess them. |
| Interpretation | Consider denominators and exclusions. Sample results apply only to observed fields; methods and scopes are not automatically comparable. None of these ratios is confidence, precision, recall, semantic correctness or a calibrated probability. |
| ODPS `coverage` | `mappingCoverage` MAY populate `assessment.coverage` only when the method and scope make clear that proposals are included. The three ratios are not interchangeable. |
| Calibration | A claim of calibrated semantic correctness needs an evaluation or calibration method and reference-set identifiers, plus supporting evidence; identifiers alone do not prove calibration. Accurate lexical distance is not semantic calibration. |
| Report consistency | Resolve `artifact.reference` relative to the report. When comparing the report to its enclosing assessment, their method and scope must be consistent. Structural validation need not fetch remote content. |

### Candidate matching methods

The following methods are informative examples. `assessment.method` identifies a method and version by URI-reference; it is not a fixed enumeration and does not mandate a provider, model, vocabulary, threshold or automatic approval.

| Method | Evidence and limits |
|---|---|
| Exact label match | Compare labels after a documented normalization; the normalized labels are equal or unequal. A lexical match identifies candidates, not equivalent meanings. Several concepts can share a label. |
| [Normalized Levenshtein similarity](https://xlinux.nist.gov/dads/HTML/Levenshtein.html) | For normalized strings `a` and `b`, `1 - d(a,b) / max(length(a), length(b))`, where `d` is the minimum number of single-character insertions, deletions and substitutions. Define the result as `1` if both strings are empty. Multiply by 100 if presenting a 0–100 scale. Measures spelling similarity on the normalized strings, not semantic equivalence. An ontology-matching example uses this normalization of edit distance. |
| Embedding cosine similarity | For nonzero text embedding vectors `u` and `v`, `(u · v) / (‖u‖ ‖v‖)`. Record the embedding model, version, input text and preprocessing. Estimates similarity in the model's vector space. The result is typically between -1 and 1; it is not itself a probability of a correct mapping. Similar or related concepts need not be interchangeable. |
| Vocabulary mapping relation | Inspect explicit relations such as SKOS `exactMatch` or `closeMatch` between concepts. A declared relation is semantic evidence with the scope and provenance of its source. An identical label is not a `skos:exactMatch` assertion; SKOS mapping properties relate concepts, not an unnamed JSON field directly to a concept. |

| Assessment practice | Meaning |
| --- | --- |
| Scores and confidence | These formulas do not by themselves define `mappingConfidence`. A candidate may have a lexical score while semantic confidence is unavailable. Record the score and method in the report; omit `mappingConfidence` unless mappings have been assessed. A scope-level confidence is distinct from individual candidate scores. |
| Method and evidence | Record applicable scope, normalization, model and version, candidate scores, vocabulary provenance and review decisions. Document score combinations and thresholds, including handling of missing definitions, ambiguous candidates and unassessed fields. A scored suggestion is not automatically accepted. |
| Evaluation | An LLM's output or self-reported confidence is not automatically calibrated. Support accuracy or probability claims with an independently reviewed reference set and explicit evaluation or calibration method. Scores from different models, versions, methods or scopes are not directly comparable without evidence. |
| References | [Ontology matching proceedings](https://moex.inria.fr/files/reports/ISWC2019-OM-ws.pdf), [Sentence Transformers](https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html), and [SKOS mapping properties](https://www.w3.org/TR/skos-reference/#mapping). |

### Semantic source fields

Sources describe supporting systems; they do not assert vocabulary approval or conformance. Avoid credentials in metadata.

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **name** | attribute | string | REQUIRED for each source system. Human-readable source system name, when `sources` is provided. Minimum 1 character; no maximum length is specified. |
| **type** | attribute | string | OPTIONAL. Extensible description of the system type, such as `vocabulary-service` or `semantic-repository`. Minimum 1 character; no maximum length is specified. |
| **url** | URI-reference | - | OPTIONAL. Location of a human-readable service or repository. URI-reference per [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html); minimum 1 character, no maximum length specified. |
| **apiURL** | URI-reference | - | OPTIONAL. Machine-readable service endpoint. URI-reference per [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986.html); minimum 1 character, no maximum length specified. |
| **description** | attribute | string | OPTIONAL. Explanation of the source system's role. Minimum 1 character; no maximum length is specified. |


### Semantic document formats

An inline document's `format` MUST be one of the following. A listed format does not guarantee that a validator can parse it.

| Format | Details |
|---|---|
| [Turtle](https://www.w3.org/TR/turtle/) | `text/turtle`; `.ttl`. Human-readable RDF graph serialization. |
| [RDF/XML](https://www.w3.org/TR/rdf-syntax-grammar/) | `application/rdf+xml`; `.rdf`, `.owl`. XML serialization of an RDF graph. |
| [JSON-LD](https://www.w3.org/TR/json-ld11/) | `application/ld+json`; `.jsonld`. JSON-based linked-data format that can represent RDF. |
| [N-Triples](https://www.w3.org/TR/n-triples/) | `application/n-triples`; `.nt`. Line-oriented RDF graph serialization. |
| [TriG](https://www.w3.org/TR/trig/) | `application/trig`; `.trig`. Turtle-based RDF dataset serialization, including named graphs. |
| [N-Quads](https://www.w3.org/TR/n-quads/) | `application/n-quads`; `.nq`. Line-oriented RDF dataset serialization. |
| [JSON](https://www.rfc-editor.org/rfc/rfc8259.html) | `application/json`; `.json`. General-purpose JSON; the semantic document's own model defines its meaning. |
| [YAML](https://www.rfc-editor.org/rfc/rfc9512.html) | `application/yaml`; `.yaml`, `.yml`. General-purpose YAML; the semantic document's own model defines its meaning. |

| Interpretation | Meaning |
| --- | --- |
| RDF, JSON and YAML | RDF is a data model; its formats serialize graphs or datasets. JSON and YAML alone do not define semantic relationships. Their documented model or vocabulary supplies meaning. |
| Inline content | `spec` is a string; inline JSON or YAML is written as text, not as nested objects. |
| External documents | A standalone `$ref` has no format metadata; content or transport can identify it. Extensions are conventions, not guarantees. Reference an ODPS profile when `format` and source metadata must be recorded in ODPS. |

## Data Access bindings

> Example: two API operations bind to named semantic payload profiles.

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

| <div style="width:150px">Element name</div> | Type | Options | Description |
|---|---|---|---|
| **semantics** | object | - | OPTIONAL. On a Data Access profile, either a single reference to a named payload profile or an object containing `bindings`. |
| **bindings** | array | - | REQUIRED for multiple selectors. List of at least one operation-to-payload binding; no maximum number is specified. Each entry contains `operationId` and `semantics` and may include `status` and `mediaType`. |
| **operationId** | attribute | string | REQUIRED in each access binding. Identifier of an operation in the interface's API specification. Minimum 1 character; no maximum length is specified. |
| **status** | attribute | string | OPTIONAL. Three-digit HTTP status in the range `100`–`599`, or `default` for the response named `default` in the API specification. HTTP status codes are defined by [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-15). |
| **mediaType** | attribute | string | OPTIONAL. Media type of the response representation, such as `application/json`; see [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.3). Minimum 1 character; no maximum length is specified. The schema does not validate media-type syntax. |
| **semantics** (binding) | object | - | REQUIRED in each access binding. Reference to one named semantic payload profile. |


| Binding rule | Meaning |
| --- | --- |
| Single payload | A Data Access profile MAY use a single reference to a named payload profile. Several access profiles MAY reference the same profile. |
| Multiple payloads | Each binding MUST specify an `operationId` unique within the API specification and a reference to one named profile under `#/product/semantics/payloads/`. The API specification defines operations and responses. |
| Selectors | Omitted `status` or `mediaType` selects all values of that dimension. Bindings for the same operation MUST NOT overlap; an omitted status overlaps `'200'`. |
| Coverage | A profile applying to several responses must describe each covered payload. Unlisted operations and responses make no semantic claim. |
| JSON Pointer | Escape `~` as `~0` and `/` as `~1` in profile names. |

## Reference resolution and validation

| Topic | Requirement or behavior |
| --- | --- |
| Relative references | Resolve each relative `$ref` against the containing document. ODPS object fragments use JSON Pointer. Resolution MUST detect cycles and preserve each loaded document's base URI. |
| Effective product | Resolve Data Access bindings against the effective product after loading external `product.semantics`. Check source names in external profiles against the effective semantics object's `sources`. |
| Direct documents | A direct document reference has no sibling metadata. Use a referenced ODPS profile when format, content or source metadata must be carried in ODPS. See the [external profile example](semantics-examples/product.yaml). |
| Structural validation | Network access is not required. When checked, malformed references, missing local files, unknown source names and invalid inline formats are errors. Unreachable remote resources are unresolved; unsupported content parsers result in a not-checked content validation. |
| Separate checks | Syntax validity does not establish semantic correctness, approval or conformance; validation against an API specification is separate. The schema does not require a particular vocabulary service, RDF format, data contract or generation tool. `product.details.<language>.standards` retains its existing meaning and is not a conformity assertion. |
| Portable packages | Include local semantic documents and profiles, preserve or consistently rewrite relative paths, and identify unresolved external dependencies. |

### Design rationale

| Reference | Relevance and limits |
| --- | --- |
| [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/) | Separates dimensions, metrics, measurements and provenance; it does not prescribe these ODPS dimensions, calculations or weights. |
| [SHACL](https://www.w3.org/TR/shacl/) | Validates RDF graph constraints; conformance does not establish semantic correctness. |
| [Ontology Alignment Evaluation Initiative](https://oaei.ontologymatching.org/) | Reference-alignment precision and recall are different from confidence estimates in live assessments. |
| [FHIR mapping quality review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13687643/) | Illustrates distinctions between coverage, correctness, terminology accuracy and conformance in a domain-specific research framework; it does not define this ODPS profile. |
