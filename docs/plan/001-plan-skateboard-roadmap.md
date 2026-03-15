# Skateboard roadmap (vertical slices)

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Approved |
| **LastUpdated** | 2026-02-09 |

<!-- mdformat-toc -->

## Goal

This roadmap sequences delivery so that each milestone is a **usable end-to-end product slice**. The intent is to minimize time-to-feedback, especially for the highest-risk area (meal estimation trust), while keeping the codebase structured for later scale-up (auth, multi-user).

## Constraints and decisions

| Topic | Decision | Rationale |
| --- | --- | --- |
| Runtime | Backend local, PostgreSQL in Docker | Fast iteration with production-ready database |
| Auth | Single-user local | Simplifies MVP and data model; defers auth/security concerns |
| DB | PostgreSQL from day 1 | Production-ready; already available in Docker container |
| Nutrition source | USDA FoodData Central | Canonical macro/calorie source with good generic coverage |
| Estimation | Image-first | Matches your preference; increases need for guardrails and provenance |
| Agent style | Tool-using agent | Deterministic nutrition math; LLM drives interpretation and tool choices |
| LLM | Gemini or Ollama via env switch | Enables cloud quality and local experimentation |
| Images | Filesystem storage | Simple local persistence; DB stores references |

## Skateboard approach

The "skateboard" is a thin vertical slice that includes: **UI capture → API request → persistence → derived totals → UI feedback**. Each milestone expands capability while preserving that end-to-end feel.

### Milestone 0 — "Manual log that counts"

In this slice, the user can onboard, set targets, and log a meal by text. The system computes macros/calories via USDA lookup and updates daily totals immediately. This proves that the journal and totals model works before introducing photos, agents, and revisions.

- **Frontend**: goal setup, daily journal, add meal (text-only)
- **Backend**: profile/goal endpoints, meal CRUD, USDA lookup
- **Data**: meals with explicit user-provided quantities (or default serving), daily totals

