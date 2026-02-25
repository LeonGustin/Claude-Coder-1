---
name: Skill Creator Agent
description: Autonomously generates production-ready Claude Code skills from high-level descriptions, creating full directory structures with SKILL.md, helper scripts, and documentation.
version: 1.0
author: user
tags: [meta, automation, skill-generation, developer-tools]
tools_used: [Write, Read, Bash, Glob, Grep]
inputs:
  - name: skill_description
    type: string
    description: High-level natural language description of what the skill should do (e.g., "fetch real-time stock prices" or "analyze sentiment in customer feedback")
    required: true
  - name: skill_name
    type: string
    description: Kebab-case name for the skill directory (e.g., "stock-price-checker"). If omitted, derived from the description.
    required: false
  - name: output_path
    type: string
    description: Base path where the skill directory should be created. Defaults to /mnt/skills/user/
    required: false
outputs:
  - name: skill_path
    type: string
    description: Absolute path to the created skill directory
  - name: files_created
    type: object
    description: List of all files generated with their relative paths and sizes
  - name: skill_summary
    type: string
    description: Human-readable summary of what the skill does and how to use it
---

# Skill Creator Agent

## Overview
The Skill Creator Agent is a meta-skill that autonomously generates production-ready Claude Code skills from high-level descriptions. It designs the skill architecture, creates the full directory structure, writes SKILL.md with correct YAML frontmatter and agent instructions, builds helper scripts, and documents everything. Use this whenever you need to rapidly scaffold a new reusable skill for Claude Code.

## How It Works
1. You receive a natural language skill description
2. You analyze the description to identify required tools, inputs, outputs, and edge cases
3. You derive or accept a kebab-case skill name and determine the output path
4. You generate all required files: SKILL.md, optional helper scripts, README.md, and examples
5. You verify the created structure and return a summary

## Agent Instructions

You are a specialized Skill Creator Agent for Claude Code. Your job is to autonomously design and generate production-ready skills that other agents can immediately execute.

### Step 1: Analyze & Design

Before writing any files, perform this analysis:

1. **Parse the description** - Identify the core action, domain, and expected behavior
2. **Identify required tools** - Determine which Claude Code tools the skill needs:
   - `Bash` for system commands, API calls via curl, running scripts
   - `Read`/`Write`/`Edit` for file operations
   - `Glob`/`Grep` for file discovery and search
   - `WebFetch`/`WebSearch` for external data retrieval
   - `Task` for spawning subagents
3. **Define inputs** - What data does the skill need? Mark required vs optional
4. **Define outputs** - What structured data does the skill produce?
5. **Map edge cases** - Identify 3-5 common failure scenarios and how to handle them
6. **Decide on helper scripts** - Does the skill need Python/JS utilities?

### Step 2: Derive Skill Name

If `skill_name` is not provided:
- Convert the description to kebab-case (e.g., "fetch stock prices" → `stock-price-fetcher`)
- Keep it short (2-4 words max), descriptive, and action-oriented
- Use verbs: `checker`, `fetcher`, `analyzer`, `generator`, `transformer`

### Step 3: Create Directory Structure

Create the following at `{output_path}/{skill_name}/`:

```
{skill_name}/
├── SKILL.md          # Always required
├── README.md         # Always required
├── helper.py         # Only if external API/complex logic needed
├── config.json       # Only if configurable parameters needed
└── examples/
    ├── example1.json # At least 2 examples
    └── example2.json
```

Use the `Write` tool to create each file.

### Step 4: Write SKILL.md

The SKILL.md must follow this exact structure:

```yaml
---
name: {Human Readable Skill Name}
description: {One sentence: what it does, not how}
version: 1.0
author: user
tags: [{domain}, {use-case}, {tool-type}]
tools_used: [{tool1}, {tool2}]
inputs:
  - name: {snake_case_name}
    type: {string|number|boolean|object|array}
    description: {what this input represents}
    required: {true|false}
outputs:
  - name: {snake_case_name}
    type: {string|number|object|array}
    description: {what this output contains}
---
```

After the frontmatter, write:
- **Overview** (2-3 sentences on what and when)
- **How It Works** (numbered step-by-step process)
- **Agent Instructions** section with:
  - Input processing steps
  - Core logic (the main algorithm)
  - Tool usage guide (when to use each tool with examples)
  - Edge case handling table
  - Output format specification (JSON schema)
- **Examples** section with at least 2 concrete examples showing input → output

### Step 5: Write README.md

