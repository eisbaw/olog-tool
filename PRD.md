# Product Requirements Document: olog tooling

## Vision

Make ologs practical for software and firmware engineers. The theory exists (Spivak & Kent, 2011) but the tooling does not. This project bridges that gap with a Python toolkit and a Claude Code skill that together let engineers model, validate, verify, and visualize their domains using ologs — without needing to learn category theory first.

See [olog_intro.md](olog_intro.md) for a condensed introduction to the underlying theory.

## Problem

Engineers already model their domains informally — in comments, architecture docs, whiteboard sketches, UML diagrams, or just in their heads. These models have three recurring problems:

1. **Implicit constraints.** Relationships and invariants exist but are not written down. They surface as bugs when violated.
2. **No verification.** There is no way to ask "is my model consistent?" or "does this interface contract actually hold?" until you hit a failure in test or production.
3. **No composability.** Two teams' models of overlapping domains cannot be formally aligned. Integration is always ad-hoc.

Ologs solve all three — but only if there is tooling that makes them accessible.

## Goals

### G1: Define a file format for ologs
A YAML schema that captures types, aspects, commutative diagrams, and extended constructs (pullbacks, products, coproducts, pushouts, images, singletons, empty types). Must be human-readable and git-diffable.

### G2: Parse, validate, and render ologs
A Python library and CLI that reads olog YAML files, validates them against structural rules and rules of good practice, and renders them as Graphviz diagrams (PNG/SVG).

### G3: Generate code from ologs
Generate Pydantic models and JSON Schema from an olog. Each type becomes a class, each aspect becomes a field, commutative diagram constraints become validators.

### G4: Formal verification with Z3
Encode olog constraints as SMT formulas using z3-solver. Support:
- Consistency checking (is the olog satisfiable?)
- Path equality verification (are two paths provably equal given declared facts?)
- Functor verification (does a mapping between ologs preserve all facts?)
- Counterexample generation (find instances that violate a proposed fact)

### G5: Lean 4 export for theorem proving
Generate Lean 4 code from an olog so users can write and check proofs about their domain model using Mathlib's category theory library.

### G6: Functor checking
Given two ologs and a proposed mapping, verify it is a valid functor. This enables formal integration checking between subsystems.

### G7: Extract ologs from existing code
Parse Python and C source code to extract draft olog skeletons. Classes/structs become types, typed fields become candidate aspects, non-functional relationships are flagged for user resolution.

### G8: Claude Code skill
A conversational interface for olog work:
- Author ologs from natural language domain descriptions
- Validate and critique against rules of good practice
- Explain what an olog means in plain English
- Generate visualization, code, and verification on demand
- Refine extracted olog skeletons

## Non-goals

### NG1: Behavioral modeling
Ologs are structural. We will not attempt to model state machines, sequence diagrams, activity diagrams, or any time-dependent behavior. Use UML/SysML state machines for that.

### NG2: Replacing UML/SysML
This is a complementary tool, not a competitor. See [README.md](README.md) for a detailed comparison.

### NG3: SQL or relational database generation
While the paper shows ologs map to relational schemas, we generate Pydantic models and JSON Schema instead. No SQL/DDL output.

### NG4: Full category theory library
We implement what is needed for ologs, not a general-purpose category theory toolkit. No abstract nonsense beyond what serves the use cases.

### NG5: GUI or web editor
The interface is CLI + Claude Code skill + text editor. No graphical olog editor.

### NG6: Natural language processing
The Claude Code skill helps with authoring, but we do not build NLP pipelines for automatic olog extraction from prose or documentation.

### NG7: Instance management or data loading
We focus on the schema/model layer. Populating ologs with instance data and querying it is out of scope for now.

## Target users

- **Firmware engineers** modeling register maps, peripheral interfaces, configuration spaces, and hardware/software contracts where implicit constraints cause integration bugs.
- **Software engineers** working on complex domains with many interacting types and invariants that need to be explicit and verifiable.
- **Teams doing system integration** who need to formally verify that two subsystems' interface models are compatible.

## Architecture

```
                    olog YAML files
                         |
                    [Parser / Data Model]  (Pydantic)
                         |
          +--------------+--------------+-------------+
          |              |              |             |
     [Validator]   [Graphviz]    [Z3 Backend]   [Lean 4 Export]
          |              |              |             |
     error reports   PNG/SVG     sat/unsat/cex    .lean files
          |              |              |             |
          +--------------+--------------+-------------+
                         |
                    [CLI tool]
                         |
                  [Claude Code skill]
                         |
                  [Code extractors]
                    Python | C
```

## Task backlog

| ID | Title | Priority |
|----|-------|----------|
| TASK-0001 | Set up Python project with shell.nix and justfile | High |
| TASK-0002 | Define olog YAML schema format | High |
| TASK-0003 | Implement olog parser and core data model | High |
| TASK-0004 | Implement olog validator | High |
| TASK-0005 | Implement Graphviz renderer | Medium |
| TASK-0006 | Implement Pydantic model generator | Medium |
| TASK-0007 | Implement functor checker | Medium |
| TASK-0008 | Z3 verification backend | High |
| TASK-0009 | Lean 4 export backend | Medium |
| TASK-0010 | Claude Code skill for ologs | High |
| TASK-0011 | Example ologs from the paper | High |
| TASK-0012 | CLI tool (olog command) | Medium |
| TASK-0013 | Olog extractor: Python codebase | Medium |
| TASK-0014 | Olog extractor: C codebase | Low |

## Dependencies

The natural build order follows data flow:

1. **Project setup** (TASK-0001)
2. **Schema format** (TASK-0002) and **example ologs** (TASK-0011) — can proceed in parallel
3. **Parser and data model** (TASK-0003) — depends on schema format
4. **Validator** (TASK-0004), **renderer** (TASK-0005), **generators** (TASK-0006), **functor checker** (TASK-0007), **Z3** (TASK-0008), **Lean 4** (TASK-0009) — all depend on parser, can proceed in parallel
5. **CLI** (TASK-0012) — integrates all of the above
6. **Extractors** (TASK-0013, TASK-0014) — depend on schema format and parser
7. **Claude Code skill** (TASK-0010) — depends on CLI and all backends being functional

## References

- Spivak, D.I. and Kent, R.E. "Ologs: A Categorical Framework for Knowledge Representation." arXiv:1102.1889 (2011).
- [olog_intro.md](olog_intro.md) — Condensed introduction to olog theory
- [README.md](README.md) — Project overview and UML/SysML comparison
