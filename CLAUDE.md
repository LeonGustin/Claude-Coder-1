# CLAUDE.md — AI Assistant Guide for Claude-Coder-1

This file provides context and conventions for AI assistants (Claude, Copilot, etc.) working in this repository.

---

## Repository Overview

**Project:** Claude-Coder-1
**Owner:** LeonGustin
**Repository:** `http://local_proxy@127.0.0.1:64222/git/LeonGustin/Claude-Coder-1`
**Default Branch:** `master`

This is a fresh project repository initialized on 2026-02-23. As of this writing, it contains only a `README.md`. The project structure and technology stack are yet to be established.

---

## Current Repository State

```
Claude-Coder-1/
├── .git/
├── CLAUDE.md        ← this file
└── README.md
```

No source code, tests, build system, or configuration files have been added yet. When the stack is decided, update this document to reflect it.

---

## Git Conventions

### Branching

- **Default branch:** `master`
- **Feature/AI branches:** `claude/<description>-<session-id>` (e.g., `claude/claude-md-mm58mspjvmir0t14-4ta0q`)
- Branch names must be lowercase with hyphens; no underscores or spaces.

### Commit Messages

Follow the conventional commits format:

```
<type>(<scope>): <short summary>

[optional body]
```

Common types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`

Examples:
```
feat(auth): add JWT token validation
fix(api): handle null response from upstream
docs: update CLAUDE.md with project stack
```

- Keep the subject line under 72 characters.
- Use the imperative mood ("add", "fix", "update" — not "added", "fixed").
- Reference issue numbers where applicable: `fix(login): resolve redirect loop (#42)`

### Push Workflow

```bash
# Push a branch for the first time
git push -u origin <branch-name>

# Subsequent pushes
git push
```

AI-managed branches must start with `claude/` and end with the session ID to avoid permission errors.

---

## Development Workflow (General)

Since the stack is not yet defined, these are the default expectations an AI assistant should apply when the project is set up:

1. **Read before editing.** Always read the relevant file(s) before making changes.
2. **Minimal changes.** Only change what is necessary. Do not refactor, add comments, or restructure unrelated code.
3. **No speculative features.** Implement only what is explicitly requested.
4. **Keep it working.** After making changes, verify the project still builds/tests pass (once a build system is added).
5. **Never force-push to `master`.**

---

## When the Stack Is Established

Update this section once a language, framework, and tooling are chosen. Include:

- **Language / Runtime** — e.g., Node.js 20, Python 3.12, Go 1.22
- **Framework** — e.g., Express, FastAPI, Gin
- **Package manager** — e.g., npm, pnpm, pip, go modules
- **Test framework** — e.g., Jest, pytest, Go test
- **Linter / Formatter** — e.g., ESLint + Prettier, Ruff, gofmt
- **Build command** — e.g., `npm run build`
- **Test command** — e.g., `npm test`
- **Lint command** — e.g., `npm run lint`

---

## File Naming Conventions (Defaults)

Apply these unless the project's chosen framework dictates otherwise:

| Context | Convention | Example |
|---|---|---|
| Source files | `kebab-case` | `user-service.ts` |
| Classes/Types | `PascalCase` | `UserService` |
| Functions/variables | `camelCase` | `getUserById` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Test files | `<name>.test.<ext>` | `user-service.test.ts` |
| Config files | lowercase, dotfiles | `.eslintrc.json` |

---

## Security Notes

- Never commit secrets, API keys, tokens, or credentials.
- Add a `.gitignore` before committing any generated files, build artifacts, or environment files (`.env`).
- Validate all inputs at system boundaries (user input, external APIs).

---

## Updating This File

Keep this file current. When the project evolves, update:
- The repository state / directory tree
- The stack section with real commands
- Any team-specific conventions discovered during development

Last updated: 2026-02-27
