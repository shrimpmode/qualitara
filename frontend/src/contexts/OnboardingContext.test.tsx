import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { OnboardingProvider, useOnboarding } from './OnboardingContext';
import { api } from '../api/client';
import type { OnboardingSession } from '../types';

// Mock the API client
vi.mock('../api/client', () => ({
  api: {
    createSession: vi.fn(),
    getSession: vi.fn(),
    createTransition: vi.fn(),
  },
  ApiError: class ApiError extends Error {},
}));

const mockSession: OnboardingSession = {
  id: 'test-session-id',
  current_step: 1,
  company_name: null,
  account_id: null,
  validation_status: 'pending',
  validation_items: null,
  validation_warnings: null,
  validation_error: null,
  is_live: false,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

// Test component that consumes the context
function TestConsumer() {
  const { session, loading, error } = useOnboarding();
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!session) return <div>No session</div>;
  return (
    <div>
      <div data-testid="session-id">{session.id}</div>
      <div data-testid="current-step">{session.current_step}</div>
    </div>
  );
}

describe('OnboardingContext - Resume Flow (TICKET-019)', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  afterEach(() => {
    localStorage.clear();
  });

  it('creates new session when localStorage empty', async () => {
    vi.mocked(api.createSession).mockResolvedValue(mockSession);

    render(
      <OnboardingProvider>
        <TestConsumer />
      </OnboardingProvider>
    );

    await waitFor(() => {
      expect(screen.getByTestId('session-id')).toHaveTextContent('test-session-id');
    });

    expect(api.createSession).toHaveBeenCalledTimes(1);
    expect(localStorage.getItem('onboarding_session_id')).toBe('test-session-id');
  });

  it('loads existing session from localStorage on mount', async () => {
    localStorage.setItem('onboarding_session_id', 'existing-session-id');

    const existingSession = { ...mockSession, id: 'existing-session-id', current_step: 2 };
    vi.mocked(api.getSession).mockResolvedValue(existingSession);

    render(
      <OnboardingProvider>
        <TestConsumer />
      </OnboardingProvider>
    );

    await waitFor(() => {
      expect(screen.getByTestId('session-id')).toHaveTextContent('existing-session-id');
      expect(screen.getByTestId('current-step')).toHaveTextContent('2');
    });

    expect(api.getSession).toHaveBeenCalledWith('existing-session-id');
    expect(api.createSession).not.toHaveBeenCalled();
  });

  it('clears localStorage and creates new session on 404', async () => {
    localStorage.setItem('onboarding_session_id', 'stale-session-id');

    // First call fails (404/stale session)
    vi.mocked(api.getSession).mockRejectedValue(new Error('Not found'));
    // Then creates new session
    vi.mocked(api.createSession).mockResolvedValue(mockSession);

    render(
      <OnboardingProvider>
        <TestConsumer />
      </OnboardingProvider>
    );

    await waitFor(() => {
      expect(screen.getByTestId('session-id')).toHaveTextContent('test-session-id');
    });

    // Old session ID cleared, new one saved
    expect(localStorage.getItem('onboarding_session_id')).toBe('test-session-id');
    expect(api.getSession).toHaveBeenCalledWith('stale-session-id');
    expect(api.createSession).toHaveBeenCalledTimes(1);
  });

  it('resumes at correct step after reload', async () => {
    localStorage.setItem('onboarding_session_id', 'step3-session');

    const step3Session = {
      ...mockSession,
      id: 'step3-session',
      current_step: 3,
      company_name: 'Test Company',
      account_id: 'valid-123',
      validation_status: 'valid' as const,
      validation_items: [{ id: '1', name: 'Product', sku: 'SKU-1' }],
    };
    vi.mocked(api.getSession).mockResolvedValue(step3Session);

    render(
      <OnboardingProvider>
        <TestConsumer />
      </OnboardingProvider>
    );

    await waitFor(() => {
      expect(screen.getByTestId('current-step')).toHaveTextContent('3');
    });
  });

  it('shows loading state during initialization', () => {
    vi.mocked(api.createSession).mockImplementation(
      () => new Promise(() => {}) // Never resolves
    );

    render(
      <OnboardingProvider>
        <TestConsumer />
      </OnboardingProvider>
    );

    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });
});
