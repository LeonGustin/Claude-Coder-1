#!/usr/bin/env python3
"""
Skill Creator Helper Script

Utility functions for generating Claude Code skill files.
Accepts a skill specification via JSON input and produces
a structured directory layout with all required files.

Usage:
    python3 helper.py --name "my-skill" --description "Does X" --output /mnt/skills/user
    python3 helper.py --spec spec.json --output /mnt/skills/user
    python3 helper.py --list-skills --path /mnt/skills/user
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def to_kebab_case(text: str) -> str:
    """Convert a free-form string to a kebab-case skill name."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")


def infer_skill_name(description: str) -> str:
    """Derive a short kebab-case name from a description."""
    # Strip leading verbs like "create a skill that ..."
    description = re.sub(
        r"^(create|build|make|write|generate)\s+(a\s+)?(skill\s+(that|to|for|which)\s+)?",
        "",
        description,
        flags=re.IGNORECASE,
    )
    # Take first 5 words max
    words = description.split()[:5]
    name = " ".join(words)
    return to_kebab_case(name)


def skill_exists(skill_name: str, base_path: str) -> bool:
    """Return True if a skill directory already exists."""
    skill_dir = Path(base_path) / skill_name
    return skill_dir.exists()


# ---------------------------------------------------------------------------
# Template generators
# ---------------------------------------------------------------------------

def generate_skill_md(spec: dict) -> str:
    """Render a SKILL.md from a specification dict."""
    name = spec["name"]
    description = spec.get("description", "")
    tags = spec.get("tags", [])
    tools = spec.get("tools_used", ["Write", "Read", "Bash"])
    inputs = spec.get("inputs", [])
    outputs = spec.get("outputs", [])

    # YAML frontmatter
    inputs_yaml = "\n".join(
        f"  - name: {i['name']}\n"
        f"    type: {i.get('type', 'string')}\n"
        f"    description: {i.get('description', '')}\n"
        f"    required: {str(i.get('required', True)).lower()}"
        for i in inputs
    )
    outputs_yaml = "\n".join(
        f"  - name: {o['name']}\n"
        f"    type: {o.get('type', 'string')}\n"
        f"    description: {o.get('description', '')}"
        for o in outputs
    )

    tool_list = "[" + ", ".join(tools) + "]"
    tag_list = "[" + ", ".join(tags) + "]"

    content = f"""---
name: {name}
description: {description}
version: 1.0
author: user
tags: {tag_list}
tools_used: {tool_list}
inputs:
{inputs_yaml}
outputs:
{outputs_yaml}
---

# {name}

## Overview
{spec.get('overview', description)}

## How It Works
{spec.get('how_it_works', '1. Receive input\\n2. Process\\n3. Return structured output')}

## Agent Instructions

You are a specialized {name} agent. Your job is to:

1. **Input Processing** - Validate and parse all required inputs
2. **Core Logic** - {spec.get('core_logic', 'Execute the primary task using the appropriate tools')}
3. **Error Handling** - Return `{{"status": "error", "message": "..."}}` on failure
4. **Output Formatting** - Structure results as documented below

### When to Use Each Tool
{spec.get('tool_usage', '- **Bash**: Use for system commands and external API calls\\n- **Write**: Use for creating output files')}

### Edge Cases & Handling
{spec.get('edge_cases', '- **Invalid input** → Validate early and return descriptive error\\n- **External service unavailable** → Return error with retry suggestion')}

### Output Format
```json
{{
  "status": "success|error|partial",
  "result": {{}},
  "metadata": {{}},
  "confidence": 0.0
}}
```

## Examples

### Example 1
**Input:** See `examples/example1.json`
**Expected Output:** Successful execution with structured result

### Example 2
**Input:** See `examples/example2.json`
**Expected Output:** Edge case handled gracefully
"""
    return content


