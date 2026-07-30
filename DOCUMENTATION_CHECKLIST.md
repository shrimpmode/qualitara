# Documentation Requirements - Evaluation Checklist

This document maps the task evaluation criteria to required documentation deliverables.

---

## Required Deliverables

### 1. README.md

**Must Include:**

#### How to Run Locally
- [ ] Database setup instructions (PostgreSQL)
- [ ] Environment variables needed
- [ ] Backend setup and run commands
- [ ] Frontend setup and run commands
- [ ] How to run tests (one-line for each: backend and frontend)

#### Mock Provider Test Credentials
- [ ] Document which accountId/apiKey combinations trigger each Provider response:
  - Valid response
  - Partial response with warnings
  - Invalid credentials
  - Service unavailable (503)
- [ ] Example: "Use accountId='valid-123' and apiKey='key-valid' for successful validation"

#### Key Assumptions
- [ ] Single trusted partner (no auth)
- [ ] In-process mock Provider (not real integration)
- [ ] LocalStorage for frontend session persistence
- [ ] [Other assumptions made during implementation]

#### Design Decisions & Trade-offs
- [ ] **Stack Choice**: Why Django/DRF over Node.js
  - Trade-off: Not their preferred stack, but stronger work in Python
- [ ] **State Management**: Why Context API vs Redux/Zustand
  - Trade-off: Simpler but less scalable
- [ ] **Mock Provider**: Why in-process vs separate server
  - Trade-off: Faster to build, less realistic
- [ ] **Type Safety**: Manual types vs OpenAPI codegen
  - Trade-off: Faster for scope, can drift over time
- [ ] **Session Persistence**: LocalStorage vs cookies/server-side
  - Trade-off: Simple, works for demo, not multi-device
- [ ] [Other key architectural decisions]

#### What Was Deliberately Deferred
- [ ] Authentication/authorization (out of scope per spec)
- [ ] Credential encryption (placeholder only)
- [ ] Docker/containerization
- [ ] Production infrastructure (CI/CD, logging, monitoring)
- [ ] Visual polish and accessibility
- [ ] [Features cut due to time constraints]

#### What You'd Do With Another Day
- [ ] OpenAPI spec + TypeScript codegen for type safety
- [ ] Enhanced error boundaries and retry logic
- [ ] Field-level validation (e.g., accountId format)
- [ ] Integration tests for full wizard flow
- [ ] [Other improvements prioritized next]

---

### 2. AI_LOG.md or ai-log/ Directory

**Must Include:**

#### Raw Interaction History
- [ ] **Actual prompts** given to AI (Claude, Copilot, Cursor, etc.)
- [ ] **Model responses** (raw is fine, unedited is better)
- [ ] Preserve chronological order of interactions
- [ ] Don't sanitize or clean up the log

#### Critical Moments - Where You Intervened
- [ ] **Accepted AI suggestions** - Which ones and why
  - Example: "Accepted Context API suggestion because it fit scope"
- [ ] **Rejected AI suggestions** - Which ones and why
  - Example: "Rejected Redux suggestion - too complex for 4-6 hour scope"
- [ ] **Redirected AI** - Where you changed direction
  - Example: "AI suggested separate mock server, I redirected to in-process fake"
- [ ] **Caught AI errors** - Specific bugs or mistakes you found
  - Example: "AI generated non-idempotent endpoint, I fixed it"
  - Example: "AI suggested storing passwords plaintext, I flagged security concern"

#### Reflection Section
- [ ] Name **specific moments** where AI was wrong
- [ ] Explain your reasoning for overrides
- [ ] Describe how AI helped accelerate work
- [ ] Note where AI struggled or needed guidance

**Important:**
- Missing or sanitized AI log is a **negative signal**
- A messy, honest log shows better judgment than a tidy one
- They want to see **how you direct, review, and verify AI output**

---

## Evaluation Criteria Mapping

### Correctness & Engineering Judgment