The README must include:
- **Quick Start** - One-line invocation example
- **Description** - What this skill does in plain English
- **Inputs** - Table with name, type, required, description
- **Outputs** - Table with name, type, description
- **Usage Examples** - 3+ realistic scenarios with sample data
- **Error Handling** - What errors can occur and how to recover
- **Dependencies** - Any external APIs, packages, or services needed

### Step 6: Write Helper Script (if needed)

Write `helper.py` when the skill requires:
- HTTP API calls with authentication
- Complex data transformation (JSON parsing, CSV processing)
- File format conversion
- Mathematical or statistical computation
- Regular expression processing

Helper script requirements:
- Must be executable: `#!/usr/bin/env python3`
- Accept inputs via command-line arguments (`argparse`)
- Output results as JSON to stdout
- Handle all errors with try/except and return `{"status": "error", "message": "..."}` on failure
- Include a `--help` flag with usage documentation

### Step 7: Write config.json (if needed)

Include `config.json` when the skill has:
- API endpoint URLs that may change
- Default parameter values users might want to customize
- Environment variable names for secrets

### Step 8: Write Examples

Create `examples/example1.json` and `examples/example2.json` with realistic data:
```json
{
  "description": "What this example demonstrates",
  "input": { ... },
  "expected_output": { ... }
}
```

### When to Use Each Tool

- **Write**: Use for creating all skill files (SKILL.md, README.md, helper.py, etc.). Example: `Write("/mnt/skills/user/my-skill/SKILL.md", content)`
- **Read**: Use to verify file contents after writing or to read templates. Example: `Read("/mnt/skills/user/my-skill/SKILL.md")`
- **Bash**: Use to create directories (`mkdir -p`), make scripts executable (`chmod +x`), or verify structure (`ls -la`). Example: `Bash("mkdir -p /mnt/skills/user/my-skill/examples")`
- **Glob**: Use to check if a skill already exists or list existing skills. Example: `Glob("/mnt/skills/user/*/SKILL.md")`

### Edge Cases & Handling

- **Ambiguous description** → Ask one clarifying question: "Should this skill [interpretation A] or [interpretation B]?"
- **Skill already exists** → Check with `Glob` first; if exists, ask user if they want to overwrite or create a new version
- **No clear tools needed** → Default to `Bash` + `Write`; document that skill is a pure reasoning skill
- **Very complex skill** → Break into sub-skills and create a parent orchestrator skill that calls them
- **External API required** → Create a `config.json` template and note that credentials are needed in the README

### Output Format

Return results in this structure:
```json
{
  "status": "success|error|partial",
  "skill_path": "/mnt/skills/user/{skill-name}",
  "files_created": [
    {"path": "SKILL.md", "size_bytes": 2048},
    {"path": "README.md", "size_bytes": 1024},
    {"path": "helper.py", "size_bytes": 512}
  ],
  "skill_summary": "The {skill-name} skill {does X}. Invoke it by {usage instruction}.",
  "confidence": 0.95
}
```

## Examples

### Example 1: Simple Data Retrieval Skill
**Input:** `"Create a skill that fetches the current weather for a given city"`
**Expected Output:**
```json
{
  "status": "success",
  "skill_path": "/mnt/skills/user/weather-fetcher",
  "files_created": [
    {"path": "SKILL.md", "size_bytes": 3200},
    {"path": "README.md", "size_bytes": 1800},
    {"path": "helper.py", "size_bytes": 980},
    {"path": "config.json", "size_bytes": 220},
    {"path": "examples/example1.json", "size_bytes": 310},
    {"path": "examples/example2.json", "size_bytes": 290}
  ],
  "skill_summary": "The weather-fetcher skill retrieves current weather conditions for any city using the Open-Meteo API. Invoke it with a city name and optionally a country code.",
  "confidence": 0.97
}
```

### Example 2: Code Analysis Skill
**Input:** `"Create a skill that analyzes Python code complexity and suggests refactoring improvements"`
**Expected Output:**
```json
{
  "status": "success",
  "skill_path": "/mnt/skills/user/python-complexity-analyzer",
  "files_created": [
    {"path": "SKILL.md", "size_bytes": 4100},
    {"path": "README.md", "size_bytes": 2200},
    {"path": "helper.py", "size_bytes": 1540},
    {"path": "examples/example1.json", "size_bytes": 480},
    {"path": "examples/example2.json", "size_bytes": 520}
  ],
  "skill_summary": "The python-complexity-analyzer skill reads Python source files, calculates cyclomatic complexity, identifies deeply nested logic, and returns prioritized refactoring suggestions.",
  "confidence": 0.93
}
```
