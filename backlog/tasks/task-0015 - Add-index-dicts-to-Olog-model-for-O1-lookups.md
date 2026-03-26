---
id: TASK-0015
title: Add index dicts to Olog model for O(1) lookups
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
type_by_id(), aspect_by_id(), type_ids(), aspect_ids(), aspects_from(), aspects_to() are all O(n) linear scans. These are called repeatedly during validation, rendering, Z3 encoding. Add @cached_property index dicts built on first access via model_post_init. The model is effectively immutable after construction so caching is safe.
<!-- SECTION:DESCRIPTION:END -->
