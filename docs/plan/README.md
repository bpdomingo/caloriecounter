# Plan docs

<!-- mdformat-toc -->

## Where to start

Start with [`001-plan-skateboard-roadmap.md`](./001-plan-skateboard-roadmap.md).

## Documents

| Document | Status | Notes |
| --- | --- | --- |
| [`001-plan-skateboard-roadmap.md`](./001-plan-skateboard-roadmap.md) | Pending | Delivery milestones (vertical slices) |
| [`002-plan-repo-layout-and-tooling.md`](./002-plan-repo-layout-and-tooling.md) | Approved | Monorepo layout, UV, Make, Docker PostgreSQL |
| [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md) | Approved | Schema + migrations + PostgreSQL with Alembic |
| [`004-plan-api-contracts.md`](./004-plan-api-contracts.md) | Pending | Endpoint list and conceptual request/response shapes |
| [`005-plan-backend-services.md`](./005-plan-backend-services.md) | Pending | Backend module boundaries and workflows |
| [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md) | Pending | UI routes, flows, component plan |
| [`007-plan-agentic-estimation.md`](./007-plan-agentic-estimation.md) | Pending | Tool-using estimator design (Gemini/Ollama switch) |
| [`900-template-plan.md`](./900-template-plan.md) | Template | Use for new plan docs |

## Cross-referencing between documents

Plan documents use GitHub-compatible markdown links to cross-reference related sections. This enables easy navigation and ensures consistency across plans.

### Link format

Use relative paths with anchor links to specific sections:

```markdown
[Link text](./other-plan-doc.md#section-anchor)
```

### Examples

- Link to a specific section: [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#core-entities)
- Link to endpoints: [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp)
- Link to milestones: [`001-plan-skateboard-roadmap.md`](./001-plan-skateboard-roadmap.md#milestone-0--manual-log-that-counts)

### Section anchors

GitHub automatically generates anchors from headers. Use lowercase, replace spaces with hyphens, and remove special characters:

- `## Core entities` → `#core-entities`
- `### Milestone 0 — "Manual log"` → `#milestone-0--manual-log-that-counts`
- `#### User Stories` → `#user-stories`

### Best practices

1. **Link to specific sections**: Don't just link to the document, link to the relevant section
2. **Use descriptive link text**: Make it clear what the link points to
3. **Keep links updated**: When sections are renamed, update all references
4. **Cross-reference in milestones**: Each milestone should link to related plans (data model, API contracts, backend services, frontend UI)

## Document structure

Each plan document follows this structure:

1. **Metadata**: Owner, status, last updated
2. **Goal**: What this plan delivers
3. **Constraints and decisions**: Key technical choices
4. **Milestones**: High-level delivery milestones (if applicable)
   - Each milestone includes:
     - **Related plans**: Links to other relevant documents
     - **User Stories**: User-facing features with acceptance criteria
     - **Technical Implementation**: Backend and frontend technical details
5. **Additional sections**: Varies by document type

## Legacy note

Older plan drafts that were previously kept under `tmp/` are now represented by the plan set above.