def generate_readme(spec: dict, skill_name: str) -> str:
    """Render a README.md from a specification dict."""
    name = spec["name"]
    description = spec.get("description", "")
    inputs = spec.get("inputs", [])
    outputs = spec.get("outputs", [])

    inputs_table = "| Name | Type | Required | Description |\n|------|------|----------|-------------|\n"
    for i in inputs:
        req = "Yes" if i.get("required", True) else "No"
        inputs_table += f"| `{i['name']}` | {i.get('type','string')} | {req} | {i.get('description','')} |\n"

    outputs_table = "| Name | Type | Description |\n|------|------|-------------|\n"
    for o in outputs:
        outputs_table += f"| `{o['name']}` | {o.get('type','string')} | {o.get('description','')} |\n"

    return f"""# {name}

> {description}

## Quick Start

```
# Invoke via Claude Code
claude code "{skill_name}" --input '{{"your_input": "value"}}'
```

## Description

{spec.get('readme_description', description)}

## Inputs

{inputs_table}

## Outputs

{outputs_table}

## Usage Examples

### Basic Usage
```json
{{
  "input": {{}},
  "expected_output": {{
    "status": "success",
    "result": {{}}
  }}
}}
```

See `examples/` directory for complete worked examples.

## Error Handling

| Error | Cause | Resolution |
|-------|-------|------------|
| `status: "error"` with `message` | Invalid input or service failure | Check the message field for details |
| Missing required field | Input validation failed | Provide all required inputs |
| External service unavailable | Network or API issue | Retry after a short delay |

## Dependencies

{spec.get('dependencies', 'No external dependencies required.')}

---
*Generated by Skill Creator Agent on {datetime.utcnow().strftime('%Y-%m-%d')}*
"""


def generate_example(index: int, spec: dict) -> dict:
    """Generate a placeholder example JSON."""
    examples = spec.get("examples", [])
    if index < len(examples):
        return examples[index]

    # Fallback placeholder
    return {
        "description": f"Example {index + 1}: basic usage",
        "input": {i["name"]: f"<{i.get('type','string')} value>" for i in spec.get("inputs", [])},
        "expected_output": {
            "status": "success",
            "result": {},
            "metadata": {"generated_at": datetime.utcnow().isoformat()},
            "confidence": 0.9,
        },
    }


def generate_config(spec: dict) -> dict:
    """Generate a config.json template if the spec requests it."""
    return {
        "version": "1.0",
        "defaults": spec.get("config_defaults", {}),
        "environment_variables": spec.get("env_vars", {}),
        "description": "Configuration for " + spec.get("name", "this skill"),
    }


# ---------------------------------------------------------------------------
# Main scaffold function
# ---------------------------------------------------------------------------