**Demonstrate Through:**
- [ ] Working end-to-end flow (all three steps)
- [ ] Proper error handling for edge cases
- [ ] Sound architectural decisions (documented in README)
- [ ] Tests that verify critical functionality

**Document In:**
- README: Design decisions and trade-offs
- Code: Clean, readable implementation
- Tests: Meaningful test cases

---

### State Handling

**Demonstrate Through:**
- [ ] **Resume works**: Reload page at any step, returns to correct place
- [ ] **Idempotency**: Resubmit step/go-live multiple times, no corruption
- [ ] **Persistence**: Server restart doesn't lose session data

**Document In:**
- README: Explain session persistence approach (LocalStorage + DB)
- Code: Idempotency logic in endpoints
- Tests: Idempotency test cases

---

### Integration Resilience

**Demonstrate Through:**
- [ ] Handle all four Provider response types correctly
- [ ] Retry mechanism for unavailable/failed validations
- [ ] No state corruption on Provider failures
- [ ] Clear user feedback for each failure mode

**Document In:**
- README: List test credentials for each Provider scenario
- Code: Provider failure handling logic
- Tests: Test each Provider failure mode

---

### Type Safety & API Contract

**Demonstrate Through:**
- [ ] TypeScript strict mode on frontend
- [ ] Python type hints on backend
- [ ] Shared type definitions or clear contract
- [ ] No type-related runtime errors

**Document In:**
- README: Explain type safety approach
- Code: Type definitions in frontend/src/types/
- Code: Type hints in Django views/serializers

---

### Test Quality

**Demonstrate Through:**
- [ ] **State machine tests**: Session creation, step transitions, idempotency
- [ ] **Provider integration tests**: All four failure modes
- [ ] **Frontend resume tests**: Session restoration works
- [ ] Tests actually run (provide command in README)

**Avoid:**
- Coverage farming (100% coverage of trivial code)
- Tests that don't test meaningful behavior
- Brittle tests that break on minor changes

**Document In:**
- README: How to run tests (one command each)
- Tests: Clear test names and assertions

---

### Communication

**Demonstrate Through:**
- [ ] Clear, well-structured README
- [ ] Explain the **why**, not just the **what**
- [ ] Honest assessment of trade-offs
- [ ] Detailed AI interaction log

**Document In:**
- README: All sections above
- AI_LOG: Detailed interaction history with reflections

---

## Pre-Submission Checklist

### Code Quality
- [ ] Code runs without errors
- [ ] All three wizard steps work end-to-end
- [ ] Resume functionality works (test by reloading page)
- [ ] All four Provider scenarios work (test with documented credentials)
- [ ] Tests pass (run both backend and frontend tests)

### Documentation
- [ ] README.md complete with all required sections
- [ ] AI_LOG.md has detailed, unedited interaction history
- [ ] AI_LOG includes specific examples of overrides/corrections
- [ ] Test credentials documented
- [ ] Run instructions tested from scratch

### Repository
- [ ] Public GitHub repository
- [ ] README.md and AI_LOG.md committed
- [ ] .gitignore excludes sensitive files (.env, venv, node_modules)
- [ ] Clean commit history (optional but nice)

### Final Review
- [ ] Re-read evaluation criteria in task.md
- [ ] Verify all deliverables match requirements
- [ ] Check for any placeholder TODOs or incomplete sections
- [ ] Test one more time from clean state

---

## Time Management Notes

**If Running Out of Time (approaching 6 hours):**

1. **STOP coding** - Don't rush broken features
2. **Document what's left** in README "What I'd do with more time"
3. **Ensure what's built works** - better to have 2 solid steps than 3 broken ones
4. **Write honest AI log** - explain where you ran out of time
5. **Commit and submit** - partial working slice beats complete broken system

**Priority Order (if cutting scope):**
1. Core flow working (even if only 2 steps)
2. Resume functionality (critical requirement)
3. Provider validation (at least valid/invalid cases)
4. Tests for what you built
5. Documentation (README + AI log)
6. Additional Provider scenarios (partial/unavailable)
7. Visual polish (lowest priority)
