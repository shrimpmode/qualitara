from rest_framework import serializers
from .models import OnboardingSession, Transition


class OnboardingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = OnboardingSession
        fields = [
            'id', 'current_step', 'company_name', 'account_id',
            'validation_status', 'validation_items', 'validation_warnings',
            'validation_error', 'is_live', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TransitionSerializer(serializers.ModelSerializer):
    session = OnboardingSessionSerializer(read_only=True)

    class Meta:
        model = Transition
        fields = [
            'id', 'action', 'payload', 'previous_state', 'new_state',
            'idempotency_key', 'created_at', 'session'
        ]
        read_only_fields = ['id', 'previous_state', 'new_state', 'created_at', 'session']


class TransitionCreateSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['submit_details', 'validate', 'go_live'])
    payload = serializers.JSONField(required=False, default=dict)
    idempotency_key = serializers.CharField(required=False, allow_null=True)
