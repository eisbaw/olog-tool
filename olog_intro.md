# Introduction to Ologs

This document condenses the key concepts from "Ologs: A Categorical Framework for Knowledge Representation" by David I. Spivak and Robert E. Kent (arXiv:1102.1889, 2011). It serves as onboarding material for agents and contributors working on this project.

## 1. What is an olog?

An olog is a category whose objects and arrows are labeled with English phrases. It represents a world-view: a precise, formal description of a domain. The word "olog" is short for "ontology log."

An olog is grounded in category theory but designed to be authored by non-mathematicians. The claim is that writing an olog should be "a matter of course rather than a difficult chore."

### Core components

**Types** (objects/boxes): Each box represents a type of thing — a class whose instances share a common distinction. A type is labeled with a singular indefinite noun phrase.

Examples:
- "a person"
- "an integer between 20 and 120"
- "a pair (x, y) where x is a woman and y is a blue automobile owned by x"

**Aspects** (arrows/morphisms): Each arrow represents a functional relationship between types. "Functional" means every instance of the source type maps to exactly one instance of the target type.

Examples:
- "a person" --has as height (in inches)--> "an integer between 20 and 120"
- "a book" --has as first author--> "a person"

**Facts** (commutative diagrams): A fact is the declaration that two paths through the olog give the same result. Facts are marked with a checkmark or expressed as equations.

Example: In an olog with "a person" having aspects "has as parents" (yielding a pair (w, m)) and "has as mother" (yielding a woman), the fact declares that going through "has as parents" and then extracting the woman component gives the same result as going through "has as mother" directly.

## 2. Rules of good practice

### For types (Rule 2.1.1)

The text in a type box should:
1. Begin with "a" or "an"
2. Refer to a distinction made and recognizable by the author
3. Refer to a distinction for which instances can be documented
4. Not end in a punctuation mark
5. Declare all variables in compound structures

### For aspects (Rule 2.2.1)

An aspect is an arrow from a source box to a target box. The arrow text should:
1. Begin with a verb
2. Yield a valid English sentence when read as: source-label, arrow-label, target-label
3. Refer to a functional dependence: each instance of the source type should give rise to a specific instance of the target type

### Invalid aspects

Not every relationship is an aspect. "A person has a child" is not functional — a person may have zero, one, or many children. Such relationships must be modeled differently (as relations via fiber products, or by changing the type to "a set of children").

### For facts (Rule 2.3.4)

A fact declares that two paths (having the same source and target) are equivalent. Every such equivalence should be declared; no fact should be considered too obvious to declare.

## 3. Instances

An olog can be populated with data. This is the "instance" layer:

- **Instances of types**: Each type gets a set of instances. Clicking on "a person" might show {Alice, Bob, Carol}.
- **Instances of aspects**: Each aspect becomes a two-column table mapping source instances to target instances. The aspect "a moon orbits a planet" might map {The Moon -> Earth, Europa -> Jupiter, ...}.
- **Instances of facts**: If a diagram commutes, then for every instance, following either path must give the same answer.

### Relationship to databases

Every olog can be converted to a relational database schema:
- Each type (box) becomes a table
- Each aspect (arrow out of a box) becomes a column in that table
- Each fact (commutative diagram) becomes a constraint

This is not a metaphor — the correspondence is formally precise. A category C naturally generates a database schema, and instance data on C is a functor C -> Set.

## 4. Communication between ologs

Different individuals may have different world-views, each represented by their own olog. The key to integrating them is the mathematical concept of a **functor**.

### Functors

A functor F: C -> D between two ologs maps:
- Each type in C to a type in D
- Each aspect in C to an aspect in D
- Preserving composition and identity

If such a functor exists, then instance data in either olog can be translated to the other. Two teams with aligned ologs can share data with formal guarantees of consistency.

### Common ground

Given two ologs S1 and S2, a common ground is a third olog S with functors to both. This represents what the two world-views agree on. The common ground enables:
- Translation of terminology
- Data integration
- Detection of conflicts

### Information systems

A collection of ologs connected by functors forms an information system. The paper defines machinery for:
- **Direct flow**: pushing instance data from parts to whole
- **Inverse flow**: distributing whole-system data to parts
- **System fusion**: computing the combined view of all component ologs

