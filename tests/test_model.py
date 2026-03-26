"""Tests for olog data model and YAML parsing."""

from pathlib import Path

from olog.model import load_olog

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_load_arginine():
    olog = load_olog(EXAMPLES / "arginine.yaml")
    assert olog.name == "arginine"
    assert len(olog.types) == 7
    assert len(olog.aspects) == 8
    assert len(olog.facts) == 1
    assert olog.type_by_id("arginine").singleton is True


def test_load_employee():
    olog = load_olog(EXAMPLES / "employee.yaml")
    assert olog.name == "employee"
    assert len(olog.types) == 3
    assert len(olog.aspects) == 6
    assert len(olog.facts) == 0


def test_load_person_parents():
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    assert olog.name == "person_parents"
    assert len(olog.facts) == 1
    fact = olog.facts[0]
    assert fact.lhs.aspects == ["has_parents", "pair_woman"]
    assert fact.rhs.aspects == ["has_mother"]


def test_load_factorial():
    olog = load_olog(EXAMPLES / "factorial.yaml")
    assert olog.name == "factorial"
    assert olog.type_by_id("zero").singleton is True
    assert len(olog.facts) == 2


def test_load_pseudo_metric():
    olog = load_olog(EXAMPLES / "pseudo_metric.yaml")
    assert olog.name == "pseudo_metric_space"
    assert len(olog.products) == 1
    product = olog.products[0]
    assert product.factors == ["point", "point"]


def test_path_composable():
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    fact = olog.facts[0]
    assert olog.path_is_composable(fact.lhs)
    assert olog.path_is_composable(fact.rhs)


def test_path_source_target():
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    fact = olog.facts[0]
    assert olog.path_source(fact.lhs) == "person"
    assert olog.path_target(fact.lhs) == "woman"
    assert olog.path_source(fact.rhs) == "person"
    assert olog.path_target(fact.rhs) == "woman"


def test_aspects_from_to():
    olog = load_olog(EXAMPLES / "employee.yaml")
    from_emp = olog.aspects_from("employee")
    assert len(from_emp) == 4  # first_name, last_name, manager, works_in
    to_emp = olog.aspects_to("employee")
    assert len(to_emp) == 2  # manager, dept_secretary


def test_load_from_string():
    yaml_str = """
name: tiny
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
    assert olog.name == "tiny"
    assert len(olog.types) == 2
    assert len(olog.aspects) == 1
