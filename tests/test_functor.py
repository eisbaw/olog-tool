"""Tests for functor checker."""

from olog.functor import check_functor
from olog.model import FunctorMapping, load_olog


def test_identity_functor():
    """The identity mapping on any olog should be a valid functor."""
    yaml_str = """
name: simple
types:
  - id: a
    label: "a thing"
  - id: b
    label: "a widget"
aspects:
  - id: f
    label: "has as widget"
    source: a
    target: b
"""
    olog = load_olog(yaml_str)
    mapping = FunctorMapping(
        id="id",
        name="identity",
        source_olog="simple",
        target_olog="simple",
        type_map={"a": "a", "b": "b"},
        aspect_map={"f": "f"},
    )
    result = check_functor(olog, olog, mapping)
    assert result.ok, [e.message for e in result.errors]


def test_missing_type_in_map():
    yaml_str = """
name: simple
types:
  - id: a
    label: "a thing"
  - id: b
    label: "a widget"
aspects:
  - id: f
    label: "has as widget"
    source: a
    target: b
"""
    olog = load_olog(yaml_str)
    mapping = FunctorMapping(
        id="bad",
        source_olog="simple",
        target_olog="simple",
        type_map={"a": "a"},  # missing b
        aspect_map={"f": "f"},
    )
    result = check_functor(olog, olog, mapping)
    assert not result.ok
    assert any("not in type_map" in e.message for e in result.errors)


def test_wrong_source_target():
    src_yaml = """
name: src
types:
  - id: a
    label: "a thing"
  - id: b
    label: "a widget"
aspects:
  - id: f
    label: "has as widget"
    source: a
    target: b
"""
    tgt_yaml = """
name: tgt
types:
  - id: x
    label: "a foo"
  - id: y
    label: "a bar"
aspects:
  - id: g
    label: "has as bar"
    source: y
    target: x
"""
    src = load_olog(src_yaml)
    tgt = load_olog(tgt_yaml)
    mapping = FunctorMapping(
        id="bad",
        source_olog="src",
        target_olog="tgt",
        type_map={"a": "x", "b": "y"},
        aspect_map={"f": "g"},
    )
    result = check_functor(src, tgt, mapping)
    assert not result.ok
    assert any("mapped source" in e.message for e in result.errors)


def test_fact_preservation():
    src_yaml = """
name: src
types:
  - id: a
    label: "a thing"
  - id: b
    label: "a widget"
aspects:
  - id: f
    label: "has as widget"
    source: a
    target: b
  - id: g
    label: "is also a widget"
    source: a
    target: b
facts:
  - id: fg
    lhs:
      aspects: [f]
    rhs:
      aspects: [g]
"""
    tgt_yaml = """
name: tgt
types:
  - id: x
    label: "a foo"
  - id: y
    label: "a bar"
aspects:
  - id: h
    label: "has as bar"
    source: x
    target: y
  - id: k
    label: "is also a bar"
    source: x
    target: y
"""
    src = load_olog(src_yaml)
    tgt = load_olog(tgt_yaml)

    # Mapping that does NOT preserve the fact
    mapping = FunctorMapping(
        id="no_fact",
        source_olog="src",
        target_olog="tgt",
        type_map={"a": "x", "b": "y"},
        aspect_map={"f": "h", "g": "k"},
    )
    result = check_functor(src, tgt, mapping)
    assert not result.ok
    assert any("not declared as a fact" in e.message for e in result.errors)
