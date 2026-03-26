---
id: TASK-0024
title: Replace regex C extractor with tree-sitter parser
status: To Do
assignee: []
created_date: '2026-03-26 23:12'
labels: []
dependencies: []
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The current C extractor (extract_c.py) uses regex heuristics which fail on: nested structs, bitfields, function pointer fields, preprocessor macros, multi-line declarations, anonymous structs/unions, flexible array members, and complex typedef chains.

Replace with tree-sitter-c which gives a real AST. The tree-sitter Python bindings (py-tree-sitter + tree-sitter-c grammar) are available in nixpkgs as python313Packages.tree-sitter.

Implementation:
- Add tree-sitter and tree-sitter-c to shell.nix
- Rewrite extract_c.py to walk the tree-sitter CST
- Extract struct_specifier, enum_specifier, typedef nodes
- Walk field_declaration nodes within structs for aspects
- Handle pointer_declarator, array_declarator, function_declarator
- Properly skip primitive types via the type node kind (not string matching)
- Handle typedef struct { ... } name_t; patterns via the typedef_declaration node
- Preserve the same output format (dict compatible with olog YAML)
- Update tests with more complex C inputs (nested structs, bitfields, function pointers)
<!-- SECTION:DESCRIPTION:END -->
