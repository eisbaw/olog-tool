"""Tests for Z3 verification backend."""

from pathlib import Path as FilePath

from olog.model import Path, load_olog
from olog.z3_verify import check_consistency, check_path_equality

EXAMPLES = FilePath(__file__).parent.parent / "examples"


def test_arginine_consistent():
    olog = load_olog(EXAMPLES / "arginine.yaml")
    result = check_consistency(olog)
    assert result.satisfiable is True


def test_person_parents_consistent():
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    result = check_consistency(olog)
    assert result.satisfiable is True


def test_factorial_consistent():
    olog = load_olog(EXAMPLES / "factorial.yaml")
    result = check_consistency(olog)
    assert result.satisfiable is True


def test_pseudo_metric_consistent():
    olog = load_olog(EXAMPLES / "pseudo_metric.yaml")
    result = check_consistency(olog)
    assert result.satisfiable is True


def test_declared_fact_provable():
    """A declared fact should be provably equal."""
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    lhs = Path(aspects=["has_parents", "pair_woman"])
    rhs = Path(aspects=["has_mother"])
    result = check_path_equality(olog, lhs, rhs)
    # Should be unsat (no counterexample = provably equal)
    assert result.satisfiable is False, result.message


def test_undeclared_path_not_provable():
    """Two unrelated paths should NOT be provably equal."""
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    lhs = Path(aspects=["has_birthday"])
    rhs = Path(aspects=["has_mother", "woman_is", "has_birthday"])
    result = check_path_equality(olog, lhs, rhs)
    # Should be sat (counterexample exists = not provably equal)
    assert result.satisfiable is True, result.message


def test_symmetry_provable():
    """d(x,y) = d(y,x) should be provable in pseudo-metric space."""
    olog = load_olog(EXAMPLES / "pseudo_metric.yaml")
    lhs = Path(aspects=["distance"])
    rhs = Path(aspects=["swap", "distance"])
    result = check_path_equality(olog, lhs, rhs)
    assert result.satisfiable is False, result.message
