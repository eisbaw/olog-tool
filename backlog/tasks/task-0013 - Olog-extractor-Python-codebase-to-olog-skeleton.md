---
id: TASK-0013
title: 'Olog extractor: Python codebase to olog skeleton'
status: Done
assignee: []
created_date: '2026-03-26 12:30'
updated_date: '2026-03-26 22:10'
labels: []
dependencies: []
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Parse Python source code (AST + type hints) to extract a draft olog YAML. Classes/dataclasses/Pydantic models become types, typed fields referencing other classes become aspects (arrows). Flag non-functional relationships (List, Set, Dict fields) for user resolution. Output a draft olog YAML with TODOs for ambiguities. Designed to feed into the Claude Code skill for refinement.
<!-- SECTION:DESCRIPTION:END -->
