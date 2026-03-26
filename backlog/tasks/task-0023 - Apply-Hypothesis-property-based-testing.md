---
id: TASK-0023
title: Apply Hypothesis property-based testing
status: To Do
assignee: []
created_date: '2026-03-26 23:10'
labels: []
dependencies: []
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Add Hypothesis (hypothesis.works) property-based tests using bounded constrained randomized generation. Key strategies:

(1) Generate random valid ologs: random types with valid labels, random aspects between them, random composable paths, random facts with matching endpoints. Use @st.composite to build olog generators that satisfy structural invariants.

(2) Test round-trip properties: generate olog -> serialize to YAML -> parse back -> assert equal. Generate olog -> render DOT -> assert no crash. Generate olog -> generate Pydantic -> assert valid Python.

(3) Test validator properties: any randomly generated valid olog passes validation. Any olog with a deliberately broken invariant (dangling aspect, uncomposable path, endpoint mismatch) fails validation.

(4) Test Z3 properties: declared facts are always provably equal. Identity paths (empty composition) are always equal to themselves. Randomly generated non-declared paths are not provably equal (probabilistic).

(5) Test functor properties: identity functor always passes. Random type/aspect remapping that preserves structure passes. Random remapping that breaks source/target fails.

(6) Test extractor properties: extract from generated Python source -> parse result -> validate passes.

Add hypothesis to shell.nix. Use @settings(max_examples=50) to keep CI fast. Use @seed for reproducibility where needed.
<!-- SECTION:DESCRIPTION:END -->
