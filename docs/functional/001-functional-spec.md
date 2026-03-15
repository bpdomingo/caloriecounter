# Calorie Counter (Photo → Calories + Macros) — Functional Specification

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | Brian |
| **Status** | Pending |
| **LastUpdated** | 2026-02-24 |

<!-- mdformat-toc -->

## 1) Executive Summary

This document defines the **functional scope**, **primary user journeys**, and a **decision log** for a calorie-counter product focused on **weight loss** and **fitness / muscle gain**. The MVP proves the core loop: **capture meal → estimate calories/macros → log → compare vs targets → trend over time**, with a deliberate bias toward **low-friction defaults** and **user editability** after the fact.

The product will use:

- A **nutrition data source** (free-access) to map foods/ingredients → calories + macronutrients.
- An **AI-assisted estimation layer** to infer foods, portioning, and macro totals from photo + short text.

## 2) Product Goals, Non-Goals, and Success Criteria

### 2.1 Goals

- **Fast logging**: a user can log a meal in under ~15 seconds with **photo + quick text**.
- **Useful estimates**: calories + macro split are “good enough” for goal tracking, with **transparent confidence** and **edit later** workflow.
- **Adherence mechanics**: streaks and reminders drive habit formation.
- **Trends**: daily totals and weekly averages are highly legible and goal-oriented.

### 2.2 Non-Goals (MVP)

- Clinical-grade nutrition accuracy.
- Full recipe reconstruction or micronutrient completeness (vitamins/minerals).
- Automated restaurant-level dish identification with guaranteed correctness.
- Full workout programming (sets/reps/weights) and coaching.
- Mandatory “clarifying questions” prior to logging (user prefers estimate-first).

### 2.3 Success Criteria (MVP)

- **Activation**: user completes profile + logs first meal.
- **Retention proxy**: logging streak continues for (N) days (e.g., 7-day streak).
- **Behavioral utility**: user reviews daily macro split and adjusts behavior (measured via edits, goal checks, or “met protein goal” rate).
- **Estimation trust**: low abandonment after seeing estimate; edits exist but do not dominate (i.e., edits are correction, not wholesale rebuild).

## 3) Primary Personas and Use Context

- **Primary user**: individual optimizing for weight loss + muscle gain; wants protein/macro adherence and trend visibility.
- **Context**: mixed meals across home-cooked, restaurant, packaged, and “bowl/salad” compositions; willingness to accept defaults and edit later.

## 4) Core User Journeys (E2E)

### 4.1 Onboarding → Goal Setup

**User outcome**: establish calorie + macro targets with both recommendation and manual override.

- Inputs: age, sex, height, weight, activity level.
- Outputs:
  - Recommended maintenance and deficit/surplus options.
  - Recommended macro targets (notably protein target for muscle gain).
  - User can override all targets and save “active plan”.

**Decision point**: recommendation approach (see §10.3).

### 4.2 Log Meal (Primary Loop)

**User action**: take a photo + enter a short description (e.g., “chicken salad with ranch”).
**System behavior**:

- Produces a meal entry with:
  - Estimated **calories**
  - Estimated **protein/fat/carbs**
  - An **explanation** (“what the model thinks it saw”) in human-readable form
  - A **confidence score** (or tier: high/medium/low)
  - A default **serving/portion assumption**
- Saves entry to today’s journal immediately (no gating questions).

**User outcome**: sees today’s totals updated against targets.

### 4.3 Edit Meal (Correction / Trust Builder)

**User action**: opens a logged meal and edits.
Editing capabilities (MVP):

- Adjust portion (e.g., 0.5×, 1×, 1.5×, custom grams/servings as available).
- Swap food matches (e.g., “chicken thigh” vs “chicken breast”).
- Add/remove components (e.g., “ranch dressing”).
- Override final calories/macros directly (with optional note).

**System behavior**:

- Recomputes totals and preserves provenance:
  - **Original estimate**
  - **User-corrected version**
  - Audit metadata (timestamp, changed fields)

