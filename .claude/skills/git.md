---
description: Stage all changes, create a semantic commit, and optionally push to GitHub
---

Follow these steps in order:

## 1. Review changes

Run `git status` and `git diff` to see all modified, added, and deleted files.

## 2. Stage everything

Run `git add -A` to stage all changes.

## 3. Semantic commit message

Determine the commit type based on the changes:

| Type | When to use |
|------|-------------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `chore` | Maintenance, deps, config, tooling |
| `docs` | Documentation only |
| `style` | Formatting, no logic change |
| `refactor` | Code restructure, no behavior change |
| `test` | Adding or updating tests |
| `perf` | Performance improvement |
| `ci` | CI/CD changes |

Format:
```
<type>(<optional scope>): <short description>

<optional body — explain the why, not the what>
```

Rules:
- Subject line: imperative mood, lowercase, no period, ≤72 chars
- Scope is optional but useful (e.g. `feat(estimation):`, `fix(ui):`)
- Include a body only if the why isn't obvious from the subject

## 4. Commit

Run `git commit -m "<message>"` with the composed message.

## 5. Ask about push

After committing, ask the user:

> "Push to GitHub? (`git push`)"

Only push if the user confirms.
