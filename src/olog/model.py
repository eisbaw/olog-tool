"""Core data model for ologs.

An olog is a category whose objects and arrows are labeled with English phrases.
This module defines the Pydantic models for representing ologs in Python,
and a parser for loading them from YAML files.
"""

from __future__ import annotations

import logging
import pathlib
from collections import defaultdict
from functools import cached_property

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

log = logging.getLogger(__name__)


class OlogType(BaseModel):
    """A type (box) in an olog. Represents a class of things."""

    id: str
    label: str = Field(description="Singular indefinite noun phrase, e.g. 'a person'")
    singleton: bool = False
    empty: bool = False


class Aspect(BaseModel):
    """An aspect (arrow) in an olog. Represents a functional relationship."""

    id: str
    label: str = Field(description="Verb phrase, e.g. 'has as height (in inches)'")
    source: str = Field(description="ID of the source type")
    target: str = Field(description="ID of the target type")
    injective: bool = False
    surjective: bool = False


class Path(BaseModel):
    """A path through an olog: a sequence of aspect IDs composed head-to-tail."""

    aspects: list[str] = Field(min_length=1)


class Fact(BaseModel):
    """A fact (commutative diagram): declaration that two paths are equal."""

    id: str
    name: str = ""
    lhs: Path = Field(description="Left-hand path")
    rhs: Path = Field(description="Right-hand path")


class Pullback(BaseModel):
    """A pullback (fiber product): A = B x_D C."""

    id: str
    label: str = ""
    over: str = Field(description="Type ID of D (the type pulled back over)")
    left: str = Field(description="Aspect ID: B -> D")
    right: str = Field(description="Aspect ID: C -> D")
    result: str = Field(description="Type ID of the pullback object A")
    proj_left: str = Field(description="Aspect ID: A -> B")
    proj_right: str = Field(description="Aspect ID: A -> C")


class Product(BaseModel):
    """A product: A = B x C."""

    id: str
    label: str = ""
    factors: list[str] = Field(description="Type IDs of factor types", min_length=2)
    result: str = Field(description="Type ID of the product object")
    projections: list[str] = Field(description="Aspect IDs of projection arrows")

    @model_validator(mode="after")
    def check_counts_match(self) -> Product:
        if len(self.factors) != len(self.projections):
            raise ValueError("Number of factors must equal number of projections")
        return self


class Coproduct(BaseModel):
    """A coproduct (disjoint union): D = B + C."""

    id: str
    label: str = ""
    summands: list[str] = Field(description="Type IDs of summand types", min_length=2)
    result: str = Field(description="Type ID of the coproduct object")
    injections: list[str] = Field(description="Aspect IDs of injection arrows")

    @model_validator(mode="after")
    def check_counts_match(self) -> Coproduct:
        if len(self.summands) != len(self.injections):
            raise ValueError("Number of summands must equal number of injections")
        return self


class Pushout(BaseModel):
    """A pushout: D = B +_A C (quotient of coproduct)."""

    id: str
    label: str = ""
    over: str = Field(description="Type ID of A (the common source)")
    left: str = Field(description="Aspect ID: A -> B")
    right: str = Field(description="Aspect ID: A -> C")
    result: str = Field(description="Type ID of the pushout object D")
    inj_left: str = Field(description="Aspect ID: B -> D")
    inj_right: str = Field(description="Aspect ID: C -> D")


class FunctorMapping(BaseModel):
    """A functor between two ologs: maps types to types and aspects to aspects."""

    id: str
    name: str = ""
    source_olog: str = Field(description="Path or ID of the source olog")
    target_olog: str = Field(description="Path or ID of the target olog")
    type_map: dict[str, str] = Field(description="Source type ID -> target type ID")
    aspect_map: dict[str, str] = Field(description="Source aspect ID -> target aspect ID")