### 4.4 Daily Journal

**User outcome**: one place to see food + workouts for the day and how that maps to goals.

- Timeline of meal entries (photo thumbnail, title, time, calories, macros).
- Simple workout entries (type + duration).
- Daily totals:
  - Calories consumed vs daily target (progress bar / remaining)
  - Protein/fat/carb grams vs targets and macro split (%)
  - Optional: net calories concept if workouts are used as “calories out” (see decision log)

### 4.5 Trends (Weekly Focus)

**User outcome**: interpret progress at a glance and take action.

- Weekly average calories and macro grams.
- Macro split trend (per day and weekly aggregate).
- Streak visibility (days logged consecutively).
- “Goal adherence” summaries (e.g., “hit protein target 5/7 days”).

## 5) Functional Requirements by Capability

### 5.1 Meal Capture

- Accept an image and short text descriptor.
- Allow optional metadata: time, meal label (breakfast/lunch/dinner/snack).
- Ensure the entry is created even if estimation fails (fallback: “needs estimate” status).

### 5.2 Food Understanding & Estimation (Photo + Text → Nutrition)

The estimator produces:

- **Itemization**: component list (e.g., “chicken breast”, “mixed greens”, “ranch dressing”).
- **Portion assumptions**: serving count/grams where feasible; otherwise “default serving”.
- **Nutrition totals**: calories and macros for each component + overall.
- **Confidence**: tiered confidence and/or numeric score.
- **Rationale/explanation**: concise, user-facing explanation (“assumed 2 tbsp ranch”, “used grilled chicken breast”).

Key behavioral requirements:

- **Estimate-first**: do not block logging with questions.

- **Editable**: all estimator assumptions should be user-editable post hoc.

- **Provenance**: preserve original estimate, revisions, and the “why” behind changes.

- **Breakdown visibility**: the meal detail UI must present a component-by-component breakdown (what was interpreted and what nutrition was applied) so users can see and correct estimation assumptions. See plan [006](../plan/006-plan-frontend-ui.md) user story US-006-B.

### 5.3 Nutrition Lookup & Aggregation

- Use free-access food nutrition data to compute calories/macros.
- Normalize servings:
  - Convert between common units (grams, oz, cups, tbsp) where possible.
  - Prefer gram-based computation when data supports it.
- Handle food types:
  - **Packaged foods**: treat as a named product (and optionally support label scanning later).
  - **Restaurant meals**: treat as composite guess unless brand/menu data is explicitly supported.
  - **Homemade meals**: treat as ingredient-level estimate.

### 5.4 Editing & Reconciliation

- Meal editing supports:
  - Scaling portion up/down
  - Substituting components with alternates
  - Adding/removing components
  - Directly overriding totals (escape hatch)
- Edit UX should present:
  - “Estimated” vs “Edited” values
  - A “Revert to estimate” action
- System maintains:
  - Version history (at least last saved revision)
  - Reason metadata (optional note)

### 5.5 Targets & Recommendations

- Compute recommended calorie targets and macros from profile data.
- Allow user override and multiple goal modes:
  - Weight loss (deficit)
  - Maintenance
  - Muscle gain (surplus)
- Macro focus:
  - Protein target as a first-class goal
  - Carbs/fat ranges or targets

### 5.6 Workouts (MVP)

- Log workout as:
  - Type (run, lift, ride, etc.)
  - Duration
- Workouts appear in the daily journal and can be used for trend context.
- Integration import (e.g., Strava) is explicitly **post-MVP**.

### 5.7 Reminders, Streaks, and Adherence

- Streak definition: consecutive days with at least one meal logged (configurable definition).
- Reminder types:
  - Daily “log meals” reminder
  - Optional: evening “complete your day” reminder
- Streak reset logic and time zone handling must be explicit (see §10.8).

## 6) AI / LLM Responsibilities (Beyond Image Recognition)

