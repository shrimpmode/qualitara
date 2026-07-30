# Qualitara - Onboarding Wizard

## Notes and Findings

1. The initial intention was to create skills that I usually would use as a workflow.

- Discovery: an interview with the user in order to have a mutual understanding about the project.
- Generate Specs: After the discovery step create a document listing all the Specs
- Specs to Phases and tickets: Given the Specs generate a phased implementation plan with tickets for each phase.
- implementation: Run a TDD loop for each Phase of implementation.

1. Claude did not follow the instruction of executing phases individually and needed to be stopped.
2. The Opus model consumed more tokens as expected and the session run out of tokens after two hours and a half.
3. After resuming the work on the AI logs part Claude hallucinated and reported prompts that I didn't use in the logs, so I had to ask it to specifically pull the logs of the previous session.
4. The decision of choosing Django as the BE stack was because I'm fresh out of a Django based project.

## What could have been done different

1. Create the skills in advance and not on the fly would have lead to a better result.
2. More refinement regarding library versions or software design by re running the discovery or specs phases.
3. Split the implementation phases in different isolated files to avoid extra work.
4. The Sonnet model could have been enough for some tasks.
5. Provide a instruction or reference a skill for creating branches and create PRs, because claude sometimes would just push the changes.
6. Designing a software development methodology with skills definitely leads to better results when using AI coding agents.

## Description

A three-step onboarding wizard that allows partners to connect their accounts, validate credentials, and go live with the Qualitara platform.

## Features

- **Three-step wizard flow**: Company details → Credential validation → Review and go-live
- **State machine architecture**: Explicit state transitions with guard conditions
- **Resume capability**: Reload at any step and continue where you left off
- **Mock provider integration**: Four test scenarios (valid, partial, invalid, unavailable)
- **Idempotent operations**: Safe retries without state corruption
- **Full audit trail**: All transitions logged with state snapshots
- **Type-safe**: TypeScript strict mode (frontend) + Python type hints (backend)

---

## How to Run Locally

### Prerequisites

- **Docker & Docker Compose** (for PostgreSQL)
- **Python 3.9+** (for backend)
- **Node.js 18+** (for frontend)

### 1. Start the Database

```bash
docker-compose up -d
```

This starts PostgreSQL on `localhost:5432` with:

- Database: `qualitara`
- User: `qualitara`
- Password: `qualitara_dev`

Verify it's ready:

```bash
docker-compose ps
```

### 2. Set Up and Run the Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env if needed (defaults work with docker-compose)

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start the backend server
python manage.py runserver
```

The backend API will be available at `http://localhost:8000/api/`

### 3. Set Up and Run the Frontend

In a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

### 4. Run Tests

**Backend tests:**

```bash
cd backend
source venv/bin/activate
pytest
```

**Frontend tests:**

```bash
cd frontend
npm test
```

---

## Test Credentials

The mock provider supports four different scenarios. Use these credentials to test each flow:

| Account ID      | API Key         | Result         | Description                                 |
| --------------- | --------------- | -------------- | ------------------------------------------- |
| `valid-123`     | `key-valid`     | ✅ Valid       | Returns 3 items, proceeds to step 3         |
| `partial-456`   | `key-partial`   | ⚠️ Partial     | Returns 1 item with 2 warnings, can proceed |
| `invalid-789`   | `key-invalid`   | ❌ Invalid     | Returns error, stays on step 2              |
| `unavail-000`   | `key-unavail`   | 🔄 Unavailable | Simulates 503 error, shows retry button     |
| Any other combo | Any other combo | ❌ Invalid     | Default invalid response                    |

**Example test flow:**

1. Enter company name: "Test Corp"
2. Enter account ID: `valid-123`
3. Enter API key: `key-valid`
4. Click "Continue" → Proceeds to Step 2
5. Click "Validate Credentials" → Successful validation, proceeds to Step 3
6. Review details and click "Go Live" → Completes onboarding

---

## Architecture Overview

### Backend (Django + DRF)

```
backend/
├── qualitara/           # Django project
│   └── settings.py      # Configuration
├── onboarding/          # Main app
│   ├── models.py        # OnboardingSession, Transition
│   ├── views.py         # SessionViewSet, TransitionViewSet
│   ├── serializers.py   # DRF serializers
│   ├── provider.py      # Mock provider logic
│   └── tests.py         # Integration tests
```

**Key endpoints:**

- `POST /api/sessions/` - Create new onboarding session
- `GET /api/sessions/{id}/` - Retrieve session state
- `POST /api/sessions/{id}/transitions/` - Submit state transition

### Frontend (React + TypeScript + Vite)

```
frontend/src/
├── components/
│   ├── WizardContainer.tsx    # Main wizard orchestrator
│   ├── ProgressIndicator.tsx  # Step indicator (1/2/3)
│   ├── DetailsForm.tsx        # Step 1: Company details
│   ├── ValidationStep.tsx     # Step 2: Credential validation
│   └── ReviewStep.tsx         # Step 3: Review and go-live
├── contexts/
│   └── OnboardingContext.tsx  # State management + API calls
├── types/
│   └── index.ts               # TypeScript type definitions
└── api/
    └── client.ts              # API client with error handling
```

