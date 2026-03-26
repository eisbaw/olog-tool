"""Tests for code generators."""

from pathlib import Path

from olog.generate import generate_json_schema, generate_pydantic
from olog.model import load_olog

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_generate_pydantic_employee():
    olog = load_olog(EXAMPLES / "employee.yaml")
    code = generate_pydantic(olog)
    assert "class Employee(BaseModel):" in code
    assert "class Department(BaseModel):" in code
    assert "class String(BaseModel):" in code
    assert "first_name:" in code
    assert "works_in:" in code


def test_generate_pydantic_self_referential():
    olog = load_olog(EXAMPLES / "employee.yaml")
    code = generate_pydantic(olog)
    # manager is Employee -> Employee (self-referential)
    assert '"Employee | None"' in code


def test_generate_json_schema_arginine():
    olog = load_olog(EXAMPLES / "arginine.yaml")
    schema = generate_json_schema(olog)
    assert "$defs" in schema
    assert "AminoAcid" in schema["$defs"]
    assert "Arginine" in schema["$defs"]


def test_generate_json_schema_has_properties():
    olog = load_olog(EXAMPLES / "employee.yaml")
    schema = generate_json_schema(olog)
    emp = schema["$defs"]["Employee"]
    assert "first_name" in emp["properties"]
    assert "works_in" in emp["properties"]
