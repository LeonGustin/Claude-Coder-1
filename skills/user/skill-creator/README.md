# Skill Creator Agent

> Autonomously generate production-ready Claude Code skills from a single high-level description.

## Quick Start

```bash
# Create a skill interactively via Claude Code
claude code skill-creator "Create a skill that fetches real-time stock prices"

# Or use the helper script directly
python3 helper.py create \
  --description "Fetches real-time stock prices for given ticker symbols" \
  --name "stock-price-fetcher" \
  --output /mnt/skills/user
```

## Description

The Skill Creator Agent is a **meta-skill** — a skill that creates other skills. Given a plain-English description of what you want a skill to do, it:

1. Analyzes the description to determine required tools, inputs, and outputs
2. Creates a properly structured skill directory under `/mnt/skills/user/`
3. Writes a production-ready `SKILL.md` with YAML frontmatter and step-by-step agent instructions
4. Generates a `helper.py` for skills requiring external API calls or complex data processing
5. Produces a `README.md` and example JSON files for immediate use

This dramatically accelerates skill development — what might take 30 minutes of manual templating becomes a single-sentence invocation.

## Inputs

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `skill_description` | string | Yes | Natural language description of what the skill should do |
| `skill_name` | string | No | Kebab-case directory name (e.g. `stock-price-fetcher`). Inferred if omitted. |
| `output_path` | string | No | Base directory for skill creation. Defaults to `/mnt/skills/user/` |

## Outputs

| Name | Type | Description |
|------|------|-------------|
| `skill_path` | string | Absolute path to the created skill directory |
| `files_created` | array | List of `{path, size_bytes}` objects for each generated file |
| `skill_summary` | string | Human-readable description of the created skill and how to use it |

## Usage Examples

### Example 1: API Integration Skill

```
Input:  "Create a skill that checks whether a domain name is available for registration"
Output: /mnt/skills/user/domain-availability-checker/
        ├── SKILL.md       (3.1 KB)
        ├── README.md      (1.8 KB)
        ├── helper.py      (1.2 KB)
        ├── config.json    (0.3 KB)
        └── examples/
            ├── example1.json
            └── example2.json
```

### Example 2: Code Analysis Skill

```
Input:  "Create a skill that analyzes Python files for unused imports and variables"
Output: /mnt/skills/user/python-dead-code-analyzer/
        ├── SKILL.md       (4.0 KB)
        ├── README.md      (2.1 KB)
        ├── helper.py      (1.8 KB)
        └── examples/
            ├── example1.json
            └── example2.json
```

### Example 3: File Processing Skill

```
Input:  "Create a skill that converts CSV files to JSON with configurable column mapping"
Output: /mnt/skills/user/csv-to-json-converter/
        ├── SKILL.md       (3.6 KB)
        ├── README.md      (2.0 KB)
        ├── helper.py      (1.5 KB)
        └── examples/
            ├── example1.json
            └── example2.json
```

### Using the Helper Script

```bash
# List all skills in the default location
python3 helper.py list --path /mnt/skills/user

# Create a skill from a JSON spec file
python3 helper.py create --spec my_skill_spec.json --output /mnt/skills/user

# Validate an existing skill structure
python3 helper.py validate /mnt/skills/user/my-skill

# Overwrite an existing skill
python3 helper.py create \
  --description "Updated description" \
  --name "my-skill" \
  --overwrite
```

#### Spec File Format (`my_skill_spec.json`)

```json
{
  "name": "My Skill Name",
  "skill_name": "my-skill-name",
  "description": "One sentence description",
  "tags": ["category", "use-case"],
  "tools_used": ["Bash", "Write", "Read"],
  "inputs": [
    {"name": "input_param", "type": "string", "description": "What it does", "required": true}
  ],
  "outputs": [
    {"name": "result", "type": "object", "description": "The output"}
  ],
  "needs_helper": true,
  "needs_config": false,
  "overview": "Extended overview paragraph",
  "examples": [
    {
      "description": "Basic usage",
      "input": {"input_param": "sample value"},
      "expected_output": {"status": "success", "result": {}}
    }
  ]
}
```

## Error Handling

| Error | Cause | Resolution |
|-------|-------|------------|
| Skill already exists | Directory with that name present | Use `--overwrite` flag or choose a different name |
| Ambiguous description | Cannot determine inputs/tools from description | Add more context: "a skill that X by doing Y using Z API" |
| Missing `--description` | Required argument not provided | Always provide a description |
| Spec file not found | `--spec` path doesn't exist | Verify the path to your spec file |

## File Structure Reference

```
/mnt/skills/user/{skill-name}/
├── SKILL.md        ← Required. Agent instructions + YAML metadata
├── README.md       ← Required. Human documentation
├── helper.py       ← Optional. Python utilities for API calls / data processing
├── config.json     ← Optional. Configurable defaults and env var names
└── examples/
    ├── example1.json  ← Required. Realistic input/output pair
    └── example2.json  ← Required. Edge case or alternate scenario
```

## Dependencies

- Python 3.8+ (for helper.py)
- No external packages required for core functionality
- Individual generated skills may require packages (documented in their own READMEs)

---
*Skill Creator Agent v1.0 — Generated 2026-02-25*
