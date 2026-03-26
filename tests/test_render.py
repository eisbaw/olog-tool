"""Tests for olog Graphviz renderer."""

from pathlib import Path

from olog.model import load_olog
from olog.render import render_dot, render_to_file

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_render_dot_arginine():
    olog = load_olog(EXAMPLES / "arginine.yaml")
    dot = render_dot(olog)
    source = dot.source
    assert "amino_acid" in source
    assert "arginine" in source


def test_render_dot_pseudo_metric():
    olog = load_olog(EXAMPLES / "pseudo_metric.yaml")
    dot = render_dot(olog)
    source = dot.source
    assert "point" in source
    assert "distance" in source


def test_render_to_png(tmp_path):
    olog = load_olog(EXAMPLES / "arginine.yaml")
    render_to_file(olog, tmp_path / "arginine.png", fmt="png")
    assert (tmp_path / "arginine.png").exists()


def test_render_to_svg(tmp_path):
    olog = load_olog(EXAMPLES / "person_parents.yaml")
    render_to_file(olog, tmp_path / "parents.svg", fmt="svg")
    assert (tmp_path / "parents.svg").exists()