The product uses AI not only to “see” food but to **turn ambiguous inputs into a structured, editable log entry**.

Primary LLM responsibilities:

- **Structured interpretation**: convert short text + any detected visual cues into components.
- **Normalization**: map “burger and fries” into likely component categories and plausible defaults.
- **Portion reasoning**: propose a reasonable starting portion and present it as an assumption.
- **Consistency checks**: detect and correct macro/calorie mismatch and unrealistic values.
- **Personalization** (optional phase): learn user priors (common meals, typical portions) to improve defaults.
- **Summarization**: generate weekly narrative insights (actionable, non-judgmental).

Guardrails:

- AI outputs must be **explainable** and **editable**.
- The system must degrade gracefully: if AI fails, user can still log and edit later.

## 7) Confidence & Transparency Model

Given inherent ambiguity in photos:

- Provide a confidence tier (High/Medium/Low) and show why in one line.
- Confidence should influence UI defaults:
  - Low confidence → more prominent “Edit” affordance
  - High confidence → lighter prompts

## 8) Data Objects (Conceptual, Stack-Agnostic)

This section defines the “shape” of the product data without prescribing implementation.

### 8.1 User Profile

- Demographics: age, sex
- Body metrics: height, weight (with history optional)
- Activity level
- Preferences: units, reminders, time zone

### 8.2 Goal Plan

- Mode: loss/maintain/gain
- Daily calorie target
- Daily macro targets (grams and/or percentages)
- Effective date range + active flag

### 8.3 Meal Entry

- Timestamp, meal label
- Image reference
- User text note
- Estimation payload:
  - components[] (name, matched food reference, portion, calories, macros)
  - totals (calories, protein, fat, carbs)
  - confidence + rationale
- User edits payload (same structure, plus delta/change log)
- Status: estimated / edited / needs-estimate

### 8.4 Workout Entry

- Timestamp, type, duration
- Optional: calories burned (not required for MVP; see §10.7)

### 8.5 Daily Summary (Derived)

- Total calories + macros consumed
- Progress vs targets
- Streak status

## 9) MVP Release Plan (Phased, Outcome-Driven)

### Phase 0 — Product Skeleton

- Profile + goal setup
- Daily journal scaffolding
- Manual meal logging (text-only) with nutrition lookup

### Phase 1 — Photo + Text Estimation (Core Differentiator)

- Photo upload + quick text
- Estimator produces components + calories/macros + confidence
- Edit flow with provenance
- Daily totals vs goals

### Phase 2 — Trends + Habit Mechanics

- Weekly averages and macro split trends
- Streaks + reminders
- Lightweight insights (rule-based first; LLM summaries later)

### Phase 3 — Enhancements (Post-MVP)

- Voice notes for meals
- Workout import (e.g., Strava)
- Improved portioning (object size cues, “plate model”, packaging label parsing)
- Personalization from history

## 10) Key Architectural / Product Decisions (Options + Pros/Cons)

This is the decision log to align product intent with implementation approach.

### 10.1 Estimation Strategy: Text-First vs Image-First

- **Option A: Text-first with photo as supporting signal (recommended MVP)**
  - **Pros**: faster path to usable accuracy; easier debugging; resilient to poor images; reduces “computer vision dependency”.
  - **Cons**: user text quality impacts outcomes; less magical.
- **Option B: Image-first with text as correction**
  - **Pros**: more “wow”; potentially less user input.
  - **Cons**: harder to reach consistent accuracy; high variance by lighting/angle; greater trust risk early.
- **Option C: Parallel interpretation (image + text independently, then reconcile)**
  - **Pros**: more robust than either alone; allows confidence-based arbitration.
  - **Cons**: more moving parts; more complex evaluation and debugging.

### 10.2 Portioning Model: Fixed Defaults vs Adaptive

- **Option A: Fixed default portion per component (recommended MVP)**
  - **Pros**: simple; predictable; easy edit model.
  - **Cons**: can be systematically wrong for some users; may reduce trust without personalization.
