---
id: TASK-0014
title: 'Olog extractor: C codebase to olog skeleton'
status: Done
assignee: []
created_date: '2026-03-26 12:30'
updated_date: '2026-03-26 22:10'
labels: []
dependencies: []
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Parse C source code (structs, typedefs, enums, function signatures) to extract a draft olog YAML. Structs become types, fields with pointer/reference to other structs become aspects. Enums become coproduct candidates. Flag arrays and pointer-to-arrays as non-functional for user resolution. Target use case: firmware register maps, peripheral drivers, state machines.
<!-- SECTION:DESCRIPTION:END -->
