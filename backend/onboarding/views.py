from typing import Optional
from rest_framework import generics, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import OnboardingSession, Transition, ActionType, ValidationStatus
from .serializers import (
    OnboardingSessionSerializer,
    TransitionSerializer,
    TransitionCreateSerializer
)
from .provider import validate_credentials, ProviderUnavailable


class SessionListCreateView(generics.ListCreateAPIView):
    queryset = OnboardingSession.objects.all()
    serializer_class = OnboardingSessionSerializer

    def create(self, request, *args, **kwargs):
        session = OnboardingSession.objects.create()
        serializer = self.get_serializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class SessionDetailView(generics.RetrieveAPIView):
    queryset = OnboardingSession.objects.all()
    serializer_class = OnboardingSessionSerializer


class TransitionListCreateView(generics.ListCreateAPIView):
    serializer_class = TransitionSerializer

    def get_queryset(self):
        session_id = self.kwargs['session_id']
        return Transition.objects.filter(session_id=session_id)

    def create(self, request, *args, **kwargs):
        session_id = self.kwargs['session_id']
        session = get_object_or_404(OnboardingSession, pk=session_id)

        input_serializer = TransitionCreateSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        action = input_serializer.validated_data['action']
        payload = input_serializer.validated_data.get('payload', {})
        idempotency_key = input_serializer.validated_data.get('idempotency_key')

        # Check idempotency
        if idempotency_key:
            existing = Transition.objects.filter(idempotency_key=idempotency_key).first()
            if existing:
                serializer = TransitionSerializer(existing)
                return Response(serializer.data, status=status.HTTP_200_OK)

        # Guard conditions
        error = self._check_guard(session, action)
        if error:
            return Response({'error': error}, status=status.HTTP_400_BAD_REQUEST)

        # Execute transition
        with transaction.atomic():
            previous_state = session.get_state_snapshot()
            self._execute_action(session, action, payload)
            session.save()
            new_state = session.get_state_snapshot()

            transition = Transition.objects.create(
                session=session,
                action=action,
                payload=payload,
                previous_state=previous_state,
                new_state=new_state,
                idempotency_key=idempotency_key
            )

        serializer = TransitionSerializer(transition)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _check_guard(self, session: OnboardingSession, action: str) -> Optional[str]:
        if action == ActionType.SUBMIT_DETAILS:
            if session.current_step != 1:
                return f"submit_details only allowed from step 1, current step is {session.current_step}"

        elif action == ActionType.VALIDATE:
            if session.current_step != 2:
                return f"validate only allowed from step 2, current step is {session.current_step}"

        elif action == ActionType.GO_LIVE:
            if session.current_step != 3:
                return f"go_live only allowed from step 3, current step is {session.current_step}"
            if session.validation_status not in [ValidationStatus.VALID, ValidationStatus.PARTIAL]:
                return f"go_live requires valid or partial validation, current status is {session.validation_status}"
            if session.is_live:
                return "Session is already live"

        return None

    def _execute_action(self, session: OnboardingSession, action: str, payload: dict):
        if action == ActionType.SUBMIT_DETAILS:
            session.company_name = payload.get('companyName')
            session.account_id = payload.get('accountId')
            session.api_key = payload.get('apiKey')
            session.current_step = 2

        elif action == ActionType.VALIDATE:
            try:
                result = validate_credentials(session.account_id, session.api_key)
                session.validation_status = result['status']
                session.validation_items = result.get('items')
                session.validation_warnings = result.get('warnings')
                session.validation_error = result.get('reason')

                if result['status'] in [ValidationStatus.VALID, ValidationStatus.PARTIAL]:
                    session.current_step = 3
            except ProviderUnavailable:
                session.validation_status = ValidationStatus.UNAVAILABLE
                session.validation_error = "Provider temporarily unavailable"

        elif action == ActionType.GO_LIVE:
            session.is_live = True
