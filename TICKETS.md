# Implementation Tickets - Vertical Slice Approach

## Priority Legend
- **P0**: Core infrastructure, blocking everything
- **P1**: Minimum viable vertical slice (must complete)
- **P2**: Full feature completion
- **P3**: Polish and nice-to-haves

---

## Phase 1: Infrastructure (P0)

### TICKET-001: Docker Compose Setup
**Goal:** Local dev environment with PostgreSQL

**Tasks:**
- [ ] Create `docker-compose.yml` with PostgreSQL service
- [ ] Configure volume for data persistence
- [ ] Add healthcheck for DB readiness
- [ ] Document connection settings

**Acceptance:**
- `docker-compose up -d` starts PostgreSQL
- Database accessible at `localhost:5432`

---

### TICKET-002: Django Project Scaffold
**Goal:** Backend project structure with DRF

**Tasks:**
- [ ] Initialize Django project (`qualitara_backend`)
- [ ] Create `onboarding` app
- [ ] Configure DRF settings
- [ ] Configure PostgreSQL connection (from env vars)
- [ ] Create `requirements.txt` with dependencies
- [ ] Add type hints configuration (mypy or pyright)

**Dependencies:** TICKET-001

**Acceptance:**
- `python manage.py runserver` starts without errors
- `/api/` returns DRF browsable API

---

### TICKET-003: Data Models & Migrations
**Goal:** OnboardingSession and Transition models

**Tasks:**
- [ ] Create `OnboardingSession` model:
  - `id` (UUID, primary key)
  - `current_step` (integer: 1, 2, 3)
  - `company_name` (string, nullable)
  - `account_id` (string, nullable)
  - `api_key` (string, nullable)
  - `validation_status` (enum: pending, valid, partial, invalid, unavailable)
  - `validation_items` (JSON, nullable)
  - `validation_warnings` (JSON, nullable)
  - `validation_error` (string, nullable)
  - `is_live` (boolean, default false)
  - `created_at`, `updated_at` (timestamps)

- [ ] Create `Transition` model:
  - `id` (UUID, primary key)
  - `session` (FK → OnboardingSession)
  - `action` (string: submit_details, validate, go_live)
  - `payload` (JSON, nullable)
  - `previous_state` (JSON)
  - `new_state` (JSON)
  - `idempotency_key` (string, unique, nullable)
  - `created_at` (timestamp)

- [ ] Generate and apply migrations

**Dependencies:** TICKET-002

**Acceptance:**
- Migrations run successfully
- Models visible in Django admin

---

### TICKET-004: React Project Scaffold
**Goal:** Frontend project structure with TypeScript

**Tasks:**
- [ ] Initialize Vite + React + TypeScript project (`frontend/`)
- [ ] Configure strict TypeScript
- [ ] Set up project structure:
  ```
  src/
    components/
    contexts/
    hooks/
    types/
    api/
  ```
- [ ] Add axios or fetch wrapper for API calls
- [ ] Configure proxy to backend (dev server)

**Acceptance:**
- `npm run dev` starts frontend
- TypeScript strict mode enabled
- Can make API calls to backend

---

## Phase 2: Vertical Slice - Step 1 Complete (P1)

### TICKET-005: Session Create Endpoint
**Goal:** `POST /api/sessions/` creates new session

**Tasks:**
- [ ] Create SessionSerializer
- [ ] Create SessionViewSet with create action
- [ ] Return session with initial state (step 1, no data)
- [ ] Wire up URL routing

**Dependencies:** TICKET-003

**Acceptance:**
- POST returns 201 with session UUID
- Session persisted in database
- `current_step` = 1, `is_live` = false

---

### TICKET-006: Session Retrieve Endpoint
**Goal:** `GET /api/sessions/{id}/` returns current state

**Tasks:**
- [ ] Add retrieve action to SessionViewSet
- [ ] Serialize full session state
- [ ] Handle 404 for unknown sessions

**Dependencies:** TICKET-005

**Acceptance:**
- GET returns full session state
- 404 for non-existent session

---

### TICKET-007: Transition Endpoint - Framework
**Goal:** `POST /api/sessions/{id}/transitions/` with strategy dispatch

