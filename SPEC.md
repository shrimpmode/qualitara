# Partner Onboarding System - Specification

## Overview
Self-service partner onboarding wizard allowing partners to connect external Provider accounts, validate the integration, and go live autonomously.

**Time Budget:** 4-6 hours
**Stack:** Python/Django + React/TypeScript + PostgreSQL

---

## Core Requirements

### Functional Requirements

**Three-Step Wizard Flow:**
1. **Details** - Partner enters company name + Provider credentials (accountId, apiKey)
2. **Validate Integration** - System validates credentials with Provider and retrieves available items
3. **Review & Go Live** - Partner reviews retrieved data and submits to activate their account

**Resume Capability:**
- Partner can leave at any point and return later
- Page reload restores progress to the correct step with data intact
- Session state persists across server restarts

**Integration Validation:**
- Backend calls Provider API to validate credentials
- Returns live status to frontend
- Handles four Provider response types: valid, partial, invalid, unavailable
- Retryable without corrupting state

**Go-Live Transition:**
- Marks onboarding session as complete
- Sets partner account to "live" status
- Must be consistent (no partial commits on failure)

---

## System Architecture

### Backend API (Django REST Framework)

**Endpoints:**
- `POST /api/sessions/` - Create new onboarding session
- `GET /api/sessions/{id}/` - Retrieve session state (for resume)
- `POST /api/sessions/{id}/transitions/` - Create a transition (strategy pattern)
- `GET /api/sessions/{id}/transitions/` - List transition history (audit trail)

**Transitions as a Resource:**

Transitions are first-class entities stored as an audit log. Creating a transition triggers the state change via strategy pattern.

```
Request: POST /api/sessions/{id}/transitions/
Body: { "action": "<action_type>", "payload": { ... } }

Response: {
  "id": "transition-uuid",
  "action": "validate",
  "previousState": { "step": 2, "validationStatus": "pending" },
  "newState": { "step": 2, "validationStatus": "valid" },
  "timestamp": "2024-01-15T10:30:00Z",
  "session": { ... current session state ... }
}
```

| Action | Payload | Valid From State | Transitions To |
|--------|---------|------------------|----------------|
| `submit_details` | `{ companyName, accountId, apiKey }` | step 1 | step 2 |
| `validate` | none | step 2 | step 2 (updates validationStatus) |
| `go_live` | none | step 3 (if validation valid/partial) | live |

**Transition Validation (Guard Conditions):**
1. Load current session state
2. Check if `action` is allowed from current state
3. If invalid → return 400 with clear error (no transition record created)
4. If valid → execute strategy handler, persist transition, update session
5. Return transition record with updated session state

**Guard Conditions:**
- `submit_details`: Only allowed when currentStep = 1
- `validate`: Only allowed when currentStep = 2
- `go_live`: Only allowed when currentStep = 3 AND validationStatus in (valid, partial)

**Idempotency:**
- Client can send optional `idempotencyKey` in request
- Duplicate key → return existing transition (no new record)
- `validate` retries create new transition records (audit trail of attempts)
- `go_live` on already-live session → return 400 (invalid transition)

**Data Models:**

*OnboardingSession:*
- Session identifier (UUID)
- Current step (1, 2, or 3)
- Company name
- Provider credentials (accountId, apiKey)
- Validation status (pending, valid, partial, invalid, unavailable)
- Validation results (items, warnings, error reasons)
- Live status flag
- Timestamps

*Transition:*
- Transition identifier (UUID)
- Session reference (FK → OnboardingSession)
- Action type (submit_details, validate, go_live)
- Payload (JSON - action-specific data)
- Previous state snapshot (JSON)
- New state snapshot (JSON)
- Idempotency key (optional, unique)
- Timestamp

**State Machine:**
```
┌─────────────────────────────────────────────────────────┐
│                    OnboardingSession                    │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  [Created]                                              │
│      │                                                  │
│      │ submit_details                                   │
│      ▼                                                  │
│  [Step 1] ──────────────────────────────────────────┐   │
│      │                                              │   │
│      │ submit_details (with data)                   │   │
│      ▼                                              │   │
│  [Step 2] ◄─────────────────────────────────────────┤   │
│      │         ▲                                    │   │
│      │         │ validate (retry)                   │   │
│      │         │                                    │   │
│      │ validate ──► [pending] → [valid|partial|     │   │
│      │                           invalid|unavail]   │   │
│      │                                              │   │
│      │ (if valid/partial)                           │   │
│      ▼                                              │   │
│  [Step 3]                                           │   │
│      │                                              │   │
│      │ go_live (atomic)                             │   │
│      ▼                                              │   │
│  [Live] ════════════════════════════════════════════┘   │
│                                                         │
└─────────────────────────────────────────────────────────┘

Resume: GET /api/sessions/{id}/ returns current state at any point
```

### Frontend (React + TypeScript)

