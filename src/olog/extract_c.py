"""Extract a draft olog skeleton from C source code.

Parses C structs, typedefs, and enums using regex-based heuristics
(no full C parser dependency). Produces a draft olog YAML.
"""

from __future__ import annotations

import re

import yaml


def _snake_to_label(name: str) -> str:
    """Convert a C identifier to an olog label."""
    if not name:
        return "a thing"
    cleaned = re.sub(r"^(struct_|enum_|t_)", "", name)
    cleaned = re.sub(r"(_t|_s)$", "", cleaned)
    spaced = cleaned.replace("_", " ").lower()
    if not spaced or spaced[0] in "aeiou":
        return f"an {spaced}" if spaced else "a thing"
    return f"a {spaced}"


def _to_type_id(name: str) -> str:
    """Convert a C type name to an olog type ID."""
    cleaned = re.sub(r"^(struct\s+|enum\s+)", "", name)
    cleaned = re.sub(r"(_t|_s)$", "", cleaned)
    return cleaned.lower()


def extract_from_c_source(source: str) -> dict:
    """Extract a draft olog from C source code."""
    struct_names: set[str] = set()
    enum_names: set[str] = set()
    types: list[dict] = []
    aspects: list[dict] = []
    warnings: list[str] = []

    # Extract struct definitions
    struct_pattern = re.compile(
        r"(?:typedef\s+)?struct\s+(\w+)\s*\{([^}]*)\}",
        re.DOTALL,
    )
    for m in struct_pattern.finditer(source):
        struct_name = m.group(1)
        struct_names.add(struct_name)

    # Also catch typedef struct { ... } name;
    typedef_struct_pattern = re.compile(
        r"typedef\s+struct\s*(?:\w+)?\s*\{([^}]*)\}\s*(\w+)\s*;",
        re.DOTALL,
    )
    for m in typedef_struct_pattern.finditer(source):
        name = m.group(2)
        struct_names.add(name)

    # Extract enum definitions
    enum_pattern = re.compile(
        r"(?:typedef\s+)?enum\s+(\w+)\s*\{([^}]*)\}",
        re.DOTALL,
    )
    for m in enum_pattern.finditer(source):
        enum_name = m.group(1)
        enum_names.add(enum_name)

    # Create types
    for name in sorted(struct_names):
        types.append({
            "id": _to_type_id(name),
            "label": _snake_to_label(name),
        })

    for name in sorted(enum_names):
        types.append({
            "id": _to_type_id(name),
            "label": _snake_to_label(name),
        })

    # Now extract fields from structs
    all_type_names = struct_names | enum_names

    for m in struct_pattern.finditer(source):
        struct_name = m.group(1)
        body = m.group(2)
        _extract_fields(struct_name, body, all_type_names, aspects, warnings)

    for m in typedef_struct_pattern.finditer(source):
        struct_name = m.group(2)
        body = m.group(1)
        _extract_fields(struct_name, body, all_type_names, aspects, warnings)

    result: dict = {
        "name": "extracted_c",
        "description": "Draft olog extracted from C source. Review and refine.",
        "types": types,
        "aspects": aspects,
        "facts": [],
    }

    if warnings:
        result["_warnings"] = warnings

    return result


def _extract_fields(
    struct_name: str,
    body: str,
    all_type_names: set[str],
    aspects: list[dict],
    warnings: list[str],
) -> None:
    """Extract fields from a struct body."""
    src_id = _to_type_id(struct_name)

    # Match field declarations like: type_name field_name;
    # Also handle pointers: type_name *field_name;
    field_pattern = re.compile(
        r"(?:struct\s+|enum\s+)?(\w+)\s+(\**)(\w+)\s*(?:\[([^\]]*)\])?\s*;",
    )

    for fm in field_pattern.finditer(body):
        type_name = fm.group(1)
        field_name = fm.group(3)
        array_size = fm.group(4)

        # Skip basic C types
        if type_name in ("int", "unsigned", "char", "float", "double", "void",
                         "uint8_t", "uint16_t", "uint32_t", "uint64_t",
                         "int8_t", "int16_t", "int32_t", "int64_t",
                         "size_t", "bool", "ssize_t"):
            continue

        if type_name not in all_type_names:
            continue

        target_id = _to_type_id(type_name)
        aspect_id = f"{src_id}_{field_name}"

        # Arrays and pointer-to-arrays are non-functional
        if array_size is not None:
            warnings.append(
                f"# TODO: {struct_name}.{field_name} is an array "
                f"({type_name}[{array_size}]) — not functional."
            )
            continue

        aspects.append({
            "id": aspect_id,
            "label": f"has as {field_name.replace('_', ' ')}",
            "source": src_id,
            "target": target_id,
        })


def extract_c_to_yaml(source: str) -> str:
    """Extract a draft olog from C source and return as YAML string."""
    data = extract_from_c_source(source)
    warnings = data.pop("_warnings", [])
    output = yaml.dump(data, default_flow_style=False, sort_keys=False)
    if warnings:
        output += "\n# Warnings:\n" + "\n".join(warnings) + "\n"
    return output
