"""Tests for olog validator."""

from pathlib import Path

from olog.model import load_olog
from olog.validate import validate

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_arginine_valid():
    olog = load_olog(EXAMPLES / "arginine.yaml")
    result = validate(olog)
    assert result.ok, [e.message for e in result.errors if e.level == "error"]


def test_employee_valid():
    olog = load_olog(EXAMPLES / "employee.yaml")
    result = validate(olog)
    assert result.ok, [e.message for e in result.errors if e.level == "error"]


def test_person_parents_valid():
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    result = validate(olog)
    assert result.ok, [e.message for e in result.errors if e.level == "error"]


def test_factorial_valid():
    olog = load_olog(EXAMPLES / "factorial.yaml")
    result = validate(olog)
    assert result.ok, [e.message for e in result.errors if e.level == "error"]


def test_pseudo_metric_valid():
    olog = load_olog(EXAMPLES / "pseudo_metric.yaml")
    result = validate(olog)
    assert result.ok, [e.message for e in result.errors if e.level == "error"]


def test_bad_type_label():
    yaml_str = """
name: bad_labels
types:
  - id: x
    label: "person"
aspects: []
"""
    olog = load_olog(yaml_str)
    result = validate(olog)
    assert any("should begin with" in e.message for e in result.errors)


def test_missing_source_type():
    yaml_str = """
name: bad_ref
types:
  - id: a
    label: "a thing"
aspects:
  - id: f
    label: "has as widget"
    source: nonexistent
    target: a
"""
    olog = load_olog(yaml_str)
    result = validate(olog)
    assert not result.ok
    assert any("nonexistent" in e.message for e in result.errors)


def test_uncomposable_path():
    yaml_str = """
name: bad_path
types:
  - id: a
    label: "a thing"
  - id: b
    label: "a widget"
  - id: c
    label: "a gadget"
aspects:
  - id: f
    label: "has as widget"
    source: a
    target: b
  - id: g
    label: "has as gadget"
    source: a
    target: c
facts:
  - id: bad
    lhs:
      aspects: [f, g]
    rhs:
      aspects: [f]
"""
    olog = load_olog(yaml_str)
    result = validate(olog)
    assert not result.ok
    assert any("not composable" in e.message for e in result.errors)


def test_path_endpoint_mismatch():
    yaml_str = """
name: bad_endpoints
types:
  - id: a
    label: "a thing"
  - id: b
    label: "a widget"
  - id: c
    label: "a gadget"
aspects:
  - id: f
    label: "has as widget"
    source: a
    target: b
  - id: g
    label: "has as gadget"
    source: a
    target: c
facts:
  - id: bad
    lhs:
      aspects: [f]
    rhs:
      aspects: [g]
"""
    olog = load_olog(yaml_str)
    result = validate(olog)
    assert not result.ok
    assert any("target" in e.message for e in result.errors)


def test_duplicate_ids():
    yaml_str = """
name: dups
types:
  - id: a
    label: "a thing"
  - id: a
    label: "a different thing"
aspects: []
"""
    olog = load_olog(yaml_str)
    result = validate(olog)
    assert not result.ok
    assert any("Duplicate" in e.message for e in result.errors)


def test_singleton_and_empty():
    yaml_str = """
name: contradiction
types:
  - id: x
    label: "a thing"
    singleton: true
    empty: true
aspects: []
"""
    olog = load_olog(yaml_str)
    result = validate(olog)
    assert not result.ok
    assert any("singleton and empty" in e.message for e in result.errors)