### State Machine

The onboarding flow is modeled as an explicit state machine:

```
[Step 1: Details] --submit_details--> [Step 2: Validation]
                                            |
                                      validate
                                            |
                                            v
[Step 3: Review] <-------------------- [valid/partial]
      |
   go_live
      |
      v
   [Live]
```

**Guard conditions prevent invalid transitions:**

- `submit_details` only allowed from step 1
- `validate` only allowed from step 2
- `go_live` only allowed from step 3 with valid/partial status
- `go_live` returns 400 if already live (idempotency)

---

## Design Decisions & Trade-offs

### Stack Choice: Django/DRF over Node.js

**Decision:** Used Django + Django REST Framework for the backend.

**Rationale:** Stronger Python experience, DRF provides excellent serialization and viewsets out of the box, rapid development for CRUD APIs.

**Trade-off:** Not as common in modern startups (Next.js/Node.js more popular), but solid choice for rapid prototyping with strong typing support.

---

### State Management: React Context API vs Redux/Zustand

**Decision:** Used React Context API for state management.

**Rationale:** Simple, built-in, sufficient for single wizard flow with linear progression.

**Trade-off:** Less scalable than Redux for complex state management, but reduces complexity for this scope. For a larger app with multiple wizards or complex state interactions, would migrate to Zustand or Redux.

---

### Mock Provider: In-Process vs Separate Service

**Decision:** Implemented mock provider as an in-process Python module.

**Rationale:** Faster to build, easier to test, no additional deployment complexity.

**Trade-off:** Less realistic than calling a separate service (no network latency, no real HTTP failures). In production, this would be a real API client with proper error handling and retries.

---

### Type Safety: Manual Types vs OpenAPI Codegen

**Decision:** Manually defined TypeScript types to match backend serializers.

**Rationale:** Faster for this scope, full control over types, no build pipeline complexity.

**Trade-off:** Types can drift if backend changes without updating frontend. With more time, would generate TypeScript types from OpenAPI spec or use a tool like `openapi-typescript-codegen`.

---

### Session Persistence: LocalStorage vs Cookies/Server-Side

**Decision:** Store session ID in browser LocalStorage.

**Rationale:** Simple, works well for demo, no need for authentication.

**Trade-off:** Doesn't work across devices or browsers. In production, would use secure HTTP-only cookies with proper session management.

---

### Database Transactions

**Decision:** Used Django's atomic transactions for critical state changes.

**Rationale:** Ensures `go_live` sets `is_live=true` atomically with transition creation.

**Trade-off:** None for this use case. Atomic operations are essential for data integrity.

---

## Key Assumptions

1. **Single trusted partner**: No authentication/authorization required (per spec)
2. **In-process mock provider**: Not a real external integration
3. **LocalStorage for session persistence**: Sufficient for demo, not production-ready
4. **No credential encryption**: API keys stored in plaintext (placeholder only - would encrypt in production)
5. **Single-browser session**: Resume works in same browser, not multi-device
6. **Development environment only**: No production infrastructure (CI/CD, monitoring, logging)

---

## What Was Deliberately Deferred

### Out of Scope (Per Spec)

- ✗ Authentication/authorization
- ✗ Multi-tenancy
- ✗ Real Provider integration
- ✗ Credential encryption
- ✗ Production infrastructure

### Cut Due to Time Constraints

- ✗ Docker containerization for backend/frontend (only database)
- ✗ Field-level validation (e.g., account ID format)
- ✗ Advanced error boundaries with fallback UI
- ✗ Visual polish and accessibility enhancements
- ✗ Transition history endpoint (`GET /api/sessions/{id}/transitions/`)
- ✗ Comprehensive integration tests for all edge cases
- ✗ API rate limiting
- ✗ Logging and observability

---

## What I'd Do With Another Day

### 1. OpenAPI Spec + TypeScript Codegen

Generate TypeScript types automatically from backend OpenAPI schema to prevent type drift.

**Implementation:**

- Add `drf-spectacular` to backend
- Generate `openapi.json` schema
- Use `openapi-typescript-codegen` to generate frontend types
- Ensure single source of truth for API contract

---

### 2. Enhanced Error Boundaries and Retry Logic

Add React Error Boundaries with retry mechanisms and better error recovery.

**Implementation:**

- Wrap wizard in Error Boundary component
- Add exponential backoff for API retries
- Persist error state in LocalStorage for recovery
- Add Sentry or similar error tracking

---

### 3. Field-Level Validation

Validate account ID format and other fields before submission.

**Implementation:**

- Add regex validation for account ID format
- Show inline validation errors as user types
- Add backend validation to match frontend rules
- Consistent validation across both layers

---

### 4. End-to-End Integration Tests

Test complete flows with real browser automation.