**Tasks:**
- [ ] Create TransitionSerializer
- [ ] Create TransitionViewSet as nested resource
- [ ] Implement guard condition checker (validate action allowed from current state)
- [ ] Implement strategy dispatcher (routes to action handler)
- [ ] Return transition record with updated session
- [ ] Handle idempotency key (return existing if duplicate)

**Dependencies:** TICKET-006

**Acceptance:**
- POST with invalid action returns 400 with clear error
- Framework ready for action handlers

---

### TICKET-008: submit_details Action Handler
**Goal:** Handle step 1 → step 2 transition

**Tasks:**
- [ ] Validate payload: `{ companyName, accountId, apiKey }`
- [ ] Guard: only allowed when `current_step` = 1
- [ ] Update session with details, set `current_step` = 2
- [ ] Create transition record with state snapshots
- [ ] Return transition with updated session

**Dependencies:** TICKET-007

**Acceptance:**
- Valid submission advances to step 2
- Invalid from step 2/3 returns 400
- Transition record persisted

---

### TICKET-009: Frontend - TypeScript Types
**Goal:** Shared type definitions for API contract

**Tasks:**
- [ ] Define `OnboardingSession` type
- [ ] Define `Transition` type
- [ ] Define action payloads (`SubmitDetailsPayload`, etc.)
- [ ] Define API response types
- [ ] Define validation status enum

**Dependencies:** TICKET-004

**Acceptance:**
- Types match backend contract
- No `any` types in API layer

---

### TICKET-010: Frontend - Onboarding Context
**Goal:** React Context for session state management

**Tasks:**
- [ ] Create OnboardingContext with:
  - `session` state
  - `createSession()` action
  - `loadSession(id)` action
  - `submitTransition(action, payload)` action
- [ ] Implement LocalStorage persistence for sessionId
- [ ] On mount: check for existing sessionId, load if found

**Dependencies:** TICKET-009

**Acceptance:**
- Context provides session state to components
- sessionId persisted in LocalStorage

---

### TICKET-011: Frontend - Wizard Container
**Goal:** Main wizard component with step routing

**Tasks:**
- [ ] Create WizardContainer component
- [ ] Create ProgressIndicator (shows steps 1/2/3)
- [ ] Route to correct step component based on `session.current_step`
- [ ] Handle loading state (fetching session)
- [ ] Handle error states

**Dependencies:** TICKET-010

**Acceptance:**
- Displays current step based on session state
- Shows progress indicator

---

### TICKET-012: Frontend - Step 1 (Details Form)
**Goal:** Company name and credentials form

**Tasks:**
- [ ] Create DetailsForm component
- [ ] Form fields: companyName, accountId, apiKey
- [ ] Form validation (required fields)
- [ ] Submit button calls `submitTransition('submit_details', payload)`
- [ ] Handle loading/error states
- [ ] Pre-fill if returning to step 1 (edge case)

**Dependencies:** TICKET-011

**Acceptance:**
- Form submits and advances to step 2
- Validation errors displayed
- Loading state while submitting

---

## Phase 3: Vertical Slice - Step 2 Complete (P1)

### TICKET-013: Mock Provider Implementation
**Goal:** In-process fake provider with test credentials

**Tasks:**
- [ ] Create `provider/` module in Django app
- [ ] Implement `validate_credentials(account_id, api_key)` function
- [ ] Map test credentials to responses:
  ```
  valid-123 / key-valid     → status: valid, items: [...]
  partial-456 / key-partial → status: partial, items: [...], warnings: [...]
  invalid-789 / key-invalid → status: invalid, reason: "Invalid credentials"
  unavail-000 / key-unavail → raise ProviderUnavailable (simulates 503)
  ```
- [ ] Define response types

**Dependencies:** TICKET-003

**Acceptance:**
- Each credential combo returns expected response
- Documented in code comments

---

### TICKET-014: validate Action Handler
**Goal:** Handle validation trigger in step 2

**Tasks:**
- [ ] Guard: only allowed when `current_step` = 2
- [ ] Call mock provider with stored credentials
- [ ] Update session: `validation_status`, `validation_items`, `validation_warnings`, `validation_error`
- [ ] On valid/partial: set `current_step` = 3
- [ ] On invalid/unavailable: stay on step 2
- [ ] Create transition record
- [ ] Handle provider exception (unavailable case)

**Dependencies:** TICKET-008, TICKET-013

