"""CLI tool for olog operations."""

from __future__ import annotations

import sys

import click

from olog.model import Path, load_olog


def _load(file: str):
    """Load an olog with user-friendly error handling."""
    try:
        return load_olog(file)
    except FileNotFoundError:
        raise click.UsageError(f"File not found: {file}")
    except Exception as e:
        raise click.UsageError(f"Failed to load olog: {e}")


@click.group()
def main():
    """olog - categorical knowledge representation toolkit."""
    pass


@main.command()
@click.argument("file")
def validate(file: str):
    """Validate an olog YAML file."""
    from olog.validate import validate as do_validate

    olog = _load(file)
    result = do_validate(olog)

    for e in result.errors:
        prefix = "ERROR" if e.level == "error" else "WARN"
        click.echo(f"  [{prefix}] {e.entity}: {e.message}")

    if result.ok:
        click.echo(f"OK: {olog.name} ({len(olog.types)} types, {len(olog.aspects)} aspects, "
                    f"{len(olog.facts)} facts)")
    else:
        click.echo(f"FAILED: {result.error_count} error(s)")
        sys.exit(1)


@main.command()
@click.argument("file")
@click.option("--format", "-f", "fmt", default="png", type=click.Choice(["png", "svg", "pdf"]))
@click.option("--output", "-o", default=None, help="Output file path")
def render(file: str, fmt: str, output: str | None):
    """Render an olog as an image."""
    from olog.render import render_to_file

    olog = _load(file)
    if output is None:
        output = f"{olog.name}.{fmt}"
    render_to_file(olog, output, fmt=fmt)
    click.echo(f"Rendered: {output}")


@main.command()
@click.argument("file")
@click.option("--target", "-t", default="pydantic", type=click.Choice(["pydantic", "json-schema"]))
@click.option("--output", "-o", default=None, help="Output file (default: stdout)")
def generate(file: str, target: str, output: str | None):
    """Generate code from an olog."""
    from olog.generate import generate_json_schema_str, generate_pydantic

    olog = _load(file)

    if target == "pydantic":
        code = generate_pydantic(olog)
    else:
        code = generate_json_schema_str(olog)

    if output:
        with open(output, "w") as f:
            f.write(code)
        click.echo(f"Written: {output}")
    else:
        click.echo(code)


@main.command()
@click.argument("file")
def verify(file: str):
    """Verify olog consistency using Z3."""
    from olog.z3_verify import check_consistency

    olog = _load(file)
    result = check_consistency(olog)

    click.echo(result.message)
    if result.satisfiable is False:
        sys.exit(1)


@main.command("check-path")
@click.argument("file")
@click.option("--lhs", required=True, help="Comma-separated aspect IDs for left path")
@click.option("--rhs", required=True, help="Comma-separated aspect IDs for right path")
def check_path(file: str, lhs: str, rhs: str):
    """Check if two paths are provably equal."""
    from olog.z3_verify import check_path_equality

    olog = _load(file)
    lhs_path = Path(aspects=lhs.split(","))
    rhs_path = Path(aspects=rhs.split(","))
    result = check_path_equality(olog, lhs_path, rhs_path)

    click.echo(result.message)
    if result.satisfiable is True:
        sys.exit(1)


@main.command("export-lean")
@click.argument("file")
@click.option("--output", "-o", default=None, help="Output file (default: stdout)")
def export_lean_cmd(file: str, output: str | None):
    """Export an olog as Lean 4 code."""
    from olog.lean_export import export_lean

    olog = _load(file)
    code = export_lean(olog)

    if output:
        with open(output, "w") as f:
            f.write(code)
        click.echo(f"Written: {output}")
    else:
        click.echo(code)


@main.command("extract-python")
@click.argument("file")
@click.option("--output", "-o", default=None, help="Output YAML file (default: stdout)")
def extract_python_cmd(file: str, output: str | None):
    """Extract a draft olog from Python source code."""
    from olog.extract_python import extract_to_yaml

    with open(file) as f:
        source = f.read()
    yaml_str = extract_to_yaml(source)

    if output:
        with open(output, "w") as f:
            f.write(yaml_str)
        click.echo(f"Written: {output}")
    else:
        click.echo(yaml_str)


@main.command("extract-c")
@click.argument("file")
@click.option("--output", "-o", default=None, help="Output YAML file (default: stdout)")
def extract_c_cmd(file: str, output: str | None):
    """Extract a draft olog from C source code."""
    from olog.extract_c import extract_c_to_yaml

    with open(file) as f:
        source = f.read()
    yaml_str = extract_c_to_yaml(source)

    if output:
        with open(output, "w") as f:
            f.write(yaml_str)
        click.echo(f"Written: {output}")
    else:
        click.echo(yaml_str)


if __name__ == "__main__":
    main()
