---
id: TASK-0018
title: Fix _extract_inner_type naive comma split for nested generics
status: Done
assignee: []
created_date: '2026-03-26 22:46'
updated_date: '2026-03-26 22:51'
labels: []
dependencies: []
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
extract_python.py _extract_inner_type splits on comma naively. Dict[str, List[Foo]] splits to ['str', ' List[Foo]]'] — trailing bracket breaks class name matching. Either use bracket-aware split or parse via ast module instead of regex.
<!-- SECTION:DESCRIPTION:END -->