def scaffold_skill(spec: dict, base_path: str, overwrite: bool = False) -> dict:
    """
    Create the full skill directory structure from a specification.

    Returns a result dict with status, skill_path, and files_created.
    """
    skill_name = spec.get("skill_name") or infer_skill_name(spec.get("description", "unnamed-skill"))
    skill_dir = Path(base_path) / skill_name

    if skill_dir.exists() and not overwrite:
        return {
            "status": "error",
            "message": f"Skill '{skill_name}' already exists at {skill_dir}. Use --overwrite to replace it.",
            "skill_path": str(skill_dir),
        }

    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "examples").mkdir(exist_ok=True)

    files_created = []

    def write_file(relative_path: str, content: str) -> None:
        full_path = skill_dir / relative_path
        full_path.write_text(content, encoding="utf-8")
        files_created.append({
            "path": relative_path,
            "size_bytes": len(content.encode("utf-8")),
        })

    # SKILL.md
    write_file("SKILL.md", generate_skill_md(spec))

    # README.md
    write_file("README.md", generate_readme(spec, skill_name))

    # Examples
    for i in range(2):
        write_file(f"examples/example{i + 1}.json", json.dumps(generate_example(i, spec), indent=2))

    # Optional: config.json
    if spec.get("needs_config", False):
        write_file("config.json", json.dumps(generate_config(spec), indent=2))

    # Optional: helper script stub
    if spec.get("needs_helper", False):
        stub = (
            "#!/usr/bin/env python3\n"
            '"""Helper script for ' + spec.get("name", skill_name) + '"""\n\n'
            "import argparse\nimport json\nimport sys\n\n\n"
            "def main():\n"
            "    parser = argparse.ArgumentParser()\n"
            '    parser.add_argument("--input", required=True, help="JSON input")\n'
            "    args = parser.parse_args()\n\n"
            "    try:\n"
            "        data = json.loads(args.input)\n"
            "        # TODO: implement skill logic here\n"
            '        print(json.dumps({"status": "success", "result": data}))\n'
            "    except Exception as exc:\n"
            '        print(json.dumps({"status": "error", "message": str(exc)}))\n'
            "        sys.exit(1)\n\n\n"
            'if __name__ == "__main__":\n'
            "    main()\n"
        )
        write_file("helper.py", stub)
        # Make executable
        helper_path = skill_dir / "helper.py"
        helper_path.chmod(helper_path.stat().st_mode | 0o111)

    return {
        "status": "success",
        "skill_path": str(skill_dir),
        "skill_name": skill_name,
        "files_created": files_created,
        "skill_summary": (
            f"The '{skill_name}' skill has been created at {skill_dir}. "
            f"It {spec.get('description', '')}. "
            f"Edit SKILL.md to refine agent instructions before use."
        ),
    }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scaffold a new Claude Code skill from a specification.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command")

    # create
    create = subparsers.add_parser("create", help="Create a new skill")
    create.add_argument("--name", help="Skill name (kebab-case). Inferred if omitted.")
    create.add_argument("--description", required=True, help="One-sentence skill description")
    create.add_argument("--output", default="/mnt/skills/user", help="Base output directory")
    create.add_argument("--spec", help="Path to a JSON spec file (overrides other flags)")
    create.add_argument("--overwrite", action="store_true", help="Overwrite existing skill")

    # list
    lst = subparsers.add_parser("list", help="List existing skills")
    lst.add_argument("--path", default="/mnt/skills/user", help="Skills base directory")

    # validate
    val = subparsers.add_parser("validate", help="Validate a skill directory")
    val.add_argument("skill_path", help="Path to the skill directory to validate")

    return parser


def cmd_create(args) -> None:
    if args.spec:
        spec_path = Path(args.spec)
        if not spec_path.exists():
            print(json.dumps({"status": "error", "message": f"Spec file not found: {args.spec}"}))
            sys.exit(1)
        spec = json.loads(spec_path.read_text())
    else:
        spec = {
            "name": args.name or infer_skill_name(args.description).replace("-", " ").title(),
            "skill_name": args.name or infer_skill_name(args.description),
            "description": args.description,
        }

    result = scaffold_skill(spec, args.output, overwrite=args.overwrite)
    print(json.dumps(result, indent=2))
    if result["status"] != "success":
        sys.exit(1)


def cmd_list(args) -> None:
    base = Path(args.path)
    if not base.exists():
        print(json.dumps({"status": "error", "message": f"Path does not exist: {args.path}"}))
        sys.exit(1)
    skills = []
    for skill_dir in sorted(base.iterdir()):
        if skill_dir.is_dir():
            skill_md = skill_dir / "SKILL.md"
            skills.append({
                "name": skill_dir.name,
                "path": str(skill_dir),
                "has_skill_md": skill_md.exists(),
            })
    print(json.dumps({"status": "success", "skills": skills, "count": len(skills)}, indent=2))


def cmd_validate(args) -> None:
    skill_dir = Path(args.skill_path)
    issues = []
    required_files = ["SKILL.md", "README.md"]
    for f in required_files:
        if not (skill_dir / f).exists():
            issues.append(f"Missing required file: {f}")
    if issues:
        print(json.dumps({"status": "error", "issues": issues}))
        sys.exit(1)
    print(json.dumps({"status": "success", "message": "Skill structure is valid", "path": str(skill_dir)}))


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "create":
        cmd_create(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "validate":
        cmd_validate(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