**Acceptance:**
- Valid credentials → step 3
- Invalid credentials → stays step 2, shows reason
- Unavailable → stays step 2, retryable
- All cases create transition record

---

### TICKET-015: Frontend - Step 2 (Validation)
**Goal:** Validation status display with retry

**Tasks:**
- [ ] Create ValidationStep component
- [ ] Display current validation status
- [ ] "Validate" button triggers `submitTransition('validate', {})`
- [ ] Show items on success
- [ ] Show warnings on partial (with proceed option)
- [ ] Show error on invalid (suggest going back to fix)
- [ ] Show retry button on unavailable
- [ ] Handle loading state during validation

**Dependencies:** TICKET-012

**Acceptance:**
- All four states visually distinct
- Retry works for unavailable
- Proceeds to step 3 on valid/partial

---

## Phase 4: Vertical Slice - Step 3 Complete (P1)

### TICKET-016: go_live Action Handler
**Goal:** Handle go-live transition

**Tasks:**
- [ ] Guard: only allowed when `current_step` = 3 AND `validation_status` in (valid, partial)
- [ ] Guard: not allowed if already `is_live` = true (return 400)
- [ ] Atomic transaction: set `is_live` = true
- [ ] Create transition record
- [ ] Return success

**Dependencies:** TICKET-014

**Acceptance:**
- Valid go-live sets `is_live` = true
- Cannot go live twice (400 error)
- Cannot go live without validation
- Transaction is atomic

---

### TICKET-017: Frontend - Step 3 (Review & Go Live)
**Goal:** Review screen with confirmation

**Tasks:**
- [ ] Create ReviewStep component
- [ ] Display summary: company name, validation results, items
- [ ] Display warnings if partial validation
- [ ] "Go Live" button triggers `submitTransition('go_live', {})`
- [ ] Handle loading state
- [ ] Show success state when live

**Dependencies:** TICKET-015

**Acceptance:**
- Shows all collected data
- Go Live button works
- Success state after going live

---

## Phase 5: Resume & Idempotency (P1)

### TICKET-018: Resume Flow - Backend
**Goal:** Session state fully supports resume

**Tasks:**
- [ ] Verify GET `/api/sessions/{id}/` returns all data needed for resume
- [ ] Include validation items/warnings in response
- [ ] Test: restart server, session still loads

**Dependencies:** TICKET-016

**Acceptance:**
- Full session state retrievable after server restart
- All fields populated correctly

---

### TICKET-019: Resume Flow - Frontend
**Goal:** Page reload resumes correctly

**Tasks:**
- [ ] On app mount: read sessionId from LocalStorage
- [ ] If found: fetch session, render correct step
- [ ] If not found: create new session
- [ ] Handle stale/invalid sessionId (clear and create new)
- [ ] Test: reload at each step, verify state restored

**Dependencies:** TICKET-017

**Acceptance:**
- Reload at step 1 → shows step 1 with any entered data
- Reload at step 2 → shows step 2 with validation status
- Reload at step 3 → shows step 3 with review data
- Reload when live → shows completion state

---

### TICKET-020: Idempotency Testing
**Goal:** Verify idempotent behavior

**Tasks:**
- [ ] Test: submit_details twice with same data → no error, same result
- [ ] Test: validate twice → creates new transition records (audit trail)
- [ ] Test: go_live twice → second returns 400
- [ ] Test: idempotency key handling in transitions

**Dependencies:** TICKET-019

**Acceptance:**
- No state corruption on retries
- Appropriate error responses for invalid operations

---

## Phase 6: Testing (P2)

### TICKET-021: Backend Unit Tests
**Goal:** Test state machine and handlers

**Tasks:**
- [ ] Test session creation
- [ ] Test submit_details: valid, already on step 2
- [ ] Test validate: all four provider responses
- [ ] Test go_live: valid, already live, invalid state
- [ ] Test idempotency key behavior
- [ ] Test guard conditions

**Dependencies:** TICKET-020

**Acceptance:**
- All tests pass
- Coverage on critical paths

---

### TICKET-022: Backend Integration Tests
**Goal:** Full flow tests

**Tasks:**
- [ ] Test complete flow: create → details → validate (valid) → go_live
- [ ] Test partial flow: validate with warnings → go_live
- [ ] Test failure recovery: invalid credentials → retry with valid
- [ ] Test unavailable → retry

