# Results: energy and transport context examples

Run against the merged SDK context builder and the current Professional Semantics workflow. For each synthetic payload, the first analysis used field paths and types only; the second used the same payload plus LLM-derived context from the four documents in its `sources/` folder. Both used `gpt-5.2`, batch SPARQL and REST fallback with initially empty, separate cache namespaces. The initial search budget was 60 seconds; follow-up searches can exceed it. These are single runs: model choices and live service timing can vary.

The source product and use cases are synthetic. Their descriptions define the intended concepts, but no independent domain reviewer checked these runs. A candidate label alone is not proof of a correct vocabulary mapping. The existing SDK benchmark judgments are provisional and cover only some URIs. A proposed mapping is not an accepted annotation.

## Energy

Both runs proposed the same concepts for electricity consumption, electricity generation, electrical power and voltage, and left measurement time unresolved. The important difference was the `current` field:

| Field | Payload only | With derived context |
|---|---|---|
| `current` | [electric current](https://lod.nal.usda.gov/nalt/36152) | [telluric currents](http://aims.fao.org/aos/agrovoc/c_195cd260) |

The synthetic specification defines `current` as electric current in a site meter. The derived context included that distinction. Nevertheless, the model selected telluric currents, whose returned definition describes currents moving underground or through the sea. Its own reason called the candidate overly specific and weakly supported. The workflow recorded it as a proposal at the initial assessment, so it did not perform a follow-up search for `electric current`. In the payload-only run, the model rejected the initial candidates, suggested `electric current`, and selected that exact vocabulary label on the expansion round. This is an incorrect proposal for the defined meter field, not evidence that context inherently worsens matching.

Each run proposed five fields and left one unresolved, but the equal proposal counts conceal the different `current` quality. All six field searches were marked complete in both runs. The context-aware analysis returned exit code 1 because the context builder's 2,200-character rendering omitted three of its full artifact's statements; the artifact retained them. No context statements or citations were discarded during source-evidence validation.

## Transport

| Field | Payload only | With derived context |
|---|---|---|
| `vehicle_speed` | unresolved | unresolved |
| `distance_travelled` | unresolved | unresolved |
| `latitude` | latitude, YSO GTK URI | same URI |
| `longitude` | longitude, AGROVOC URI; search partial | longitude, NALT URI; search complete |
| `fuel_consumption` | fuel consumption, YSO AFO URI | same URI |
| `vehicle_type` | unresolved | unresolved |

Both runs proposed three fields and left three unresolved. The changed `longitude` URI in the context run is one the existing benchmark provisionally judged consistent with geographical longitude; the payload-only search was partial, so this is not a controlled accuracy improvement attributable to context. The existing benchmark marks the selected `latitude` URI as uncertain and the `fuel_consumption` URI as provisionally consistent. Model and domain review remain necessary.

The context-aware analysis returned exit code 1 because three context statements were omitted from the bounded rendering; the full artifact retained them. The payload-only run also returned exit code 1 because the longitude field search was partial. No context statements or citations were discarded during source-evidence validation.

## Measured attempts

| Case and step | Seconds | SPARQL attempts | REST attempts | Model calls |
|---|---:|---:|---:|---:|
| Energy: build context | 21.55 | 0 | 0 | 1 |
| Energy: payload-only analysis | 59.35 | 2 | 6 | 3 |
| Energy: context analysis | 48.74 | 2 | 5 | 3 |
| Transport: build context | 22.15 | 0 | 0 | 1 |
| Transport: payload-only analysis | 85.01 | 2 | 10 | 4 |
| Transport: context analysis | 69.87 | 2 | 8 | 3 |

HTTP counts are attempts, not necessarily successful unique searches. Context-building time is separate from context analysis. Independent runs had independent caches; timings and counts cannot establish a general performance advantage. Synthetic source documents, field paths and types were sent to the configured model; sample payload values were not sent. Vocabulary services received field or model-suggested search terms.

Full reports, semantic profiles, context artifacts and per-step metrics were retained in the original local test workspace and are not included here.

## Suitability-handling follow-up

An offline regression test exercises both six-field synthetic payloads with controlled vocabulary and model responses. In the electricity case, it reproduces the earlier failure: the only initial candidate for `current` is an overly narrow telluric-current concept. The model fixture classifies it as related but unsuitable, the workflow searches `electric current`, and the final report proposes the suitable synthetic electric-current concept while retaining the rejected candidate as evidence. The transport payload also passes the controlled workflow. These are deterministic functional tests, not new live vocabulary results and not an accuracy measurement.

The updated workflow has not yet been evaluated against live model and vocabulary services; no new live result is claimed.

Separate interoperability check: the new suitability fields are aligned between the SDK's bundled report schema and the ODPS 4.3 draft schema. An existing SDK-generated report from the earlier energy run nevertheless has pre-existing validation differences against the ODPS draft schema, including SDK-only confidence, evidence and lexical-similarity properties. The baseline report had 112 validation errors before adding the new suitability fields. This work does not claim the full existing report profile is interoperable.
