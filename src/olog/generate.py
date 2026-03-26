"""Code generators for ologs.

Generate Pydantic models and JSON Schema from an olog.
"""

from __future__ import annotations

import json
import re

from olog.model import Olog


def _to_class_name(type_id: str) -> str:
    """Convert a type ID to a PascalCase class name."""
    return "".join(word.capitalize() for word in type_id.split("_"))


def _to_field_name(aspect_id: str) -> str:
    """Convert an aspect ID to a snake_case field name."""
    return re.sub(r"[^a-z0-9_]", "_", aspect_id.lower())


def generate_pydantic(olog: Olog) -> str:
    """Generate Pydantic model source code from an olog."""
    lines = [
        '"""Pydantic models generated from olog: {name}."""'.format(name=olog.name),
        "",
        "from __future__ import annotations",
        "",
        "from pydantic import BaseModel",
        "",
    ]

    # Build a map: type_id -> list of outgoing aspects
    outgoing: dict[str, list[tuple[str, str, str]]] = {t.id: [] for t in olog.types}
    for a in olog.aspects:
        if a.source in outgoing:
            outgoing[a.source].append((a.id, a.label, a.target))

    for t in olog.types:
        class_name = _to_class_name(t.id)
        lines.append(f"class {class_name}(BaseModel):")
        lines.append(f'    """{t.label}."""')

        fields = outgoing.get(t.id, [])
        if not fields:
            lines.append("    pass")
        else:
            for aspect_id, aspect_label, target_id in fields:
                field_name = _to_field_name(aspect_id)
                target_class = _to_class_name(target_id)
                # Self-referential types use string forward reference
                if target_id == t.id:
                    type_annotation = f'"{target_class} | None"'
                else:
                    type_annotation = target_class
                lines.append(f"    {field_name}: {type_annotation}  # {aspect_label}")

        lines.append("")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def generate_json_schema(olog: Olog) -> dict:
    """Generate a JSON Schema document from an olog."""
    definitions: dict[str, dict] = {}

    # Build outgoing map
    outgoing: dict[str, list[tuple[str, str, str]]] = {t.id: [] for t in olog.types}
    for a in olog.aspects:
        if a.source in outgoing:
            outgoing[a.source].append((a.id, a.label, a.target))

    for t in olog.types:
        schema_name = _to_class_name(t.id)
        properties: dict[str, dict] = {}
        required: list[str] = []

        for aspect_id, aspect_label, target_id in outgoing.get(t.id, []):
            field_name = _to_field_name(aspect_id)
            target_schema = _to_class_name(target_id)
            properties[field_name] = {
                "description": aspect_label,
                "$ref": f"#/$defs/{target_schema}",
            }
            required.append(field_name)

        defn: dict = {
            "type": "object",
            "description": t.label,
            "properties": properties,
        }
        if required:
            defn["required"] = required
        definitions[schema_name] = defn

    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": olog.name,
        "description": olog.description,
        "$defs": definitions,
    }
    return schema


def generate_json_schema_str(olog: Olog) -> str:
    """Generate a JSON Schema string from an olog."""
    return json.dumps(generate_json_schema(olog), indent=2) + "\n"
