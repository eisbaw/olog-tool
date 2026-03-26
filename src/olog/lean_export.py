"""Lean 4 export backend.

Generate Lean 4 code from an olog: types as opaque types,
aspects as function declarations, facts as theorem statements.
"""

from __future__ import annotations

import re

from olog.model import Olog


def _lean_name(s: str) -> str:
    """Convert an ID to a valid Lean identifier."""
    name = re.sub(r"[^a-zA-Z0-9_]", "_", s)
    if not name or name[0].isdigit():
        name = "x" + name
    return name


def _lean_type_name(s: str) -> str:
    """Convert a type ID to a PascalCase Lean type name."""
    parts = s.split("_")
    return "".join(p.capitalize() for p in parts)


def export_lean(olog: Olog) -> str:
    """Generate Lean 4 code from an olog."""
    lines: list[str] = []

    lines.append(f"/-! # Olog: {olog.name}")
    if olog.description:
        lines.append(f"  {olog.description}")
    lines.append("-/")
    lines.append("")

    # Namespace
    ns = _lean_name(olog.name)
    lines.append(f"namespace Olog.{ns}")
    lines.append("")

    # Types as opaque types
    for t in olog.types:
        tname = _lean_type_name(t.id)
        lines.append(f"-- {t.label}")
        lines.append(f"opaque {tname} : Type")
        lines.append("")

    # Singleton types get an instance term
    for t in olog.types:
        if t.singleton:
            tname = _lean_type_name(t.id)
            lines.append(f"-- {t.label} is a singleton")
            lines.append(f"axiom {_lean_name(t.id)}_unique : ∀ (x y : {tname}), x = y")
            lines.append("")

    # Empty types get an uninhabited axiom
    for t in olog.types:
        if t.empty:
            tname = _lean_type_name(t.id)
            lines.append(f"-- {t.label} is empty")
            lines.append(f"axiom {_lean_name(t.id)}_empty : {tname} → False")
            lines.append("")

    # Aspects as function declarations
    for a in olog.aspects:
        src = _lean_type_name(a.source)
        tgt = _lean_type_name(a.target)
        fname = _lean_name(a.id)
        lines.append(f"-- {a.label}")
        lines.append(f"opaque {fname} : {src} → {tgt}")
        lines.append("")

    # Injective aspects
    for a in olog.aspects:
        if a.injective:
            fname = _lean_name(a.id)
            src = _lean_type_name(a.source)
            lines.append(f"axiom {fname}_injective : ∀ (x y : {src}), {fname} x = {fname} y → x = y")
            lines.append("")

    # Surjective aspects
    for a in olog.aspects:
        if a.surjective:
            fname = _lean_name(a.id)
            src = _lean_type_name(a.source)
            tgt = _lean_type_name(a.target)
            lines.append(f"axiom {fname}_surjective : ∀ (b : {tgt}), ∃ (a : {src}), {fname} a = b")
            lines.append("")

    # Facts as axioms
    for fact in olog.facts:
        try:
            source_id = olog.path_source(fact.lhs)
        except KeyError:
            lines.append(f"-- Skipping fact '{fact.id}': unresolvable paths")
            lines.append("")
            continue

        src_type = _lean_type_name(source_id)
        lhs_expr = _path_to_lean_expr("x", fact.lhs.aspects)
        rhs_expr = _path_to_lean_expr("x", fact.rhs.aspects)

        name = _lean_name(fact.id)
        comment = fact.name if fact.name else f"fact {fact.id}"
        lines.append(f"-- {comment}")
        lines.append(f"axiom {name} : ∀ (x : {src_type}), {lhs_expr} = {rhs_expr}")
        lines.append("")

    lines.append(f"end Olog.{ns}")
    lines.append("")

    return "\n".join(lines)


def _path_to_lean_expr(var: str, aspect_ids: list[str]) -> str:
    """Convert a path [f, g, h] applied to var into 'h (g (f var))'."""
    expr = var
    for aid in aspect_ids:
        fname = _lean_name(aid)
        expr = f"{fname} {expr}" if " " not in expr else f"{fname} ({expr})"
    return expr
