"""Olog validator.

Checks structural correctness and rules of good practice from Spivak & Kent.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from olog.model import Olog

log = logging.getLogger(__name__)


@dataclass
class ValidationError:
    level: str  # "error" or "warning"
    entity: str  # e.g. "type:person" or "aspect:has_height"
    message: str


@dataclass
class ValidationResult:
    errors: list[ValidationError] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(e.level == "error" for e in self.errors)

    @property
    def warnings(self) -> list[ValidationError]:
        return [e for e in self.errors if e.level == "warning"]

    @property
    def error_count(self) -> int:
        return sum(1 for e in self.errors if e.level == "error")

    def add(self, level: str, entity: str, message: str) -> None:
        self.errors.append(ValidationError(level=level, entity=entity, message=message))


def validate(olog: Olog) -> ValidationResult:
    """Validate an olog for structural correctness and rules of good practice."""
    result = ValidationResult()
    type_ids = olog.type_ids()
    aspect_ids = olog.aspect_ids()

    _check_unique_ids(olog, result)
    _check_types(olog, result)
    _check_aspects(olog, result, type_ids)
    _check_facts(olog, result, aspect_ids)
    _check_pullbacks(olog, result, type_ids, aspect_ids)
    _check_products(olog, result, type_ids, aspect_ids)
    _check_coproducts(olog, result, type_ids, aspect_ids)
    _check_pushouts(olog, result, type_ids, aspect_ids)

    return result


def _check_unique_ids(olog: Olog, result: ValidationResult) -> None:
    seen_types: dict[str, int] = {}
    for t in olog.types:
        seen_types[t.id] = seen_types.get(t.id, 0) + 1
    for tid, count in seen_types.items():
        if count > 1:
            result.add("error", f"type:{tid}", f"Duplicate type ID '{tid}' ({count} occurrences)")

    seen_aspects: dict[str, int] = {}
    for a in olog.aspects:
        seen_aspects[a.id] = seen_aspects.get(a.id, 0) + 1
    for aid, count in seen_aspects.items():
        if count > 1:
            result.add(
                "error", f"aspect:{aid}", f"Duplicate aspect ID '{aid}' ({count} occurrences)"
            )


def _check_types(olog: Olog, result: ValidationResult) -> None:
    """Rule 2.1.1: Type labels should begin with 'a' or 'an'."""
    for t in olog.types:
        label = t.label.strip().lower()
        if not (label.startswith("a ") or label.startswith("an ")):
            result.add(
                "warning",
                f"type:{t.id}",
                f"Label '{t.label}' should begin with 'a' or 'an' (Rule 2.1.1)",
            )
        if t.label.strip().endswith((".", "!", "?")):
            result.add(
                "warning",
                f"type:{t.id}",
                f"Label '{t.label}' should not end with punctuation (Rule 2.1.1)",
            )
        if t.singleton and t.empty:
            result.add(
                "error", f"type:{t.id}", "A type cannot be both singleton and empty"
            )


def _check_aspects(olog: Olog, result: ValidationResult, type_ids: set[str]) -> None:
    """Check aspects reference valid types and labels read as English sentences."""
    for a in olog.aspects:
        if a.source not in type_ids:
            result.add("error", f"aspect:{a.id}", f"Source type '{a.source}' does not exist")
        if a.target not in type_ids:
            result.add("error", f"aspect:{a.id}", f"Target type '{a.target}' does not exist")

        # Rule 2.2.1: Arrow label should start with a verb.
        # Rather than enumerating valid verbs, warn on labels that clearly
        # start with non-verb words (articles, pronouns, prepositions).
        label = a.label.strip()
        if label:
            first_word = label.split()[0].lower()
            non_verb_starts = {
                "a", "an", "the", "this", "that", "its", "my", "your",
                "his", "her", "our", "their", "some", "every", "each",
                "no", "not", "and", "or", "but", "if", "when", "where",
                "which", "who", "whom", "what", "how", "why",
            }
            if first_word in non_verb_starts:
                result.add(
                    "warning",
                    f"aspect:{a.id}",
                    f"Label '{label}' should start with a verb (Rule 2.2.1)",
                )

        if a.injective and a.surjective:
            # Valid (bijective), but worth noting
            pass


def _check_facts(olog: Olog, result: ValidationResult, aspect_ids: set[str]) -> None:
    """Check facts: paths reference valid aspects, are composable, and share endpoints."""
    for f in olog.facts:
        for side_name, path in [("lhs", f.lhs), ("rhs", f.rhs)]:
            for aid in path.aspects:
                if aid not in aspect_ids:
                    result.add(
                        "error",
                        f"fact:{f.id}",
                        f"{side_name} references unknown aspect '{aid}'",
                    )

        # Check composability
        lhs_ok = olog.path_is_composable(f.lhs)
        rhs_ok = olog.path_is_composable(f.rhs)

        if not lhs_ok:
            result.add("error", f"fact:{f.id}", "lhs path is not composable")
        if not rhs_ok:
            result.add("error", f"fact:{f.id}", "rhs path is not composable")

        # Check that both paths share source and target
        if lhs_ok and rhs_ok:
            try:
                lhs_src = olog.path_source(f.lhs)
                lhs_tgt = olog.path_target(f.lhs)
                rhs_src = olog.path_source(f.rhs)
                rhs_tgt = olog.path_target(f.rhs)
                if lhs_src != rhs_src:
                    result.add(
                        "error",
                        f"fact:{f.id}",
                        f"lhs source '{lhs_src}' != rhs source '{rhs_src}'",
                    )
                if lhs_tgt != rhs_tgt:
                    result.add(
                        "error",
                        f"fact:{f.id}",
                        f"lhs target '{lhs_tgt}' != rhs target '{rhs_tgt}'",
                    )
            except KeyError:
                pass  # Already reported as unknown aspect


def _check_pullbacks(
    olog: Olog, result: ValidationResult, type_ids: set[str], aspect_ids: set[str]
) -> None:
    for pb in olog.pullbacks:
        for field_name, val in [
            ("over", pb.over), ("result", pb.result),
        ]:
            if val not in type_ids:
                result.add(
                    "error", f"pullback:{pb.id}", f"{field_name} type '{val}' does not exist"
                )
        for field_name, val in [
            ("left", pb.left), ("right", pb.right),
            ("proj_left", pb.proj_left), ("proj_right", pb.proj_right),
        ]:
            if val not in aspect_ids:
                result.add(
                    "error",
                    f"pullback:{pb.id}",
                    f"{field_name} aspect '{val}' does not exist",
                )


def _check_products(
    olog: Olog, result: ValidationResult, type_ids: set[str], aspect_ids: set[str]
) -> None:
    for prod in olog.products:
        if prod.result not in type_ids:
            result.add(
                "error", f"product:{prod.id}", f"result type '{prod.result}' does not exist"
            )
        for fid in prod.factors:
            if fid not in type_ids:
                result.add(
                    "error", f"product:{prod.id}", f"factor type '{fid}' does not exist"
                )
        for pid in prod.projections:
            if pid not in aspect_ids:
                result.add(
                    "error",
                    f"product:{prod.id}",
                    f"projection aspect '{pid}' does not exist",
                )


def _check_coproducts(
    olog: Olog, result: ValidationResult, type_ids: set[str], aspect_ids: set[str]
) -> None:
    for coprod in olog.coproducts:
        if coprod.result not in type_ids:
            result.add(
                "error",
                f"coproduct:{coprod.id}",
                f"result type '{coprod.result}' does not exist",
            )
        for sid in coprod.summands:
            if sid not in type_ids:
                result.add(
                    "error",
                    f"coproduct:{coprod.id}",
                    f"summand type '{sid}' does not exist",
                )
        for iid in coprod.injections:
            if iid not in aspect_ids:
                result.add(
                    "error",
                    f"coproduct:{coprod.id}",
                    f"injection aspect '{iid}' does not exist",
                )


def _check_pushouts(
    olog: Olog, result: ValidationResult, type_ids: set[str], aspect_ids: set[str]
) -> None:
    for po in olog.pushouts:
        for field_name, val in [("over", po.over), ("result", po.result)]:
            if val not in type_ids:
                result.add(
                    "error", f"pushout:{po.id}", f"{field_name} type '{val}' does not exist"
                )
        for field_name, val in [
            ("left", po.left), ("right", po.right),
            ("inj_left", po.inj_left), ("inj_right", po.inj_right),
        ]:
            if val not in aspect_ids:
                result.add(
                    "error",
                    f"pushout:{po.id}",
                    f"{field_name} aspect '{val}' does not exist",
                )
