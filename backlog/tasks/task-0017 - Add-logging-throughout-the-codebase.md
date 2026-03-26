---
id: TASK-0017
title: Add logging throughout the codebase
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
No logging.getLogger() calls anywhere. When things go wrong (malformed YAML, Z3 timeout, broken paths), the user gets either a traceback or silence. Add module-level loggers to each module. CLI should configure root logger with --verbose/--quiet flags.
<!-- SECTION:DESCRIPTION:END -->
