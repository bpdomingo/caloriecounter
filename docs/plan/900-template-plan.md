# <Plan Doc Title>

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | <name> |
| **Status** | Draft \| InReview \| Approved |
| **LastUpdated** | YYYY-MM-DD |

<!-- mdformat-toc -->

## Goal

Write 1 paragraph describing what this plan delivers and what “done” means.

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| RepoLayout | `src/app`, `src/ui`, `src/tests` | Single `src/` tree with clear boundaries |
| PythonTooling | UV | Fast environment + lockfile |

## Skateboard approach (end-to-end slices)

Describe the smallest vertical slice first, then expand capability-by-capability.

## Milestones

| Milestone | User-visible outcome | Backend | Frontend | Notes |
| --- | --- | --- | --- | --- |
| 0 | <outcome> | <work> | <work> | <notes> |

### Milestone 0 — "<Milestone Name>"

<Brief description of what this milestone delivers and why it matters.>

- **Frontend**: <high-level frontend deliverables>
- **Backend**: <high-level backend deliverables>
- **Data**: <data model changes or additions>

**Related plans:**
- Data model: [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#<section-anchor>)
- API contracts: [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#<section-anchor>)
- Backend services: [`005-plan-backend-services.md`](./005-plan-backend-services.md#<section-anchor>)
- Frontend UI: [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#<section-anchor>)

#### User Stories

**US-XXX: <Story Title>**
- As a user, I want to <action>, so that <benefit>.
- Acceptance criteria:
  - [ ] <criterion 1>
  - [ ] <criterion 2>
  - [ ] <criterion 3>

#### Technical Implementation

**Backend:**
- <API endpoint or service>: <description> (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#<section-anchor>))
- <Service or module>: <description> (see [`005-plan-backend-services.md`](./005-plan-backend-services.md#<section-anchor>))
- Database models: <models> (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#<section-anchor>))

**Frontend:**
- Routes: <routes> (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#<section-anchor>))
- Components:
  - `<ComponentName>` - <description>
  - `<ComponentName>` - <description>
- State management: <approach>
- <Other technical details>

## Risks and mitigations

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| <risk> | <impact> | <mitigation> |

## Open questions

- <question>

