"""
Tests for onboarding wizard - Phases 1-6 acceptance criteria.
"""
import pytest
from rest_framework.test import APIClient
from onboarding.models import OnboardingSession, Transition


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def session(client):
    """Create a fresh session."""
    response = client.post('/api/sessions/')
    return response.json()


@pytest.fixture
def session_at_step2(client, session):
    """Session advanced to step 2."""
    client.post(f"/api/sessions/{session['id']}/transitions/", {
        'action': 'submit_details',
        'payload': {'companyName': 'Test Co', 'accountId': 'valid-123', 'apiKey': 'key-valid'}
    }, format='json')
    return client.get(f"/api/sessions/{session['id']}/").json()


@pytest.fixture
def session_at_step3(client, session_at_step2):
    """Session advanced to step 3 with valid credentials."""
    client.post(f"/api/sessions/{session_at_step2['id']}/transitions/", {
        'action': 'validate'
    }, format='json')
    return client.get(f"/api/sessions/{session_at_step2['id']}/").json()


# =============================================================================
# Phase 2: Session Endpoints
# =============================================================================

@pytest.mark.django_db
class TestSessionCreate:
    """TICKET-005: POST /api/sessions/ creates new session"""

    def test_returns_201_with_uuid(self, client):
        response = client.post('/api/sessions/')
        assert response.status_code == 201
        assert 'id' in response.json()

    def test_session_starts_at_step1(self, client):
        response = client.post('/api/sessions/')
        data = response.json()
        assert data['current_step'] == 1
        assert data['is_live'] is False

    def test_session_persisted(self, client):
        response = client.post('/api/sessions/')
        session_id = response.json()['id']
        assert OnboardingSession.objects.filter(pk=session_id).exists()


@pytest.mark.django_db
class TestSessionRetrieve:
    """TICKET-006: GET /api/sessions/{id}/ returns current state"""

    def test_returns_full_state(self, client, session):
        response = client.get(f"/api/sessions/{session['id']}/")
        assert response.status_code == 200
        data = response.json()
        assert 'id' in data
        assert 'current_step' in data
        assert 'validation_status' in data

    def test_404_for_unknown_session(self, client):
        response = client.get('/api/sessions/00000000-0000-0000-0000-000000000000/')
        assert response.status_code == 404


# =============================================================================
# Phase 2: submit_details Action
# =============================================================================

@pytest.mark.django_db
class TestSubmitDetails:
    """TICKET-008: Handle step 1 -> step 2 transition"""

    def test_valid_submission_advances_to_step2(self, client, session):
        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Acme', 'accountId': 'acc-1', 'apiKey': 'key-1'}
        }, format='json')
        assert response.status_code == 201
        assert response.json()['new_state']['current_step'] == 2

    def test_invalid_from_step2_returns_400(self, client, session_at_step2):
        response = client.post(f"/api/sessions/{session_at_step2['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'X', 'accountId': 'X', 'apiKey': 'X'}
        }, format='json')
        assert response.status_code == 400

    def test_transition_record_persisted(self, client, session):
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Test', 'accountId': 'a', 'apiKey': 'k'}
        }, format='json')
        assert Transition.objects.filter(session_id=session['id'], action='submit_details').exists()


# =============================================================================
# Phase 3: Mock Provider & Validation
# =============================================================================

@pytest.mark.django_db
class TestValidation:
    """TICKET-014: Handle validation in step 2"""

    def test_valid_credentials_advances_to_step3(self, client, session):
        # Setup: submit details with valid credentials
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Co', 'accountId': 'valid-123', 'apiKey': 'key-valid'}
        }, format='json')

        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')

        assert response.status_code == 201
        new_state = response.json()['new_state']
        assert new_state['current_step'] == 3
        assert new_state['validation_status'] == 'valid'
        assert new_state['validation_items'] is not None

    def test_partial_credentials_advances_with_warnings(self, client, session):
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Co', 'accountId': 'partial-456', 'apiKey': 'key-partial'}
        }, format='json')

        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')

        new_state = response.json()['new_state']
        assert new_state['current_step'] == 3
        assert new_state['validation_status'] == 'partial'
        assert new_state['validation_warnings'] is not None

    def test_invalid_credentials_stays_step2(self, client, session):
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Co', 'accountId': 'invalid-789', 'apiKey': 'key-invalid'}
        }, format='json')

        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')

        new_state = response.json()['new_state']
        assert new_state['current_step'] == 2
        assert new_state['validation_status'] == 'invalid'
        assert new_state['validation_error'] is not None

    def test_unavailable_stays_step2_retryable(self, client, session):
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Co', 'accountId': 'unavail-000', 'apiKey': 'key-unavail'}
        }, format='json')

        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')

        new_state = response.json()['new_state']
        assert new_state['current_step'] == 2
        assert new_state['validation_status'] == 'unavailable'

    def test_validate_from_step1_returns_400(self, client, session):
        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')
        assert response.status_code == 400


