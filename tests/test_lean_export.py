"""Tests for Lean 4 export backend."""

from pathlib import Path

from olog.lean_export import export_lean
from olog.model import load_olog

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_lean_export_person_parents():
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    code = export_lean(olog)
    assert "opaque Person : Type" in code
    assert "opaque Woman : Type" in code
    assert "opaque has_parents" in code
    assert "axiom mother_commutes" in code
    assert "∀ (x : Person)" in code


def test_lean_export_factorial():
    olog = load_olog(EXAMPLES / "factorial.yaml")
    code = export_lean(olog)
    assert "opaque Nat : Type" in code
    assert "opaque Zero : Type" in code
    assert "zero_unique" in code  # singleton axiom
    assert "include_injective" in code  # injective axiom


def test_lean_export_pseudo_metric():
    olog = load_olog(EXAMPLES / "pseudo_metric.yaml")
    code = export_lean(olog)
    assert "axiom symmetry" in code
    assert "namespace Olog.pseudo_metric_space" in code


def test_lean_export_minimal():
    yaml_str = """
name: tiny
types:
  - id: a
    label: "a thing"
aspects: []
"""
    olog = load_olog(yaml_str)
    code = export_lean(olog)
    assert "opaque A : Type" in code
    assert "namespace Olog.tiny" in code
    assert "end Olog.tiny" in code