**Components:**
- Onboarding wizard container
- Progress indicator (shows current step)
- Step 1: Details form
- Step 2: Validation status display with retry capability
- Step 3: Review screen with go-live confirmation

**State Management:**
- React Context API for onboarding state
- LocalStorage for session persistence on reload
- Custom hooks for API communication

**Resume Logic:**
- On mount, check for existing sessionId
- Fetch session state from backend if found
- Render appropriate step with restored data

### Database (PostgreSQL)

**Schema:**
- OnboardingSession table with fields matching data model
- Django ORM migrations for schema versioning
- Indexes on frequently queried fields

---

## Provider Integration

### Mock Provider Contract

**Endpoint:** `POST /provider/validate`
**Request:** `{ "accountId": "...", "apiKey": "..." }`

**Response Scenarios:**

| Response | Meaning | System Behavior |
|----------|---------|-----------------|
| `200 { "status": "valid", "items": [...] }` | Valid credentials | Mark integration valid, persist items, allow advance |
| `200 { "status": "partial", "items": [...], "warnings": [...] }` | Partial success | Surface warnings, let partner decide to proceed |
| `200 { "status": "invalid", "reason": "..." }` | Invalid credentials | Mark invalid, show reason, allow re-entry |
| `503` / timeout | Provider unavailable | Treat as transient, allow retry, preserve state |

**Implementation:**
- In-process mock using special test credentials
- Each credential combination triggers specific response type
- Documented test cases for verification

---

## Key Design Principles

### Idempotency
- Resubmitting the same step multiple times produces same result
- No duplicate sessions or corrupted state from retries
- Validation can be safely retried without side effects
- Go-live is safe to call multiple times (no-op if already live)

### Consistency
- Go-live transition is atomic (all-or-nothing)
- No partial state if operation fails midway
- Database transactions ensure data integrity

### Type Safety
- TypeScript on frontend (strict mode)
- Python type hints on backend
- Shared type definitions for API contract
- Runtime validation at boundaries

### Resilience
- Graceful handling of Provider failures
- Clear error messages to user
- Retry mechanisms for transient failures
- No data loss on network issues

---

## Testing Approach

### Backend Tests
- State machine correctness (step transitions)
- Idempotency verification (duplicate submissions)
- Provider integration failure modes (all four scenarios)
- Go-live consistency (transaction rollback on failure)

### Frontend Tests
- Resume flow (session restoration on reload)
- Validation retry mechanism
- Step navigation
- Error state handling

**Tool Selection:**
- Backend: pytest with Django test client
- Frontend: Vitest with React Testing Library

**Coverage Focus:**
- Business logic and state management
- Critical paths (resume, validation, go-live)
- Not coverage farming

---

## Explicitly Out of Scope

**Security & Auth:**
- No authentication/login (single trusted partner)
- No authorization checks
- Credential encryption (placeholder only)

**Infrastructure:**
- No Docker multi-stage builds or production images
- No CI/CD pipelines
- No production deployment configs

**In Scope:**
- Docker Compose for local development (PostgreSQL + backend)

**Features:**
- No multi-partner support
- No admin dashboard
- No email notifications
- No audit logging beyond basic timestamps

**Polish:**
- Minimal styling (function over form)
- No accessibility features
- No internationalization
- No animations

---

## Deferred Features (With More Time)

**Next Phase (4-6 hours):**
- OpenAPI spec with TypeScript codegen
- Enhanced error boundaries
- Field-level validation
- Exponential backoff for retries

**Future Sprints:**
- Multi-tenant authentication
- Admin dashboard for managing partners
- Real provider integrations
- Webhook notifications
- Complete audit trail
- Production-ready credential encryption

---

## Key Design Decisions

**Transitions as Nested Resource:**
- `POST /api/sessions/{id}/transitions/` - transitions are stored entities
- Strategy pattern dispatches to appropriate handler based on `action`
- Guard conditions validated before execution
- Each transition persisted with previous/new state snapshots
- Benefits: audit trail for free, idempotency via keys, debugging history
- Trade-off: more storage, two tables instead of one, but worth it for traceability

**Django vs Node.js:**
- Chose Django/DRF despite Node.js preference
- Stronger in Python, can demonstrate better work
- Specification explicitly allows using strongest stack

**Context API vs Redux:**
- Simple Context API sufficient for single-flow scope
- Reduces complexity and setup time
- Trade-off: wouldn't scale to large app

**In-Process Mock vs Separate Server:**
- In-process fake for Provider simulation
- Faster development and testing
- Trade-off: less realistic but meets requirements

**Manual Types vs Codegen:**
- Hand-written TypeScript types for API contract
- Faster for time-constrained scope
- Trade-off: can drift, requires discipline

**Pragmatic Security:**
- Acknowledge credential storage as placeholder
- Focus evaluation time on core requirements
- Document what production would need