# =============================================================================
# Phase 4: Go Live
# =============================================================================

@pytest.mark.django_db
class TestGoLive:
    """TICKET-016: Handle go-live transition"""

    def test_valid_go_live_sets_is_live_true(self, client, session_at_step3):
        response = client.post(f"/api/sessions/{session_at_step3['id']}/transitions/", {
            'action': 'go_live'
        }, format='json')

        assert response.status_code == 201
        assert response.json()['new_state']['is_live'] is True

    def test_cannot_go_live_twice(self, client, session_at_step3):
        client.post(f"/api/sessions/{session_at_step3['id']}/transitions/", {
            'action': 'go_live'
        }, format='json')

        response = client.post(f"/api/sessions/{session_at_step3['id']}/transitions/", {
            'action': 'go_live'
        }, format='json')

        assert response.status_code == 400

    def test_cannot_go_live_without_validation(self, client, session_at_step2):
        # Session at step 2 hasn't validated yet
        response = client.post(f"/api/sessions/{session_at_step2['id']}/transitions/", {
            'action': 'go_live'
        }, format='json')
        assert response.status_code == 400

    def test_cannot_go_live_from_step1(self, client, session):
        response = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'go_live'
        }, format='json')
        assert response.status_code == 400


# =============================================================================
# Idempotency
# =============================================================================

@pytest.mark.django_db
class TestIdempotency:
    """TICKET-007, TICKET-020: Idempotency key handling"""

    def test_duplicate_idempotency_key_returns_same_result(self, client, session):
        payload = {
            'action': 'submit_details',
            'payload': {'companyName': 'Acme', 'accountId': 'a', 'apiKey': 'k'},
            'idempotency_key': 'unique-key-123'
        }

        response1 = client.post(f"/api/sessions/{session['id']}/transitions/", payload, format='json')
        response2 = client.post(f"/api/sessions/{session['id']}/transitions/", payload, format='json')

        assert response1.json()['id'] == response2.json()['id']
        assert Transition.objects.filter(idempotency_key='unique-key-123').count() == 1

    def test_submit_details_twice_without_key_returns_400(self, client, session):
        """Second submit_details fails because session is now at step 2."""
        payload = {
            'action': 'submit_details',
            'payload': {'companyName': 'Acme', 'accountId': 'a', 'apiKey': 'k'}
        }

        response1 = client.post(f"/api/sessions/{session['id']}/transitions/", payload, format='json')
        assert response1.status_code == 201

        response2 = client.post(f"/api/sessions/{session['id']}/transitions/", payload, format='json')
        assert response2.status_code == 400

    def test_validate_twice_creates_audit_trail(self, client, session):
        """Multiple validate calls create separate transition records."""
        # Setup: get to step 2 with invalid credentials (stays at step 2)
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Co', 'accountId': 'invalid-789', 'apiKey': 'key-invalid'}
        }, format='json')

        # First validate - fails, stays at step 2
        response1 = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')
        assert response1.status_code == 201

        # Second validate - also fails, creates new transition
        response2 = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')
        assert response2.status_code == 201

        # Two separate transition records exist
        validate_transitions = Transition.objects.filter(
            session_id=session['id'],
            action='validate'
        )
        assert validate_transitions.count() == 2
        assert response1.json()['id'] != response2.json()['id']

    def test_idempotency_key_ignores_payload_differences(self, client, session):
        """Same idempotency key returns cached result even with different payload."""
        response1 = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Original', 'accountId': 'a', 'apiKey': 'k'},
            'idempotency_key': 'same-key'
        }, format='json')

        response2 = client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Different', 'accountId': 'b', 'apiKey': 'x'},
            'idempotency_key': 'same-key'
        }, format='json')

        # Returns cached transition, ignoring new payload
        assert response1.json()['id'] == response2.json()['id']
        assert response2.json()['payload']['companyName'] == 'Original'