## 5. Extended constructs (more expressive ologs)

### Limits

**Pullbacks** (fiber products): Given arrows B -> D and C -> D, the pullback A = B x_D C represents "a pair from B and C that agree on their D-value." Used for:
- Intersection/classification: "a customer that is both wealthy and loyal"
- Subtyping: "a dog whose owner is a woman"
- Compound constraints: "a piece of furniture and a space in the house that have the same width"

**Products**: Given types A and B, the product A x B represents all pairs (a, b). Used for combining independent types.

### Colimits

**Coproducts** (disjoint unions): A II B represents "either an A or a B." Used for:
- Union types: "a person or a cat"
- Variant types: "an animal that runs on B or is an animal that is not B"

**Pushouts**: D = B II_A C represents a union of B and C where elements that come from the same A-element are identified. Used for:
- Merging/quotienting: "a cell in the torso or arm" (where shoulder cells are identified)
- Equivalence classes: "a college course where every math course is replaced by the phrase 'too hard'"

### Other constructs

- **Injective aspects**: Declared with a hooked arrow, indicating distinct inputs always yield distinct outputs.
- **Surjective aspects**: Declared with a two-headed arrow, indicating every target instance is hit.
- **Singleton types**: A = {*}, annotated with |A| = 1. Used for specific named instances.
- **Empty types**: A = {}, annotated with |A| = 0. Used for declaring a type has no instances.
- **Images**: Im(f) represents the subset of B that is actually hit by f: A -> B.

## 6. Formal properties

### Categories and presentations

An olog is technically a **presentation** of a category: a graph (types and aspects) together with path equivalences (facts). This separates the graphical part (types and aspects) from the propositional part (facts), which is useful for:
- Defining morphisms between ologs
- Computing with specifications
- Building lattices of theories

### Specifications and satisfaction

A **specification** is a pair (G, E) where G is a graph and E is a set of path equivalences. An instance D: G -> Set **satisfies** (G, E) when every declared path equivalence holds in D. The collection of all specifications forms a lattice ordered by entailment.

### The lattice of theories

Specifications ordered by entailment form a complete lattice. This enables:
- **Contraction**: Remove facts to get a simpler, more general olog
- **Expansion**: Add facts to get a more specific olog
- **Revision**: Contract then expand (discard irrelevant detail, add new facts)
- **Analogy**: Map to a nearby olog in the lattice

## 7. Applications

### Database schema generation

An olog directly generates a database schema. Each box is a table, each arrow is a column (foreign key). Commutative diagrams become constraints. Instance data is literally a functor from the category to Set.

### Primitive recursion

The paper demonstrates that ologs can express primitive recursive functions (factorial, Fibonacci) using coproducts, products, and self-referential structure. This is a proof of expressiveness: ologs are computationally powerful, not just descriptive.

### Mathematical definitions

Mathematical concepts (e.g., pseudo-metric spaces) can be encoded as ologs. The olog makes all assumptions explicit and machine-checkable. Combined with a proof assistant, this enables formal verification of mathematical properties.

### Conceptual graphs and NLP

Ologs can linearize conceptual graphs (used in NLP and knowledge representation). A sentence like "John is going to Boston by bus" can be represented as an olog with types for the agent, instrument, destination, and action, connected by functional thematic roles.

## 8. Key limitations

- **No behavioral modeling**: Ologs describe structure, not sequences of events or state transitions over time.
- **Functional relationships only**: Every arrow must be a function. Many-to-many, optional, and one-to-many relationships require encoding (fiber products, coproducts, etc.).
- **Tooling gap**: The theory is well-developed but practical tooling is minimal. This project aims to fill that gap.
- **Learning curve**: While basic ologs are accessible, the extended constructs (limits, colimits, functors, specifications) require familiarity with category theory.

## References

- Spivak, D.I. and Kent, R.E. "Ologs: A Categorical Framework for Knowledge Representation." arXiv:1102.1889 (2011). [PDF in this repository: 1102.1889.pdf]
- Spivak, D.I. "Category Theory for the Sciences." MIT Press (2014).
- Mac Lane, S. "Categories for the Working Mathematician." Springer (1998).
- Awodey, S. "Category Theory." Oxford Logic Guides, 52. Oxford University Press (2010).
