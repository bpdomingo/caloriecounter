# <Technical Doc Title>

## Metadata

| Field | Value |
| --- | --- |
| **Owner** | <name> |
| **Status** | Draft \| InReview \| Approved |
| **LastUpdated** | YYYY-MM-DD |

<!-- mdformat-toc -->

## Overview

Write 1–2 paragraphs describing the technical topic and intended readers.

## Goals and non-goals

- **Goals**:
  - <bullets>
- **Non-goals**:
  - <bullets>

## Architecture

Include a Mermaid diagram when helpful.

```mermaid
flowchart TD
  user[User] --> web[WebUI]
  web --> api[API]
  api --> db[(DB)]
```

## Interfaces

Use tables for contracts.

| Interface | Purpose | Owner | Notes |
| --- | --- | --- | --- |
| <name> | <purpose> | <team/person> | <notes> |

## Data model (if applicable)

Describe key entities and their relationships. Add a Mermaid ER diagram when useful.

## Operational considerations

Discuss local dev, deployment assumptions, observability, and failure modes.

## Security and privacy

Document storage locations, sensitive fields, and mitigation strategies.

## Open questions

- <question>