# =============================================================================
# Phase 5: Resume Flow
# =============================================================================

@pytest.mark.django_db
class TestResumeFlow:
    """TICKET-018: Session state supports resume after server restart"""

    def test_session_returns_all_fields_at_step1(self, client, session):
        """Fresh session has all expected fields."""
        response = client.get(f"/api/sessions/{session['id']}/")
        data = response.json()

        expected_fields = [
            'id', 'current_step', 'company_name', 'account_id',
            'validation_status', 'validation_items', 'validation_warnings',
            'validation_error', 'is_live', 'created_at', 'updated_at'
        ]
        for field in expected_fields:
            assert field in data, f"Missing field: {field}"

    def test_session_returns_validation_items_at_step3(self, client, session_at_step3):
        """Validated session includes items in response."""
        response = client.get(f"/api/sessions/{session_at_step3['id']}/")
        data = response.json()

        assert data['validation_status'] == 'valid'
        assert data['validation_items'] is not None
        assert len(data['validation_items']) > 0

    def test_session_returns_warnings_for_partial(self, client, session):
        """Partial validation includes warnings in response."""
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Co', 'accountId': 'partial-456', 'apiKey': 'key-partial'}
        }, format='json')
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')

        response = client.get(f"/api/sessions/{session['id']}/")
        data = response.json()

        assert data['validation_status'] == 'partial'
        assert data['validation_warnings'] is not None
        assert len(data['validation_warnings']) > 0

    def test_session_state_persists_after_reload(self, client, session):
        """Session state is fully retrievable (simulates server restart)."""
        # Advance to step 3
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'submit_details',
            'payload': {'companyName': 'Persist Co', 'accountId': 'valid-123', 'apiKey': 'key-valid'}
        }, format='json')
        client.post(f"/api/sessions/{session['id']}/transitions/", {
            'action': 'validate'
        }, format='json')

        # Simulate "server restart" by creating new client
        new_client = APIClient()
        response = new_client.get(f"/api/sessions/{session['id']}/")
        data = response.json()

        # All state preserved
        assert data['company_name'] == 'Persist Co'
        assert data['current_step'] == 3
        assert data['validation_status'] == 'valid'
        assert data['is_live'] is False

    def test_live_session_state_persists(self, client, session_at_step3):
        """Live session state is retrievable."""
        client.post(f"/api/sessions/{session_at_step3['id']}/transitions/", {
            'action': 'go_live'
        }, format='json')

        new_client = APIClient()
        response = new_client.get(f"/api/sessions/{session_at_step3['id']}/")
        data = response.json()

        assert data['is_live'] is True


# =============================================================================
# Phase 6: Integration Tests - Full Flows
# =============================================================================

