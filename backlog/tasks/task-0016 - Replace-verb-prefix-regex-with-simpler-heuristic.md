---
id: TASK-0016
title: Replace verb-prefix regex with simpler heuristic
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
The validator's verb-prefix regex (validate.py lines 111-115) is a hardcoded open list that will constantly need extending. Replace with a simpler heuristic like 'first word is not an article or noun' or make the verb list configurable. This is a warning not an error, so false negatives are acceptable.
<!-- SECTION:DESCRIPTION:END -->
