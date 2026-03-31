---
description: Apply documentation conventions when writing or reviewing docs
---

# Documentation Conventions Skill

Apply these conventions whenever writing or reviewing files in the `docs/` directory.

## Folder Structure

- `docs/functional/` — what the product does and why
- `docs/technical/` — how the system is designed and built
- `docs/plan/` — how we will deliver the product (phased roadmap, build plans)

## File Naming

```
NNN-<type>-<topic>.md   (numbering restarts per folder)
900-template-<type>.md  (templates)
```

## Required Header (every doc)

Every document must open with a metadata table followed by the `mdformat-toc` comment:

```markdown
| Field       | Value      |
|-------------|------------|
| Owner       | <name>     |
| Status      | Draft      |
| LastUpdated | YYYY-MM-DD |

<!-- mdformat-toc -->
```

Status values: `Draft`, `InReview`, `Approved`, `Pending`

## Section Order by Doc Type

### Functional
1. Purpose
2. Scope
3. Definitions (table)
4. Primary user journeys (+ acceptance criteria)
5. Functional requirements (table: Capability | Requirement | Priority | Notes)
6. Error handling
7. Open questions

### Technical
1. Overview
2. Goals and non-goals
3. Architecture (Mermaid diagrams)
4. Interfaces (table)
5. Data model (Mermaid ER)
6. Operational considerations
7. Security and privacy
8. Open questions

### Plan
1. Goal
2. Constraints and decisions (table: Topic | Decision | Rationale)
3. Skateboard approach
4. Milestones (table + sections with Related plans, User Stories, Technical Implementation)
5. Risks and mitigations (table)
6. Open questions

## User Story Format

```markdown
**US-XXX: <Title>**
- As a user, I want to <action>, so that <benefit>.
- Acceptance criteria:
  - [ ] criterion
```

## Cross-linking

Use relative paths with anchors:

```markdown
[Link text](./other-doc.md#section-anchor)
```

## Diagrams

Use Mermaid for all diagrams (sequence, flowchart, ER):

````markdown
```mermaid
<diagram content>
```
````

## Priority Values

`Must`, `Should`, `Could`
