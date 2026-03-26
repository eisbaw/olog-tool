---
id: TASK-0021
title: Add ~10 demo examples showcasing olog toolkit capabilities
status: Done
assignee: []
created_date: '2026-03-26 22:56'
updated_date: '2026-03-26 23:02'
labels: []
dependencies: []
priority: medium
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Create additional example olog YAML files under examples/ that demonstrate the full range of what the toolkit can do. Each example should be a realistic, self-contained domain model. Aim for ~10 examples covering: (1) a firmware register map with constraints, (2) a REST API domain model, (3) a state machine modeled structurally, (4) a multi-team integration scenario with two ologs and a functor mapping, (5) a classification/subtyping example using pullbacks, (6) a variant/union type example using coproducts, (7) a product type example, (8) a pushout/quotient example, (9) an injective/surjective aspect example, (10) a real-world software domain (e.g. git objects, file system, or similar). Examples should exercise: validate, render, generate, verify (Z3), check-path, export-lean, and functor checking. Include a brief comment header in each YAML explaining what it demonstrates.
<!-- SECTION:DESCRIPTION:END -->
