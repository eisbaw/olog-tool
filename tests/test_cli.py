"""Tests for CLI tool."""

from pathlib import Path

from click.testing import CliRunner

from olog.cli import main

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_cli_validate_good():
    runner = CliRunner()
    result = runner.invoke(main, ["validate", str(EXAMPLES / "arginine.yaml")])
    assert result.exit_code == 0
    assert "OK" in result.output


def test_cli_validate_all_examples():
    runner = CliRunner()
    for f in EXAMPLES.glob("*.yaml"):
        result = runner.invoke(main, ["validate", str(f)])
        assert result.exit_code == 0, f"Failed on {f.name}: {result.output}"


def test_cli_render(tmp_path):
    runner = CliRunner()
    out = tmp_path / "test.png"
    result = runner.invoke(
        main, ["render", str(EXAMPLES / "arginine.yaml"), "-o", str(out)]
    )
    assert result.exit_code == 0
    assert out.exists()


def test_cli_generate_pydantic():
    runner = CliRunner()
    result = runner.invoke(
        main, ["generate", str(EXAMPLES / "employee.yaml"), "-t", "pydantic"]
    )
    assert result.exit_code == 0
    assert "class Employee" in result.output


def test_cli_generate_json_schema():
    runner = CliRunner()
    result = runner.invoke(
        main, ["generate", str(EXAMPLES / "employee.yaml"), "-t", "json-schema"]
    )
    assert result.exit_code == 0
    assert '"$defs"' in result.output


def test_cli_verify():
    runner = CliRunner()
    result = runner.invoke(main, ["verify", str(EXAMPLES / "arginine.yaml")])
    assert result.exit_code == 0
    assert "satisfiable" in result.output.lower()


def test_cli_check_path_equal():
    runner = CliRunner()
    result = runner.invoke(
        main,
        [
            "check-path",
            str(EXAMPLES / "person_parents.yaml"),
            "--lhs", "has_parents,pair_woman",
            "--rhs", "has_mother",
        ],
    )
    assert result.exit_code == 0
    assert "equal" in result.output.lower()


def test_cli_export_lean():
    runner = CliRunner()
    result = runner.invoke(
        main, ["export-lean", str(EXAMPLES / "person_parents.yaml")]
    )
    assert result.exit_code == 0
    assert "opaque Person" in result.output