@pytest.mark.django_db
class TestFullFlows:
    """TICKET-022: End-to-end flow tests"""

    def test_complete_flow_valid_credentials(self, client):
        """Full happy path: create → details → validate (valid) → go_live"""
        # Step 1: Create session
        response = client.post('/api/sessions/')
        assert response.status_code == 201
        session_id = response.json()['id']

        # Step 2: Submit details
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'submit_details',
            'payload': {'companyName': 'Acme Corp', 'accountId': 'valid-123', 'apiKey': 'key-valid'}
        }, format='json')
        assert response.status_code == 201
        assert response.json()['new_state']['current_step'] == 2

        # Step 3: Validate credentials
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        assert response.status_code == 201
        new_state = response.json()['new_state']
        assert new_state['current_step'] == 3
        assert new_state['validation_status'] == 'valid'
        assert len(new_state['validation_items']) == 3

        # Step 4: Go live
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'go_live'
        }, format='json')
        assert response.status_code == 201
        assert response.json()['new_state']['is_live'] is True

        # Verify final state
        response = client.get(f'/api/sessions/{session_id}/')
        final = response.json()
        assert final['is_live'] is True
        assert final['company_name'] == 'Acme Corp'
        assert final['validation_status'] == 'valid'

        # Verify audit trail
        transitions = Transition.objects.filter(session_id=session_id).order_by('created_at')
        assert transitions.count() == 3
        assert [t.action for t in transitions] == ['submit_details', 'validate', 'go_live']

    def test_partial_flow_with_warnings(self, client):
        """Partial validation flow: validate with warnings → go_live"""
        # Create and submit details
        response = client.post('/api/sessions/')
        session_id = response.json()['id']

        client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'submit_details',
            'payload': {'companyName': 'Partial Co', 'accountId': 'partial-456', 'apiKey': 'key-partial'}
        }, format='json')

        # Validate - gets partial status with warnings
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        new_state = response.json()['new_state']
        assert new_state['validation_status'] == 'partial'
        assert new_state['validation_warnings'] is not None
        assert len(new_state['validation_warnings']) > 0
        assert new_state['current_step'] == 3  # Still advances

        # Can still go live with partial validation
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'go_live'
        }, format='json')
        assert response.status_code == 201
        assert response.json()['new_state']['is_live'] is True

    def test_failure_recovery_invalid_then_valid(self, client):
        """Recovery flow: invalid credentials → fix → retry with valid"""
        # Create and submit with invalid credentials
        response = client.post('/api/sessions/')
        session_id = response.json()['id']

        client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'submit_details',
            'payload': {'companyName': 'Fix Me', 'accountId': 'invalid-789', 'apiKey': 'key-invalid'}
        }, format='json')

        # First validation fails
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        new_state = response.json()['new_state']
        assert new_state['validation_status'] == 'invalid'
        assert new_state['current_step'] == 2  # Stays at step 2

        # Update credentials directly in DB (simulating user going back)
        session = OnboardingSession.objects.get(pk=session_id)
        session.account_id = 'valid-123'
        session.api_key = 'key-valid'
        session.save()

        # Retry validation - now succeeds
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        new_state = response.json()['new_state']
        assert new_state['validation_status'] == 'valid'
        assert new_state['current_step'] == 3

        # Can complete flow
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'go_live'
        }, format='json')
        assert response.status_code == 201

    def test_unavailable_then_retry_succeeds(self, client):
        """Recovery flow: provider unavailable → retry → success"""
        # Create and submit with unavailable credentials
        response = client.post('/api/sessions/')
        session_id = response.json()['id']

        client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'submit_details',
            'payload': {'companyName': 'Retry Co', 'accountId': 'unavail-000', 'apiKey': 'key-unavail'}
        }, format='json')

        # First validation - provider unavailable
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        new_state = response.json()['new_state']
        assert new_state['validation_status'] == 'unavailable'
        assert new_state['current_step'] == 2  # Stays at step 2

        # Update to valid credentials
        session = OnboardingSession.objects.get(pk=session_id)
        session.account_id = 'valid-123'
        session.api_key = 'key-valid'
        session.save()

        # Retry - now works
        response = client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        new_state = response.json()['new_state']
        assert new_state['validation_status'] == 'valid'
        assert new_state['current_step'] == 3

    def test_database_state_correct_throughout_flow(self, client):
        """Verify database state is correct at each step of flow."""
        response = client.post('/api/sessions/')
        session_id = response.json()['id']

        # Check initial state
        session = OnboardingSession.objects.get(pk=session_id)
        assert session.current_step == 1
        assert session.company_name is None
        assert session.is_live is False

        # After submit_details
        client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'submit_details',
            'payload': {'companyName': 'DB Test', 'accountId': 'valid-123', 'apiKey': 'key-valid'}
        }, format='json')
        session.refresh_from_db()
        assert session.current_step == 2
        assert session.company_name == 'DB Test'
        assert session.account_id == 'valid-123'

        # After validate
        client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'validate'
        }, format='json')
        session.refresh_from_db()
        assert session.current_step == 3
        assert session.validation_status == 'valid'
        assert session.validation_items is not None

        # After go_live
        client.post(f'/api/sessions/{session_id}/transitions/', {
            'action': 'go_live'
        }, format='json')
        session.refresh_from_db()
        assert session.is_live is True
