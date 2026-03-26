"""Functor checker for ologs.

Verify that a proposed mapping between two ologs is a valid functor:
preserves composition, identity, and path equalities (facts).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from olog.model import FunctorMapping, Olog, Path


@dataclass
class FunctorError:
    message: str


@dataclass
class FunctorResult:
    errors: list[FunctorError] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0

    def add(self, message: str) -> None:
        self.errors.append(FunctorError(message=message))


def check_functor(
    source: Olog, target: Olog, mapping: FunctorMapping
) -> FunctorResult:
    """Check whether a mapping between two ologs is a valid functor."""
    result = FunctorResult()
    src_type_ids = source.type_ids()
    tgt_type_ids = target.type_ids()
    src_aspect_ids = source.aspect_ids()
    tgt_aspect_ids = target.aspect_ids()

    # 1. Check type map covers all source types
    for tid in src_type_ids:
        if tid not in mapping.type_map:
            result.add(f"Source type '{tid}' not in type_map")
        elif mapping.type_map[tid] not in tgt_type_ids:
            result.add(
                f"type_map['{tid}'] = '{mapping.type_map[tid]}' "
                f"does not exist in target olog"
            )

    # 2. Check aspect map covers all source aspects
    for aid in src_aspect_ids:
        if aid not in mapping.aspect_map:
            result.add(f"Source aspect '{aid}' not in aspect_map")
            continue
        mapped_aid = mapping.aspect_map[aid]
        if mapped_aid not in tgt_aspect_ids:
            result.add(
                f"aspect_map['{aid}'] = '{mapped_aid}' "
                f"does not exist in target olog"
            )
            continue

        # 3. Check that the mapping preserves source/target
        src_aspect = source.aspect_by_id(aid)
        tgt_aspect = target.aspect_by_id(mapped_aid)
        if src_aspect is None or tgt_aspect is None:
            continue

        expected_source = mapping.type_map.get(src_aspect.source)
        expected_target = mapping.type_map.get(src_aspect.target)

        if expected_source and tgt_aspect.source != expected_source:
            result.add(
                f"Aspect '{aid}': mapped source is '{tgt_aspect.source}' "
                f"but expected '{expected_source}' (image of '{src_aspect.source}')"
            )
        if expected_target and tgt_aspect.target != expected_target:
            result.add(
                f"Aspect '{aid}': mapped target is '{tgt_aspect.target}' "
                f"but expected '{expected_target}' (image of '{src_aspect.target}')"
            )

    # 4. Check that facts are preserved
    for fact in source.facts:
        mapped_lhs = _map_path(fact.lhs, mapping)
        mapped_rhs = _map_path(fact.rhs, mapping)
        if mapped_lhs is None or mapped_rhs is None:
            continue  # Already reported missing aspects

        # Check if the target olog has a matching fact
        if not _target_has_fact(target, mapped_lhs, mapped_rhs):
            result.add(
                f"Fact '{fact.id}': mapped paths "
                f"{mapped_lhs.aspects} = {mapped_rhs.aspects} "
                f"not declared as a fact in target olog"
            )

    return result


def _map_path(path: Path, mapping: FunctorMapping) -> Path | None:
    """Map a path through a functor. Returns None if any aspect is unmapped."""
    mapped = []
    for aid in path.aspects:
        if aid not in mapping.aspect_map:
            return None
        mapped.append(mapping.aspect_map[aid])
    return Path(aspects=mapped)


def _target_has_fact(target: Olog, lhs: Path, rhs: Path) -> bool:
    """Check if the target olog declares that lhs = rhs."""
    for fact in target.facts:
        if fact.lhs.aspects == lhs.aspects and fact.rhs.aspects == rhs.aspects:
            return True
        if fact.lhs.aspects == rhs.aspects and fact.rhs.aspects == lhs.aspects:
            return True
    return False
