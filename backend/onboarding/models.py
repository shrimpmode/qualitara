import uuid
from django.db import models


class ValidationStatus(models.TextChoices):
    PENDING = 'pending', 'Pending'
    VALID = 'valid', 'Valid'
    PARTIAL = 'partial', 'Partial'
    INVALID = 'invalid', 'Invalid'
    UNAVAILABLE = 'unavailable', 'Unavailable'


class ActionType(models.TextChoices):
    SUBMIT_DETAILS = 'submit_details', 'Submit Details'
    VALIDATE = 'validate', 'Validate'
    GO_LIVE = 'go_live', 'Go Live'


class OnboardingSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    current_step = models.IntegerField(default=1)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    account_id = models.CharField(max_length=255, blank=True, null=True)
    api_key = models.CharField(max_length=255, blank=True, null=True)
    validation_status = models.CharField(
        max_length=20,
        choices=ValidationStatus.choices,
        default=ValidationStatus.PENDING
    )
    validation_items = models.JSONField(blank=True, null=True)
    validation_warnings = models.JSONField(blank=True, null=True)
    validation_error = models.CharField(max_length=500, blank=True, null=True)
    is_live = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'onboarding_sessions'

    def get_state_snapshot(self) -> dict:
        return {
            'current_step': self.current_step,
            'company_name': self.company_name,
            'account_id': self.account_id,
            'validation_status': self.validation_status,
            'validation_items': self.validation_items,
            'validation_warnings': self.validation_warnings,
            'validation_error': self.validation_error,
            'is_live': self.is_live,
        }


class Transition(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        OnboardingSession,
        on_delete=models.CASCADE,
        related_name='transitions'
    )
    action = models.CharField(max_length=20, choices=ActionType.choices)
    payload = models.JSONField(blank=True, null=True)
    previous_state = models.JSONField()
    new_state = models.JSONField()
    idempotency_key = models.CharField(max_length=255, blank=True, null=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'transitions'
        ordering = ['created_at']
