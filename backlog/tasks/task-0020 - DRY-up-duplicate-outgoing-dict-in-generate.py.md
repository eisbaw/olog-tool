---
id: TASK-0020
title: DRY up duplicate outgoing dict in generate.py
status: Done
assignee: []
created_date: '2026-03-26 22:46'
updated_date: '2026-03-26 22:51'
labels: []
dependencies: []
priority: low
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Both generate_pydantic and generate_json_schema build the same outgoing dict (type_id -> list of outgoing aspects) independently. Extract to a helper function or add as a method on the Olog model.
<!-- SECTION:DESCRIPTION:END -->