- **Option B: Adaptive defaults using user history**
  - **Pros**: improves over time; differentiated experience.
  - **Cons**: requires sufficient history; risk of reinforcing bad priors.
- **Option C: Ask clarifying questions**
  - **Pros**: higher accuracy per entry.
  - **Cons**: violates “estimate-first”; adds friction and churn risk.

### 10.3 Goal Recommendations: Strict Formula vs Guided Choice

- **Option A: Strict formula-based recommendation**
  - **Pros**: transparent; consistent; easy to explain.
  - **Cons**: may not fit edge cases; requires careful UX for expectations.
- **Option B: Guided choice with presets (cut/maintain/bulk)**
  - **Pros**: user agency; clearer intent; fewer “wrong by formula” complaints.
  - **Cons**: less scientific framing; requires good defaults and copy.

### 10.4 Nutrition Data Strategy: Canonical Source vs Multi-Source

- **Option A: Single canonical nutrition source (recommended MVP)**
  - **Pros**: consistent macros; fewer reconciliation issues; easier caching and matching.
  - **Cons**: coverage gaps (brand items, restaurant items).
- **Option B: Multi-source with fallback priority**
  - **Pros**: higher coverage.
  - **Cons**: inconsistent serving definitions; duplicate/contradictory entries; increases “why is this wrong” support load.

### 10.5 Matching Model: Ingredient-Level vs Dish-Level

- **Option A: Ingredient-level decomposition (recommended for mixed/home meals)**
  - **Pros**: more controllable; supports edits naturally; better for learning.
  - **Cons**: user sees “components” that may not match how they think about food.
- **Option B: Dish-level single item match (“burrito bowl”)**
  - **Pros**: very low friction; aligns with restaurant scenario.
  - **Cons**: harder to edit; high variance; opaque accuracy.

### 10.6 Editing UX: Component Editing vs Direct Override

- **Option A: Component-based editing with direct override escape hatch (recommended)**
  - **Pros**: supports gradual refinement; maintains explainability; prevents frustration.
  - **Cons**: extra UI complexity vs override-only.
- **Option B: Override-only**
  - **Pros**: simplest UI; fastest correction for advanced users.
  - **Cons**: forfeits explainability; reduces product learning loop; less differentiated.

### 10.7 Workouts: Context Only vs Calories-Out Accounting

- **Option A: Workouts as context only (recommended MVP)**
  - **Pros**: avoids controversial “earned calories” framing; reduces data dependency.
  - **Cons**: some users expect net calorie accounting.
- **Option B: Include calories burned and net calories**
  - **Pros**: more complete energy balance model.
  - **Cons**: calories burned estimates are noisy; can mislead for weight loss.

### 10.8 Streak Definition: Strict Day Boundary vs Flexible Window

- **Option A: Strict local-day boundary**
  - **Pros**: simple; predictable.
  - **Cons**: punishes late-night loggers; time zone travel edge cases.
- **Option B: Flexible “logging window” (e.g., 3am boundary)**
  - **Pros**: matches real behavior; reduces frustration.
  - **Cons**: needs explicit UX explanation; more edge case handling.

## 11) Risk Register (Product/Functional)

- **Estimation trust risk**: early wrong estimates can cause churn.
  - Mitigation: confidence + explanation, edit-first UX, provenance.
- **Portion ambiguity**: primary error driver.
  - Mitigation: simple portion controls; personalization later.
- **Data coverage gaps** (brands/restaurants).
  - Mitigation: fallback to ingredient decomposition; allow manual override.
- **User blame/fitness toxicity**: insights must avoid moralizing.
  - Mitigation: neutral tone; action-oriented suggestions.

## 12) Open Questions (If You Want to Tighten Scope)

- Do we treat “meal logged” as requiring an estimate, or does “needs-estimate” still count for streak?
- Do we support multiple concurrent goal plans (cut vs bulk cycles), or a single active plan?
- Do we support sharing/export (CSV) in MVP?
