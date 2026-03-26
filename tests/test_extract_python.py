"""Tests for Python olog extractor."""

from olog.extract_python import extract_from_source, extract_to_yaml


SAMPLE_CODE = '''
from dataclasses import dataclass
from typing import List

@dataclass
class Person:
    name: str
    age: int
    spouse: "Person"
    employer: "Company"
    children: List["Person"]

@dataclass
class Company:
    name: str
    ceo: Person
'''


def test_extract_types():
    result = extract_from_source(SAMPLE_CODE)
    type_ids = [t["id"] for t in result["types"]]
    assert "person" in type_ids
    assert "company" in type_ids


def test_extract_aspects():
    result = extract_from_source(SAMPLE_CODE)
    aspect_ids = [a["id"] for a in result["aspects"]]
    # spouse: Person -> Person (functional)
    assert "person_spouse" in aspect_ids
    # employer: Person -> Company (functional)
    assert "person_employer" in aspect_ids
    # ceo: Company -> Person (functional)
    assert "company_ceo" in aspect_ids


def test_collection_excluded():
    """List fields should not produce aspects (they're non-functional)."""
    result = extract_from_source(SAMPLE_CODE)
    aspect_ids = [a["id"] for a in result["aspects"]]
    assert "person_children" not in aspect_ids


def test_collection_warning():
    result = extract_from_source(SAMPLE_CODE)
    warnings = result.get("_warnings", [])
    assert any("children" in w for w in warnings)


def test_labels():
    result = extract_from_source(SAMPLE_CODE)
    person_type = next(t for t in result["types"] if t["id"] == "person")
    assert person_type["label"] == "a person"
    company_type = next(t for t in result["types"] if t["id"] == "company")
    assert company_type["label"] == "a company"


def test_extract_to_yaml():
    yaml_str = extract_to_yaml(SAMPLE_CODE)
    assert "person" in yaml_str
    assert "company" in yaml_str
    assert "# Warnings:" in yaml_str


def test_extract_pydantic_model():
    code = '''
from pydantic import BaseModel

class Device(BaseModel):
    name: str
    controller: "Controller"

class Controller(BaseModel):
    firmware_version: str
    device: Device
'''
    result = extract_from_source(code)
    type_ids = [t["id"] for t in result["types"]]
    assert "device" in type_ids
    assert "controller" in type_ids
    aspect_ids = [a["id"] for a in result["aspects"]]
    assert "device_controller" in aspect_ids
    assert "controller_device" in aspect_ids


def test_nested_generic_dict():
    """Dict[str, List[Foo]] should flag Foo as a collection warning, not crash."""
    code = '''
class Foo:
    name: str

class Bar:
    items: Dict[str, List[Foo]]
    direct: Foo
'''
    result = extract_from_source(code)
    aspect_ids = [a["id"] for a in result["aspects"]]
    # direct: Foo should be extracted
    assert "bar_direct" in aspect_ids
    # Dict[str, List[Foo]] is a collection, should be excluded
    assert "bar_items" not in aspect_ids
