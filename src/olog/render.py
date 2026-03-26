"""Graphviz renderer for ologs.

Renders an olog as a DOT graph, outputting PNG or SVG.
"""

from __future__ import annotations

import pathlib

import graphviz

from olog.model import Olog


def render_dot(olog: Olog) -> graphviz.Digraph:
    """Render an olog as a Graphviz Digraph object."""
    dot = graphviz.Digraph(
        name=olog.name,
        comment=olog.description,
        graph_attr={
            "rankdir": "TB",
            "fontname": "Helvetica",
            "bgcolor": "white",
            "pad": "0.5",
        },
        node_attr={
            "shape": "box",
            "style": "rounded",
            "fontname": "Helvetica",
            "fontsize": "11",
            "margin": "0.15,0.08",
        },
        edge_attr={
            "fontname": "Helvetica",
            "fontsize": "9",
            "arrowsize": "0.7",
        },
    )

    # Types as boxes
    for t in olog.types:
        attrs: dict[str, str] = {}
        label = t.label
        if t.singleton:
            label = f"{t.label}\n|{{}}| = 1"
        elif t.empty:
            label = f"{t.label}\n|{{}}| = 0"
        attrs["label"] = label
        dot.node(t.id, **attrs)

    # Aspects as arrows
    for a in olog.aspects:
        attrs = {"label": f"  {a.label}  "}
        if a.injective and not a.surjective:
            attrs["arrowtail"] = "tee"
            attrs["dir"] = "both"
        elif a.surjective and not a.injective:
            attrs["arrowhead"] = "teetee"
        elif a.injective and a.surjective:
            attrs["arrowtail"] = "tee"
            attrs["arrowhead"] = "teetee"
            attrs["dir"] = "both"
        dot.edge(a.source, a.target, **attrs)

    # Facts as invisible nodes with checkmarks
    for f in olog.facts:
        fact_node = f"__fact_{f.id}"
        dot.node(
            fact_node,
            label="✓",
            shape="plaintext",
            fontsize="14",
            fontcolor="#228B22",
        )
        # Connect fact node to the source of the commutative diagram
        try:
            src = olog.path_source(f.lhs)
            dot.edge(src, fact_node, style="invis", constraint="false")
        except KeyError:
            pass

    # Pullback markers
    for pb in olog.pullbacks:
        pb_node = f"__pb_{pb.id}"
        dot.node(pb_node, label="⌟", shape="plaintext", fontsize="16")
        dot.edge(pb.result, pb_node, style="invis", constraint="false")

    return dot


def render_to_file(
    olog: Olog, output_path: str | pathlib.Path, fmt: str = "png"
) -> pathlib.Path:
    """Render an olog to an image file. Returns the output path."""
    dot = render_dot(olog)
    out = pathlib.Path(output_path)
    # graphviz.render expects path without extension
    dot.render(str(out.with_suffix("")), format=fmt, cleanup=True)
    return out