class Olog(BaseModel):
    """A complete olog: types, aspects, facts, and extended constructs."""

    # frozen=True makes the model hashable and prevents mutation after construction.
    # cached_property works on frozen Pydantic models because it writes to __dict__
    # directly, bypassing __setattr__. If a future Pydantic version guards __dict__
    # writes for non-field attributes, these caches will need a different approach.
    model_config = ConfigDict(frozen=True)

    name: str
    description: str = ""
    types: list[OlogType] = Field(default_factory=list)
    aspects: list[Aspect] = Field(default_factory=list)
    facts: list[Fact] = Field(default_factory=list)
    pullbacks: list[Pullback] = Field(default_factory=list)
    products: list[Product] = Field(default_factory=list)
    coproducts: list[Coproduct] = Field(default_factory=list)
    pushouts: list[Pushout] = Field(default_factory=list)
    functors: list[FunctorMapping] = Field(default_factory=list)

    @cached_property
    def _type_index(self) -> dict[str, OlogType]:
        return {t.id: t for t in self.types}

    @cached_property
    def _aspect_index(self) -> dict[str, Aspect]:
        return {a.id: a for a in self.aspects}

    @cached_property
    def _aspects_by_source(self) -> dict[str, list[Aspect]]:
        idx: dict[str, list[Aspect]] = defaultdict(list)
        for a in self.aspects:
            idx[a.source].append(a)
        return dict(idx)

    @cached_property
    def _aspects_by_target(self) -> dict[str, list[Aspect]]:
        idx: dict[str, list[Aspect]] = defaultdict(list)
        for a in self.aspects:
            idx[a.target].append(a)
        return dict(idx)

    def type_by_id(self, type_id: str) -> OlogType | None:
        return self._type_index.get(type_id)

    def aspect_by_id(self, aspect_id: str) -> Aspect | None:
        return self._aspect_index.get(aspect_id)

    def type_ids(self) -> set[str]:
        return set(self._type_index.keys())

    def aspect_ids(self) -> set[str]:
        return set(self._aspect_index.keys())

    def aspects_from(self, type_id: str) -> list[Aspect]:
        return self._aspects_by_source.get(type_id, [])

    def aspects_to(self, type_id: str) -> list[Aspect]:
        return self._aspects_by_target.get(type_id, [])

    @cached_property
    def _outgoing_map(self) -> dict[str, list[tuple[str, str, str]]]:
        result: dict[str, list[tuple[str, str, str]]] = {t.id: [] for t in self.types}
        for src_id, aspects in self._aspects_by_source.items():
            if src_id in result:
                for a in aspects:
                    result[src_id].append((a.id, a.label, a.target))
        return result

    def outgoing_map(self) -> dict[str, list[tuple[str, str, str]]]:
        """Return map of type_id -> [(aspect_id, label, target_id)]. Cached."""
        return self._outgoing_map

    def resolve_path(self, path: Path) -> list[Aspect]:
        """Resolve a Path to its list of Aspect objects. Raises KeyError if any missing."""
        result = []
        for aid in path.aspects:
            aspect = self._aspect_index.get(aid)
            if aspect is None:
                raise KeyError(f"Unknown aspect '{aid}'")
            result.append(aspect)
        return result

    def path_source(self, path: Path) -> str:
        """Return the source type ID of a path."""
        aspects = self.resolve_path(path)
        return aspects[0].source

    def path_target(self, path: Path) -> str:
        """Return the target type ID of a path."""
        aspects = self.resolve_path(path)
        return aspects[-1].target

    def path_is_composable(self, path: Path) -> bool:
        """Check that consecutive arrows in a path are composable (target matches source)."""
        try:
            aspects = self.resolve_path(path)
        except KeyError:
            return False
        for i in range(len(aspects) - 1):
            if aspects[i].target != aspects[i + 1].source:
                return False
        return True


def load_olog_file(path: str | pathlib.Path) -> Olog:
    """Load an olog from a YAML file."""
    log.debug("Loading olog from file: %s", path)
    with open(path) as f:
        data = yaml.safe_load(f)
    return Olog.model_validate(data)


def load_olog_str(yaml_str: str) -> Olog:
    """Load an olog from a YAML string."""
    data = yaml.safe_load(yaml_str)
    return Olog.model_validate(data)


def load_olog(source: str | pathlib.Path) -> Olog:
    """Load an olog from a YAML file path or YAML string.

    Convenience wrapper: Path objects are always treated as files.
    Strings are treated as file paths if they contain no newlines and
    the path exists on disk, otherwise as YAML content.
    """
    if isinstance(source, pathlib.Path):
        return load_olog_file(source)
    if "\n" not in source:
        p = pathlib.Path(source)
        try:
            if p.exists():
                return load_olog_file(p)
        except OSError:
            pass
    return load_olog_str(source)
