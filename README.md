# ologs

Python tooling and Claude Code skill for working with **ologs** — a category-theoretic framework for knowledge representation, based on the work of David I. Spivak and Robert E. Kent.

## What is an olog?

An olog (ontology log) is a formal, human-readable way to model a domain using category theory. It consists of:

- **Types** (boxes) — labeled with singular indefinite noun phrases ("a person", "an integer")
- **Aspects** (arrows) — functional relationships between types ("has as height (in inches)")
- **Facts** (commutative diagrams) — declarations that two paths through the diagram yield the same result

See [olog_intro.md](olog_intro.md) for a thorough introduction.

## How ologs compare to UML/SysML

On the surface, ologs look like UML class diagrams — boxes and arrows describing a system. The differences are structural, not cosmetic.

### What ologs add

- **Mathematical semantics.** Every arrow is a function, not an informal "association." This forces precision: you cannot draw a vague line between two boxes.
- **Commutative diagrams as first-class facts.** An olog can declare that two different paths yield the same result. UML has no intrinsic equivalent; OCL constraints are bolted-on text, not part of the diagram's meaning.
- **Native formal verification.** Because ologs are categories, they can be fed to SMT solvers (Z3) or proof assistants (Lean 4) to check consistency, find contradictions, or prove properties. UML verification requires external tools and a lossy translation step.
- **Composability via functors.** Two ologs can be formally aligned through a common ground with provable correctness. UML package merge is syntactic with no semantic guarantees.

### What UML/SysML add

- **Behavioral modeling.** Ologs are purely structural. State machines, sequence diagrams, and activity diagrams have no olog equivalent.
- **Non-functional relationships.** UML handles many-to-many associations, aggregation, and composition natively. Ologs require encoding these via fiber products or explicit relation types.
- **Mature tooling.** Decades of editors, code generators, and IDE integration.
- **Industry adoption.** Teams and contractors know UML. Almost nobody knows ologs.

### Summary

|                          | Ologs                        | UML/SysML                      |
|--------------------------|------------------------------|--------------------------------|
| Semantics                | Precise (category theory)    | Informal (natural language spec) |
| Verification             | Native (Z3, Lean)            | Bolted on (OCL, Alloy)         |
| Composability            | Functors (proven correct)    | Package merge (syntactic)      |
| Behavioral modeling      | No                           | Yes (state, sequence, activity)|
| Non-functional relations | Encoding required            | Native                         |
| Tooling                  | This project                 | Decades of tools               |

### When to use which

Ologs are not a replacement for UML/SysML. They are a different layer. UML describes what the boxes and arrows look like. Ologs describe what they mean and whether they are consistent.

For firmware and embedded systems, the practical split is:
- **Ologs** for structural/constraint models (register maps, configuration spaces, interface contracts) where formal guarantees matter.
- **UML/SysML** for behavioral models (boot sequences, protocol flows, state machines) where time and ordering matter.

## Project structure

- `olog_intro.md` — Introduction to ologs (onboarding reference)
- `PRD.md` — Product requirements document (vision, goals, non-goals)
- `backlog/` — Task tracking
- `src/` — Python source (planned)
- `examples/` — Example olog YAML files (planned)

## References

- Spivak, D.I. and Kent, R.E. "Ologs: A Categorical Framework for Knowledge Representation." arXiv:1102.1889 (2011).
