"""Z3 verification backend for ologs.

Encodes olog constraints as SMT formulas for:
1. Consistency checking (is the olog satisfiable?)
2. Path equality verification
3. Counterexample generation
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

import z3

from olog.model import Olog, Path

log = logging.getLogger(__name__)


@dataclass
class Z3Result:
    satisfiable: bool | None = None
    message: str = ""
    model: dict[str, Any] = field(default_factory=dict)


def _make_sorts_and_functions(olog: Olog) -> tuple[dict[str, z3.SortRef], dict[str, z3.FuncDeclRef]]:
    """Create Z3 uninterpreted sorts for types and functions for aspects."""
    sorts: dict[str, z3.DatatypeSort] = {}
    for t in olog.types:
        sorts[t.id] = z3.DeclareSort(t.id)

    functions: dict[str, z3.FuncDeclRef] = {}
    for a in olog.aspects:
        if a.source in sorts and a.target in sorts:
            functions[a.id] = z3.Function(a.id, sorts[a.source], sorts[a.target])

    return sorts, functions


def _encode_path(
    path: Path,
    var: z3.ExprRef,
    functions: dict[str, z3.FuncDeclRef],
) -> z3.ExprRef | None:
    """Encode a path application: f_n(...(f_2(f_1(var))))."""
    result = var
    for aid in path.aspects:
        if aid not in functions:
            return None
        result = functions[aid](result)
    return result


def check_consistency(olog: Olog) -> Z3Result:
    """Check if an olog's constraints are satisfiable.

    Creates an element for each non-empty type and checks if all facts
    (commutative diagrams) can hold simultaneously.
    """
    sorts, functions = _make_sorts_and_functions(olog)
    solver = z3.Solver()

    # Create a witness element for each non-empty type
    witnesses: dict[str, z3.ExprRef] = {}
    for t in olog.types:
        if t.empty:
            continue
        if t.id in sorts:
            witnesses[t.id] = z3.Const(f"w_{t.id}", sorts[t.id])

    # Singleton constraints: all elements of singleton types are equal
    for t in olog.types:
        if t.singleton and t.id in sorts:
            x = z3.Const(f"x_{t.id}", sorts[t.id])
            y = z3.Const(f"y_{t.id}", sorts[t.id])
            solver.add(z3.ForAll([x, y], x == y))

    # Encode facts as universal quantifiers
    for fact in olog.facts:
        try:
            source_id = olog.path_source(fact.lhs)
        except KeyError:
            continue
        if source_id not in sorts:
            continue

        x = z3.Const(f"x_{fact.id}", sorts[source_id])
        lhs_expr = _encode_path(fact.lhs, x, functions)
        rhs_expr = _encode_path(fact.rhs, x, functions)
        if lhs_expr is not None and rhs_expr is not None:
            solver.add(z3.ForAll([x], lhs_expr == rhs_expr))

    # Injective constraints
    for a in olog.aspects:
        if a.injective and a.source in sorts and a.id in functions:
            x = z3.Const(f"inj_x_{a.id}", sorts[a.source])
            y = z3.Const(f"inj_y_{a.id}", sorts[a.source])
            f = functions[a.id]
            solver.add(z3.ForAll([x, y], z3.Implies(f(x) == f(y), x == y)))

    check = solver.check()
    if check == z3.sat:
        return Z3Result(satisfiable=True, message="Olog constraints are satisfiable")
    elif check == z3.unsat:
        return Z3Result(satisfiable=False, message="Olog constraints are UNSATISFIABLE")
    else:
        return Z3Result(satisfiable=None, message="Z3 returned unknown")


def check_path_equality(olog: Olog, lhs: Path, rhs: Path) -> Z3Result:
    """Check if two paths are provably equal given the olog's facts.

    Returns satisfiable=True if a counterexample exists (paths are NOT equal),
    satisfiable=False if the paths are provably equal (no counterexample).
    """
    sorts, functions = _make_sorts_and_functions(olog)
    solver = z3.Solver()

    # Add all declared facts as axioms
    for fact in olog.facts:
        try:
            source_id = olog.path_source(fact.lhs)
        except KeyError:
            continue
        if source_id not in sorts:
            continue

        x = z3.Const(f"ax_{fact.id}", sorts[source_id])
        lhs_expr = _encode_path(fact.lhs, x, functions)
        rhs_expr = _encode_path(fact.rhs, x, functions)
        if lhs_expr is not None and rhs_expr is not None:
            solver.add(z3.ForAll([x], lhs_expr == rhs_expr))

    # Now assert the NEGATION of the proposed equality
    try:
        source_id = olog.path_source(lhs)
    except KeyError:
        return Z3Result(satisfiable=None, message="Cannot resolve path source")

    if source_id not in sorts:
        return Z3Result(satisfiable=None, message=f"Sort for '{source_id}' not found")

    x = z3.Const("query_x", sorts[source_id])
    lhs_expr = _encode_path(lhs, x, functions)
    rhs_expr = _encode_path(rhs, x, functions)

    if lhs_expr is None or rhs_expr is None:
        return Z3Result(satisfiable=None, message="Cannot encode paths")

    # Assert negation: exists x such that lhs(x) != rhs(x)
    solver.add(lhs_expr != rhs_expr)

    check = solver.check()
    if check == z3.sat:
        return Z3Result(
            satisfiable=True,
            message="Paths are NOT provably equal (counterexample exists)",
        )
    elif check == z3.unsat:
        return Z3Result(
            satisfiable=False,
            message="Paths are provably equal (no counterexample)",
        )
    else:
        return Z3Result(satisfiable=None, message="Z3 returned unknown")
