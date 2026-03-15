# Frontend UI plan (React + TS + Tailwind + shadcn/ui)

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Pending |
| **LastUpdated** | 2026-02-24 |

## Goal

This plan describes the frontend in `src/ui/` and how it supports the core product loop: onboard → set targets → log meal (photo+text) → see estimate and confidence → edit with provenance → understand daily totals → view weekly trends. The UI should prioritize speed and clarity, and it should actively support trust-building when confidence is low.

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| UI framework | React + TypeScript | typed UI + broad ecosystem |
| Styling | Tailwind + shadcn/ui | fast iteration + good defaults |
| Data fetching | React Query | caching, retries, loading states |
| Charts | Recharts | simple weekly trend visualization |

## Information architecture

| Route | Page | Purpose |
| --- | --- | --- |
| `/onboarding` | Onboarding | collect profile + goals (recommended + override) |
| `/journal` | Daily Journal | list meals/workouts, totals vs targets, quick add |
| `/meals/:id` | Meal Detail | estimate display, confidence, edit flow |
| `/trends` | Trends | weekly averages + macro split trend |
| `/settings` | Settings | units, reminders, timezone (later) |

## Primary UI flows

### Onboarding flow

The onboarding should feel like a guided setup, but it should always allow overrides. The user should exit onboarding with an active goal plan and land on the journal showing targets at the top.

### Log meal flow (photo-first)

The “Add meal” interaction should default to the camera/upload first, then optional short text. Immediately after submit, the journal should show the new meal with status:

- `Estimating…` (job in progress) or
- `Needs estimate` (failure / delayed), with a visible “Retry” action.

### Confidence-driven affordances

Confidence should influence UI emphasis:

| Confidence | UI treatment | Rationale |
| --- | --- | --- |
| High | compact explanation, subtle edit entry point | don’t slow user down |
| Medium | show assumptions and “Edit” button | encourage quick corrections |
| Low | prominent “Review/Edit” + highlight assumptions | trust protection |

### Edit flow with provenance

The meal detail page should show both values:

- **Estimated** (original agent output)
- **Effective** (edited, if edits exist; otherwise same as estimated)

Edits should be component-based first, with an “escape hatch” to directly override totals. The UI should allow reverting back to the estimate to reinforce trust and experimentation.

### Meal breakdown visibility

The meal detail page should surface what the system interpreted from the meal (photo/text) and how each item was grounded, so users can understand and correct estimation errors.

**US-006-B: Meal breakdown visibility**

- As a user, I want to see what the system interpreted from my meal (photo/text) and how each item was grounded, so that I can understand and correct estimation errors.
- Acceptance criteria:
  - [ ] Meal Detail shows a clear component-by-component breakdown (food name, quantity, unit) from the interpretation stage.
  - [ ] Each component shows per-item nutrition (calories, protein, carbs, fat) when available.
  - [ ] Optional: USDA match reference (fdc_id or link) for transparency/debugging.
  - [ ] Optional: expandable "Raw breakdown" or "Debug JSON" for developers.

## State and API usage

The frontend should treat the backend as the system of record. Client state should mostly be:

- form state (onboarding, edit forms)
- React Query cache (meals list, meal detail, totals, trends)

Polling is acceptable for MVP to update estimation status; later we can add server-sent events.

## Component plan (shadcn-style)

| Component | Used on | Notes |
| --- | --- | --- |
| `GoalSummaryCard` | Journal | calories and macro progress |
| `MealListItem` | Journal | thumb, title, status, calories/macros |
| `MealCaptureDialog` | Journal | upload + short text + meal label/time |
| `ConfidenceBadge` | Meal Detail, list | high/medium/low |
| `MealEstimatePanel` | Meal Detail | explanation + assumptions |
| `MealBreakdownPanel` | Meal Detail | component-by-component breakdown with per-item nutrition + optional USDA reference |
| `MealEditPanel` | Meal Detail | components editor + overrides |
| `MacroSplitChart` | Trends | Recharts stacked/line |

## Key diagrams

```mermaid
sequenceDiagram
  participant User as User
  participant UI as ReactUI
  participant API as FastAPI

  User->>UI: AddMeal(photo,text)
  UI->>API: POST /meals
  API-->>UI: meal(status=estimating_or_needs_estimate)
  UI->>API: GET /meals/:id (poll)
  API-->>UI: meal(status=estimated, payload)
  User->>UI: EditMeal(components/portion)
  UI->>API: POST /meals/:id/revisions
  API-->>UI: meal(effective updated)
```

## Open questions

- Do you want the UI to support offline-first behavior (queue actions) for MVP, or keep it online-only (simpler)?
