## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | InReview |
| **LastUpdated** | 2026-02-24 |

<!-- mdformat-toc -->

This folder contains project documentation, organized by **document type**.

## Directory structure

| Folder | Purpose | Examples |
| --- | --- | --- |
| [`docs/functional/`](functional/README.md) | What the product does and why | functional spec, user journeys, requirements |
| [`docs/technical/`](technical/README.md) | How the system is designed and built | architecture, API contracts, DB schema, security |
| [`docs/plan/`](plan/README.md) | How we will deliver the product (skateboard approach) | phased roadmap, build plans, checklists |

## Document naming convention

- **Format**: `NNN-<type>-<topic>.md` (numbering restarts per folder)
- **Examples**:
  - `001-functional-spec.md`
  - `010-technical-architecture.md`
  - `001-plan-skateboard-roadmap.md`

## Required sections (all docs)

Use the corresponding template in each folder.

- **Metadata table** (owner, status, last updated)
- **Scope** (in/out)
- **Decisions** (with rationale)
- **Diagrams** (Mermaid when useful)
- **Open questions**

## Diagram convention

- Use Mermaid (```` ```mermaid ````) for sequence diagrams, flowcharts, and ERDs.
- Keep node IDs free of spaces (camelCase / snake_case).

## Contents

### `docs/functional/`

| Document | Status |
| --- | --- |
| [`functional/README.md`](functional/README.md) | Pending |
| [`functional/001-functional-spec.md`](functional/001-functional-spec.md) | Pending |
| [`functional/900-template-functional.md`](functional/900-template-functional.md) | Template |

### `docs/plan/`

| Document | Status |
| --- | --- |
| [`plan/README.md`](plan/README.md) | Pending |
| [`plan/001-plan-skateboard-roadmap.md`](plan/001-plan-skateboard-roadmap.md) | Pending |
| [`plan/002-plan-repo-layout-and-tooling.md`](plan/002-plan-repo-layout-and-tooling.md) | Pending |
| [`plan/003-plan-data-model-and-migrations.md`](plan/003-plan-data-model-and-migrations.md) | Pending |
| [`plan/004-plan-api-contracts.md`](plan/004-plan-api-contracts.md) | Pending |
| [`plan/005-plan-backend-services.md`](plan/005-plan-backend-services.md) | Pending |
| [`plan/006-plan-frontend-ui.md`](plan/006-plan-frontend-ui.md) | Pending |
| [`plan/007-plan-agentic-estimation.md`](plan/007-plan-agentic-estimation.md) | Pending |
| [`plan/900-template-plan.md`](plan/900-template-plan.md) | Template |

### `docs/technical/`

| Document | Status |
| --- | --- |
| [`technical/README.md`](technical/README.md) | Pending |
| [`technical/900-template-technical.md`](technical/900-template-technical.md) | Template |
