---
id: TASK-0019
title: Improve check-path exit code semantics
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
CLI check-path returns exit code 1 when Z3 says satisfiable=True (counterexample exists, paths NOT equal). This is semantically correct but confusing because 'satisfiable=True' sounds like success. Consider a wrapper type like PathEqualityResult(equal: bool) instead of reusing Z3Result with inverted semantics.
<!-- SECTION:DESCRIPTION:END -->