**Implementation:**

- Add Playwright or Cypress for E2E tests
- Test happy path: create → details → validate → go-live
- Test error recovery: invalid → fix → retry
- Test resume: reload at each step

---

### 5. Improved Provider Error Handling

More realistic error scenarios and retry strategies.

**Implementation:**

- Add timeout simulation
- Add rate limiting scenario
- Implement exponential backoff
- Add circuit breaker pattern

---

### 6. Transition History API

Add endpoint to view full audit trail of session transitions.

**Implementation:**

- `GET /api/sessions/{id}/transitions/` endpoint
- Add pagination for large histories
- Add filtering by action type
- Useful for debugging and compliance

---

## Environment Variables

### Backend (.env)

```bash
DATABASE_URL=postgres://qualitara:qualitara_dev@localhost:5432/qualitara
DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production
```

**Variables:**

- `DATABASE_URL`: PostgreSQL connection string (matches docker-compose)
- `DEBUG`: Enable debug mode (set to `False` in production)
- `SECRET_KEY`: Django secret key (generate secure key for production)

### Frontend

No environment variables required. API URL is hardcoded to `http://localhost:8000` for development.

For production, would use `.env` files with:

```bash
VITE_API_URL=https://api.qualitara.com
```

---

## Testing

### Backend Tests

**Run all tests:**

```bash
cd backend
source venv/bin/activate
pytest
```

**Test coverage includes:**

- ✅ Session creation
- ✅ All three state transitions (submit_details, validate, go_live)
- ✅ All four provider scenarios (valid, partial, invalid, unavailable)
- ✅ Guard conditions (invalid transitions return 400)
- ✅ Idempotency (go_live twice returns 400)
- ✅ Resume flow (session state persistence)
- ✅ Audit trail (transition records created)

**Test files:**

- `backend/onboarding/tests.py` - Full integration test suite

---

### Frontend Tests

**Run all tests:**

```bash
cd frontend
npm test
```

**Test coverage includes:**

- ✅ Component rendering
- ✅ Form submission
- ✅ State transitions
- ✅ Error handling
- ✅ Resume flow (LocalStorage persistence)

**Test files:**

- `frontend/src/components/__tests__/` - Component tests

---

## API Documentation

### Create Session

**Request:**

```http
POST /api/sessions/
Content-Type: application/json

{}
```

**Response:**

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "current_step": 1,
  "company_name": null,
  "account_id": null,
  "validation_status": "pending",
  "validation_items": null,
  "validation_warnings": null,
  "validation_error": null,
  "is_live": false,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

### Get Session

**Request:**

```http
GET /api/sessions/{id}/
```

**Response:** Same as create session, with current state.

---

### Submit Transition

**Request:**

```http
POST /api/sessions/{id}/transitions/
Content-Type: application/json

{
  "action": "submit_details",
  "payload": {
    "companyName": "Test Corp",
    "accountId": "valid-123",
    "apiKey": "key-valid"
  },
  "idempotency_key": "optional-unique-key"
}
```

**Response:**

```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "session": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "current_step": 2,
    "company_name": "Test Corp",
    "account_id": "valid-123",
    "validation_status": "pending",
    "is_live": false,
    ...
  },
  "action": "submit_details",
  "payload": {...},
  "previous_state": {...},
  "new_state": {...},
  "created_at": "2024-01-15T10:31:00Z"
}
```

---

## Troubleshooting

### Database connection errors

**Error:** `psycopg2.OperationalError: could not connect to server`

**Solution:**

1. Verify Docker is running: `docker ps`
2. Check database health: `docker-compose ps`
3. Restart database: `docker-compose restart db`
4. Verify `.env` has correct `DATABASE_URL`

---

### Frontend can't reach backend

**Error:** Network errors in browser console

**Solution:**

1. Verify backend is running: `curl http://localhost:8000/api/sessions/`
2. Check CORS settings in `backend/qualitara/settings.py`
3. Ensure frontend is running on port 5173 (default Vite port)

---

### Tests failing

**Error:** `ModuleNotFoundError` or import errors

**Solution:**

1. Activate virtual environment: `source venv/bin/activate`
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Run migrations: `python manage.py migrate`

---

## Project Structure

```
qualitara/
├── backend/
│   ├── qualitara/           # Django project
│   ├── onboarding/          # Main app
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── contexts/        # Context providers
│   │   ├── types/           # TypeScript types
│   │   └── api/             # API client
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml       # PostgreSQL setup
├── README.md                # This file
├── TICKETS.md               # Implementation tickets
├── SPEC.md                  # Original specification
└── DOCUMENTATION_CHECKLIST.md
```

---

## License

This is a coding challenge project for Qualitara. Not licensed for production use.

---

## Questions or Issues?

This is a take-home coding challenge demonstrating:

- State machine design
- Resume capability
- Integration resilience
- Type safety
- Test coverage
- Clear documentation

For questions about the implementation, refer to `AI_LOG.md` for detailed development history and decisions.
