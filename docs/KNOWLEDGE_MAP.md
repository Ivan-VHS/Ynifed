# Ynifed — knowledge map

This is the reader-facing index for the Ynifed living textbook. It connects the decision archive, YNI federation manifests, language surfaces and proof components while retaining their separate implementation and maturity boundaries.

## Reading routes

- Newcomer: overview → build instructions → architecture → Ynifed core and federation contracts → this map.
- Contributor: choose one owned surface (archive, YNI, Ynifed Data Language, Nexus or proof engine) → its contract → tests and evidence.
- Maintainer: federation map → component status → realization evidence → release history.

The [document graph](../.knowledge/graph.json), [learning paths](../.knowledge/curriculum.yaml) and [glossary](../.knowledge/glossary.toml) provide a local index.

## Canonical material

- [Project overview](../README.md)
- [Getting started](../GETTING_STARTED.md)
- [Architecture](../ARCHITECTURE.md)
- [Ynifed core specification](YNIFED_CORE_SPEC_V0_1.md)
- [Unified documentation standard](UNIFIED_DOCUMENTATION_STANDARD.md)
- [Engineering completeness profile](REPOSITORY_ENGINEERING_COMPLETENESS_V1.md)
- [Change history](../CHANGELOG.md)

## Local knowledge CLI

~~~sh
python tools/repository_knowledge.py verify
python tools/repository_knowledge.py paths
python tools/repository_knowledge.py map
python tools/repository_knowledge.py search "federation manifest"
~~~

The verifier checks canonical paths, graph edges, learning steps and glossary terms. Search runs locally over Markdown documentation. Python 3.11 or newer is required for the standard-library TOML reader.

## Maintenance rule

A capability map is not a maturity claim. The archive, native YNI front end, Ynifed Data Language, Reaper-owned Nexus layer and proof compiler must keep distinct owners, contracts, test evidence and release status. Update the graph when those boundaries move.
