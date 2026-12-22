# Synthetic context examples

Two examples exercise semantic annotation with richer domain context. `energy/`
contains site electricity observations; `transport/` contains vehicle telemetry.
Each includes a synthetic six-field JSON payload, intended field meanings, and
a `sources/` folder containing a draft ODPS product, use cases, an ODPC catalog,
and an ODPG graph. The ODPS, catalog, graph, use cases and their relationships
are illustrative and do not describe an operational data product. Units and
measurement conventions are intentionally left unspecified unless documented.

The payloads and reference meanings come from the SDK Semantics benchmark. The
context documents were authored for this comparison. See [RESULTS.md](RESULTS.md)
for the prior live results, controlled follow-up and limitations. These examples
are not an independently reviewed accuracy benchmark.
