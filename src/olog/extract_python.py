"""Extract a draft olog skeleton from Python source code.

Parses Python AST + type hints to find classes, dataclasses, Pydantic models
and their typed fields. Produces a draft olog YAML with TODOs for ambiguities.
"""

from __future__ import annotations

import ast
import re

import yaml


def _snake_to_label(name: str) -> str:
    """Convert a PascalCase or snake_case class name to an olog label."""
    if not name:
        return "a thing"
    # PascalCase -> space-separated
    spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)
    spaced = spaced.replace("_", " ").lower()
    if spaced[0] in "aeiou":
        return f"an {spaced}"
    return f"a {spaced}"


def _is_collection_type(annotation: str) -> bool:
    """Check if a type annotation represents a non-functional (collection) relationship."""
    collection_patterns = [
        r"^list\b", r"^List\b", r"^set\b", r"^Set\b",
        r"^dict\b", r"^Dict\b", r"^Sequence\b", r"^tuple\b", r"^Tuple\b",
        r"^frozenset\b", r"^FrozenSet\b", r"^Iterable\b",
    ]
    return any(re.match(p, annotation) for p in collection_patterns)


def _extract_inner_type(annotation: str) -> str | None:
    """Extract the inner type from a generic like List[Foo] -> Foo.

    For Dict[K, V] or similar multi-arg generics, returns the last
    top-level type argument (bracket-aware split).
    """
    m = re.match(r"\w+\[(.+)\]$", annotation)
    if m:
        inner = m.group(1).strip()
        # Bracket-aware split on commas: only split at depth 0
        parts = _split_top_level(inner)
        return parts[-1].strip()
    return None


def _split_top_level(s: str) -> list[str]:
    """Split a string on commas, but only at bracket depth 0."""
    parts: list[str] = []
    depth = 0
    current: list[str] = []
    for ch in s:
        if ch in "([":
            depth += 1
            current.append(ch)
        elif ch in ")]":
            depth -= 1
            current.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    parts.append("".join(current))
    return parts


def _annotation_to_str(node: ast.expr) -> str:
    """Convert an AST annotation node to a string."""
    return ast.unparse(node)


def _is_class_reference(type_str: str, class_names: set[str]) -> bool:
    """Check if a type string references one of our known classes."""
    # Strip Optional wrapper
    cleaned = re.sub(r"Optional\[(.+)\]", r"\1", type_str)
    cleaned = re.sub(r"(.+)\s*\|\s*None", r"\1", cleaned)
    cleaned = cleaned.strip()
    return cleaned in class_names


def _get_referenced_class(type_str: str, class_names: set[str]) -> str | None:
    """Get the referenced class name from a type annotation."""
    cleaned = re.sub(r"Optional\[(.+)\]", r"\1", type_str)
    cleaned = re.sub(r"(.+)\s*\|\s*None", r"\1", cleaned)
    cleaned = cleaned.strip().strip("'\"")
    if cleaned in class_names:
        return cleaned
    # Check inner type for collections
    inner = _extract_inner_type(type_str)
    if inner:
        inner = inner.strip("'\"")
        if inner in class_names:
            return inner
    return None


def extract_from_source(source: str) -> dict:
    """Extract a draft olog from Python source code.

    Returns a dict suitable for YAML serialization.
    """
    tree = ast.parse(source)

    # First pass: collect all class names
    class_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            class_names.add(node.name)

    types: list[dict] = []
    aspects: list[dict] = []
    warnings: list[str] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue

        class_name = node.name
        type_id = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", class_name).lower()
        types.append({
            "id": type_id,
            "label": _snake_to_label(class_name),
        })

        # Extract annotated fields
        for item in node.body:
            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                field_name = item.target.id
                if field_name.startswith("_"):
                    continue

                ann_str = _annotation_to_str(item.annotation)
                # Strip outer quotes from string annotations
                ann_clean = ann_str.strip("'\"")
                is_collection = _is_collection_type(ann_clean)
                ref_class = _get_referenced_class(ann_clean, class_names)

                if ref_class:
                    target_id = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", ref_class).lower()
                    aspect_id = f"{type_id}_{field_name}"

                    if is_collection:
                        warnings.append(
                            f"# TODO: {class_name}.{field_name} is a collection "
                            f"({ann_str}) — not functional. Consider fiber product."
                        )
                        continue

                    aspects.append({
                        "id": aspect_id,
                        "label": f"has as {field_name.replace('_', ' ')}",
                        "source": type_id,
                        "target": target_id,
                    })

    result: dict = {
        "name": "extracted",
        "description": "Draft olog extracted from Python source. Review and refine.",
        "types": types,
        "aspects": aspects,
        "facts": [],
    }

    if warnings:
        result["_warnings"] = warnings

    return result


def extract_from_file(filepath: str) -> dict:
    """Extract a draft olog from a Python file."""
    with open(filepath) as f:
        source = f.read()
    return extract_from_source(source)


def extract_to_yaml(source: str) -> str:
    """Extract a draft olog from Python source and return as YAML string."""
    data = extract_from_source(source)
    warnings = data.pop("_warnings", [])
    output = yaml.dump(data, default_flow_style=False, sort_keys=False)
    if warnings:
        output += "\n# Warnings:\n" + "\n".join(warnings) + "\n"
    return output