**Dependencies:** TICKET-021

**Acceptance:**
- All flows work end-to-end
- Database state correct after each flow

---

### TICKET-023: Frontend Tests
**Goal:** Component and integration tests

**Tasks:**
- [ ] Set up Vitest + React Testing Library
- [ ] Test DetailsForm submission
- [ ] Test ValidationStep states
- [ ] Test ReviewStep go-live
- [ ] Test resume flow (mock API)

**Dependencies:** TICKET-022

**Acceptance:**
- Tests run with `npm test`
- Key user flows tested

---

## Phase 7: Documentation (P2)

### TICKET-024: README.md
**Goal:** Complete documentation per checklist

**Tasks:**
- [ ] How to run locally (Docker, backend, frontend)
- [ ] Environment variables
- [ ] Test credentials documentation
- [ ] Design decisions and trade-offs
- [ ] What was deferred
- [ ] What I'd do with another day

**Dependencies:** TICKET-023

**Acceptance:**
- New developer can run project from README alone
- All checklist items covered

---

### TICKET-025: AI_LOG.md
**Goal:** Document AI interactions

**Tasks:**
- [ ] Compile interaction history
- [ ] Note accepted suggestions
- [ ] Note rejected suggestions
- [ ] Note corrections/redirections
- [ ] Add reflection section

**Dependencies:** All implementation complete

**Acceptance:**
- Honest, detailed log
- Specific examples of AI oversight

---

## Phase 8: Polish (P3)

### TICKET-026: Transitions List Endpoint
**Goal:** `GET /api/sessions/{id}/transitions/` for audit trail

**Tasks:**
- [ ] Add list action to TransitionViewSet
- [ ] Order by created_at
- [ ] Useful for debugging

**Dependencies:** TICKET-007

**Acceptance:**
- Returns all transitions for session

---

### TICKET-027: Error Boundaries
**Goal:** Graceful error handling in frontend

**Tasks:**
- [ ] Add React Error Boundary
- [ ] Handle API errors gracefully
- [ ] Retry mechanisms for failed requests

**Dependencies:** TICKET-019

**Acceptance:**
- Errors don't crash the app
- User sees helpful error messages

---

## Dependency Graph

```
P0 Infrastructure:
TICKET-001 (Docker)
    → TICKET-002 (Django)
        → TICKET-003 (Models)
TICKET-004 (React) [parallel]

P1 Vertical Slice:
TICKET-003 → TICKET-005 (Create) → TICKET-006 (Retrieve) → TICKET-007 (Transitions)
TICKET-007 → TICKET-008 (submit_details) → TICKET-014 (validate) → TICKET-016 (go_live)
TICKET-003 → TICKET-013 (Mock Provider) → TICKET-014

TICKET-004 → TICKET-009 (Types) → TICKET-010 (Context) → TICKET-011 (Wizard)
TICKET-011 → TICKET-012 (Step 1) → TICKET-015 (Step 2) → TICKET-017 (Step 3)
TICKET-017 → TICKET-019 (Resume FE)

P2 Testing & Docs:
TICKET-020 → TICKET-021 → TICKET-022 → TICKET-023 → TICKET-024 → TICKET-025
```

---

## Time Estimates (Rough)

| Phase | Tickets | Estimated Time |
|-------|---------|----------------|
| P0 Infrastructure | 001-004 | 45-60 min |
| P1 Vertical Slice | 005-020 | 2.5-3 hours |
| P2 Testing | 021-023 | 45-60 min |
| P2 Documentation | 024-025 | 30-45 min |
| P3 Polish | 026-027 | 15-30 min |

**Total: ~5-6 hours**

---

## Recommended Order of Implementation

1. **Parallel Start:**
   - Backend: TICKET-001 → 002 → 003
   - Frontend: TICKET-004 (can start while backend setup)

2. **Backend First Pass:**
   - TICKET-005 → 006 → 007 → 008 → 013 → 014 → 016

3. **Frontend Integration:**
   - TICKET-009 → 010 → 011 → 012 → 015 → 017

4. **Resume & Test:**
   - TICKET-018 → 019 → 020

5. **Testing & Docs:**
   - TICKET-021 → 022 → 023 → 024 → 025

6. **If Time Permits:**
   - TICKET-026 → 027