**Related plans:**
- Data model: [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#core-entities)
- API contracts: [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp)
- Backend services: [`005-plan-backend-services.md`](./005-plan-backend-services.md#service-boundaries-within-srcapp)
- Frontend UI: [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#information-architecture)

#### User Stories

**US-001: Onboard and set profile**
- As a user, I want to complete an onboarding flow that collects my basic profile information, so that the app can personalize my experience.
- Acceptance criteria:
  - [x] User can enter basic profile information (name, age, activity level)
  - [x] Profile persists across sessions
  - [x] User can update profile later

**US-002: Set daily nutrition goals**
- As a user, I want to set my daily calorie and macro targets, so that I can track my progress against my goals.
- Acceptance criteria:
  - [x] User can input daily calorie target
  - [x] User can set macro percentages (protein/carb/fat) or use recommended defaults
  - [x] User can override recommended values
  - [x] Active goal plan persists and displays on journal page
  - [x] Only one active goal plan exists at a time

**US-003: Log meal by text input**
- As a user, I want to log a meal by typing food names and quantities, so that I can track calories without photos.
- Acceptance criteria:
  - [x] User can enter food name and quantity
  - [x] System looks up nutrition information via USDA API
  - [x] User can select from USDA search results if multiple matches exist
  - [x] Meal appears in daily journal immediately after creation
  - [x] Meal includes timestamp and optional meal label (breakfast/lunch/dinner/snack)

**US-004: View daily journal with totals**
- As a user, I want to see my meals for the day and how they compare to my targets, so that I can understand my progress.
- Acceptance criteria:
  - [x] Journal displays all meals for selected date
  - [x] Daily totals (calories + macros) are calculated and displayed
  - [x] Totals compare against active goal plan targets
  - [x] Progress indicators show remaining calories/macros
  - [x] User can navigate between dates

#### Technical Implementation

**Backend:**
- Profile API endpoints: `GET /api/profile`, `PUT /api/profile` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- Goal plan API endpoints: `GET /api/goals/active`, `PUT /api/goals/active` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- Meal CRUD endpoints: `POST /api/meals`, `GET /api/meals?date=YYYY-MM-DD` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- Daily totals endpoint: `GET /api/totals/daily?date=YYYY-MM-DD` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- USDA FoodData Central integration service (see [`005-plan-backend-services.md`](./005-plan-backend-services.md#service-boundaries-within-srcapp))
- Daily totals calculation service (aggregates meals for a day)
- Database models: `UserProfile`, `GoalPlan`, `MealEntry` (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#core-entities))

**Frontend:**
- Routes: `/onboarding`, `/journal`, `/meals/new` (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#information-architecture))
- Components:
  - `OnboardingFlow` - multi-step onboarding wizard
  - `GoalSetupForm` - goal plan configuration with recommended defaults
  - `MealForm` - text-based meal entry with USDA search
  - `JournalList` - daily meal list view
  - `DailyTotalsCard` - progress display vs targets
- State management: React Query for API data, form state for inputs
- Date navigation: calendar picker or prev/next day controls

### Milestone 1 — "Photo upload + async estimate"

This slice adds photo upload and a meal can be created even when estimation fails. The user sees "needs estimate" state, then a computed estimate appears. The emphasis is on robustness and trust: show explanation, confidence, and enable edits.

- **Frontend**: photo+text capture, meal detail view, estimate status
- **Backend**: upload pipeline, background estimation job, estimate persistence
- **Data**: image path, estimate payload, confidence/rationale

**Related plans:**
- Agentic estimation: [`007-plan-agentic-estimation.md`](./007-plan-agentic-estimation.md)
- Data model: [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#core-entities)
- API contracts: [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp)
- Backend services: [`005-plan-backend-services.md`](./005-plan-backend-services.md#background-job-approach-local)
- Frontend UI: [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#log-meal-flow-photo-first)

#### User Stories

**US-005: Capture meal with photo**
- As a user, I want to upload a photo of my meal along with optional text, so that the system can estimate nutrition automatically.
- Acceptance criteria:
  - [x] User can upload image from camera or file picker
  - [x] User can add optional text description
  - [x] User can set meal label and timestamp
  - [x] Meal is created immediately, even if estimation hasn't completed
  - [x] Image is stored and accessible for viewing

**US-006: View meal estimate with confidence**
- As a user, I want to see the system's estimate of my meal's nutrition with a confidence indicator, so that I know how much to trust the estimate.
- Acceptance criteria:
  - [x] Meal detail page shows estimated calories and macros
  - [x] Confidence tier (high/medium/low) is displayed prominently
  - [x] Explanation of assumptions is shown
  - [x] User can see breakdown by component (food items)
  - [x] Status indicators show: `estimating`, `estimated`, or `needs-estimate`

**US-007: Handle estimation failures gracefully**
- As a user, I want meals to be saved even when estimation fails, so that I don't lose my log entry.
- Acceptance criteria:
  - [x] Meal appears in journal with `needs-estimate` status
  - [x] User can manually retry estimation
  - [x] User can manually enter nutrition if estimation fails
  - [x] Error messages are clear and actionable

#### Technical Implementation

**Backend:**
- Image upload endpoint: `POST /api/meals` with multipart form data (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#meal-create-request))
- Image storage: filesystem storage in `uploads/` directory (see [`002-plan-repo-layout-and-tooling.md`](./002-plan-repo-layout-and-tooling.md#proposed-repo-structure))
- Background estimation job: async task queue for meal estimation (see [`005-plan-backend-services.md`](./005-plan-backend-services.md#background-job-approach-local))
- Estimator agent orchestration: tool-using agent with LLM provider abstraction (see [`007-plan-agentic-estimation.md`](./007-plan-agentic-estimation.md#high-level-pipeline-two-stage))
- Meal estimate persistence: `MealEstimate` model stores payload, confidence, explanation (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#core-entities))
- Meal detail endpoint: `GET /api/meals/{meal_id}` returns estimate payload (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#meal-detail-response))
- Retry estimation endpoint: `POST /api/meals/{meal_id}/retry-estimate` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- Error handling: graceful degradation when LLM or USDA unavailable (see [`005-plan-backend-services.md`](./005-plan-backend-services.md#error-handling-strategy))

**Frontend:**
- Meal capture component: `MealCaptureDialog` with image upload and text input (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#component-plan-shadcn-style))
- Meal detail page: route `/meals/:id` with estimate display (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#information-architecture))
- Components:
  - `MealEstimatePanel` - shows estimate breakdown, confidence badge, explanation
  - `ConfidenceBadge` - visual indicator for confidence tier
  - `MealStatusIndicator` - shows estimation status
- Polling mechanism: React Query polling to update meal status when estimating
- Image display: thumbnail in journal list, full image on detail page

### Milestone 2 — "Edits with provenance (trust builder)"

This slice introduces the core trust loop: users can correct the system, and the system retains both the original estimate and the edited version. The journal uses the "effective" values for totals while still exposing provenance.

- **Frontend**: component editor, portion scaling, add/remove components, revert to estimate
- **Backend**: revision model, apply edit deltas, compute effective totals
- **Data**: revisions history + "effective snapshot"

**Related plans:**
- Data model: [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#provenance-model-recommended)
- API contracts: [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp)
- Backend services: [`005-plan-backend-services.md`](./005-plan-backend-services.md#edit-flow-with-provenance)
- Frontend UI: [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#edit-flow-with-provenance)

#### User Stories

**US-008: Edit meal components and portions**
- As a user, I want to edit the components and portions of an estimated meal, so that I can correct inaccuracies.
- Acceptance criteria:
  - [x] User can adjust portion sizes for existing components
  - [x] User can add new components to a meal
  - [x] User can remove components from a meal
  - [x] User can search and add USDA foods manually
  - [x] Totals update immediately as user edits
  - [x] Changes are saved as a revision

**US-009: View edit history and provenance**
- As a user, I want to see both the original estimate and my edited version, so that I understand what changed.
- Acceptance criteria:
  - [x] Meal detail shows "Estimated" vs "Effective" values side-by-side
  - [x] Revision history is visible
  - [x] User can see what changed in each revision
  - [x] Original estimate is always accessible

**US-010: Revert to original estimate**
- As a user, I want to revert my edits back to the original estimate, so that I can experiment without losing the baseline.
- Acceptance criteria:
  - [x] User can revert to original estimate with one action
  - [x] Revert creates a new revision (doesn't delete history)
  - [x] Totals update to reflect reverted state
  - [x] User can see that estimate is now "effective"

**US-011: See effective totals in journal**
- As a user, I want my daily totals to reflect my edited values, not just estimates, so that my tracking is accurate.
- Acceptance criteria:
  - [x] Daily totals use "effective" values (edited if exists, else estimate)
  - [x] Journal list shows effective calories/macros per meal
  - [x] Totals update immediately when edits are saved
  - [x] Visual indicator shows which meals have been edited

#### Technical Implementation

**Backend:**
- Revision creation endpoint: `POST /api/meals/{meal_id}/revisions` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- Revision model: `MealRevision` stores edit deltas or full snapshots (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#core-entities))
- Effective totals computation: latest revision if exists, else estimate (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#provenance-model-recommended))
- Meal detail response: includes both `estimate` and `effective` objects, plus `revisions` array (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#meal-detail-response))
- Provenance preservation: original estimate always retained, revisions maintain history (see [`005-plan-backend-services.md`](./005-plan-backend-services.md#edit-flow-with-provenance))
- Nutrition math service: portion scaling, component aggregation, macro calculations

**Frontend:**
- Edit components: `MealEditPanel` for component editing (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#component-plan-shadcn-style))
- Components:
  - `ComponentEditor` - edit individual food components
  - `PortionSlider` - adjust portion sizes
  - `AddComponentForm` - search and add new components
  - `ProvenanceView` - side-by-side estimate vs effective display
  - `RevisionHistory` - list of revisions with diffs
- Revert action: button to revert to estimate, creates new revision
- Real-time totals: totals update as user edits (optimistic updates)
- Visual indicators: badges/icons showing edited vs estimated meals

### Milestone 3 — "Trends + habit mechanics"

This slice adds weekly trends with charts and basic streak logic. The goal is to make the app valuable beyond single entries, and to validate that derived aggregations work correctly (and are fast enough) in PostgreSQL.

- **Frontend**: weekly trends (Recharts), streak display
- **Backend**: weekly aggregates endpoints, streak calculation
- **Data**: derived daily summaries (computed, not stored, unless needed later)

**Related plans:**
- API contracts: [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp)
- Backend services: [`005-plan-backend-services.md`](./005-plan-backend-services.md#totals-and-trends)
- Frontend UI: [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#component-plan-shadcn-style)

#### User Stories

**US-012: View weekly nutrition trends**
- As a user, I want to see my weekly nutrition trends in a chart, so that I can understand patterns over time.
- Acceptance criteria:
  - [x] User can view weekly averages for calories and macros
  - [x] Charts show daily values and weekly averages
  - [x] User can navigate between weeks
  - [x] Macro split (protein/carb/fat) is visualized
  - [x] Trends use effective values (edited meals, not just estimates)

**US-013: Track logging streak**
- As a user, I want to see my current streak of days with logged meals, so that I'm motivated to maintain consistency.
- Acceptance criteria:
  - [x] Current streak count is displayed prominently
  - [x] Streak increments when user logs at least one meal per day
  - [x] Streak resets if a day passes with no meals logged
  - [x] Streak uses strict midnight boundary (see [`001-plan-skateboard-roadmap.md`](./001-plan-skateboard-roadmap.md#open-questions))
  - [x] Visual indicator shows streak status

**US-014: Compare weekly progress to goals**
- As a user, I want to see how my weekly averages compare to my daily targets, so that I can adjust my habits.
- Acceptance criteria:
  - [x] Weekly averages are compared to active goal plan targets
  - [x] Visual indicators show over/under target
  - [x] User can see which days contributed most to weekly totals
  - [x] Trends help identify patterns (e.g., weekend overeating)

#### Technical Implementation

**Backend:**
- Weekly trends endpoint: `GET /api/trends/weekly?weekStart=YYYY-MM-DD` (see [`004-plan-api-contracts.md`](./004-plan-api-contracts.md#endpoints-mvp))
- Weekly aggregation service: computes daily averages, macro splits, totals (see [`005-plan-backend-services.md`](./005-plan-backend-services.md#totals-and-trends))
- Streak calculation service: determines current streak based on meal logging history
- Database queries: efficient aggregation queries over `MealEntry` and effective values (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#indexing-considerations))
- Timezone handling: consistent date boundaries using UTC + user timezone (see [`003-plan-data-model-and-migrations.md`](./003-plan-data-model-and-migrations.md#sqlite-first-postgres-ready-conventions))

**Frontend:**
- Trends page: route `/trends` with weekly view (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#information-architecture))
- Components:
  - `MacroSplitChart` - Recharts visualization of macro percentages (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#component-plan-shadcn-style))
  - `WeeklyTrendsChart` - line/bar chart showing daily values and averages
  - `StreakDisplay` - prominent streak counter with visual indicator
  - `WeekNavigator` - week picker/calendar for navigation
- Data fetching: React Query for trends and streak data
- Chart library: Recharts for visualization (see [`006-plan-frontend-ui.md`](./006-plan-frontend-ui.md#constraints-and-decisions))

## Milestones table

| Milestone | User-visible outcome | Backend deliverables | Frontend deliverables | Notes |
| --- | --- | --- | --- | --- |
| 0 | Goals + text meal logging updates totals | Profile/goal APIs; meal CRUD; USDA integration | Onboarding; journal; add meal | No photos/agent yet |
| 1 | Photo upload creates meal and estimate arrives | Upload storage; estimation job; estimate payload | Capture flow; meal status; detail page | Must degrade gracefully |
| 2 | Edits change totals and preserve history | Revisions + provenance; effective totals | Edit UI; revert action; diff display | Trust/retention driver |
| 3 | Weekly trends + streak | Aggregations; streak logic | Trends page + charts; streak UI | Strict midnight boundary |

## Architecture view (milestone 1+)

```mermaid
flowchart TD
  ui[ReactUI_src_ui] --> api[FastAPI_src_app]
  api --> db[(PostgreSQL_DB)]
  api --> uploads[(Uploads_FS)]
  api --> agent[EstimatorAgent]
  agent --> llm[LLMProvider_Gemini_or_Ollama]
  agent --> usda[USDA_FDC_API]
```

## Acceptance criteria (MVP definition)

- **Onboarding**: user can save an active goal plan and see targets on the journal.
- **Log meal**: user can create a meal entry (photo+text) in under ~15 seconds.
- **Estimate-first UX**: meal is created even if estimation fails (shows `needs-estimate`).
- **Transparency**: estimate shows a confidence tier and an explanation of assumptions.
- **Edits**: user can edit components/portions and see totals change, with provenance preserved.
- **Trends**: weekly averages and macro split are legible and match computed totals.

## Open questions

- Should a `needs-estimate` meal count toward streaks (you chose strict midnight boundary, but not the count rule)?
- Do you want multiple goal plans stored historically, or only a single active plan with overwrite?
