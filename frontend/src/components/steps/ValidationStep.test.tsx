import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { ValidationStep } from './ValidationStep';
import { OnboardingContext } from '../../contexts/OnboardingContext';
import type { OnboardingSession } from '../../types';

const createSession = (overrides: Partial<OnboardingSession> = {}): OnboardingSession => ({
  id: 'test-id',
  current_step: 2,
  company_name: 'Test Co',
  account_id: 'acc-123',
  validation_status: 'pending',
  validation_items: null,
  validation_warnings: null,
  validation_error: null,
  is_live: false,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  ...overrides,
});

const renderWithSession = (session: OnboardingSession, submitTransition = vi.fn()) => {
  return render(
    <OnboardingContext.Provider value={{
      session,
      loading: false,
      error: null,
      submitTransition,
      clearError: vi.fn(),
    }}>
      <ValidationStep />
    </OnboardingContext.Provider>
  );
};

describe('ValidationStep', () => {
  it('shows validate button when pending', () => {
    renderWithSession(createSession({ validation_status: 'pending' }));
    expect(screen.getByRole('button', { name: /validate/i })).toBeInTheDocument();
  });

  it('calls submitTransition when validate clicked', () => {
    const submitTransition = vi.fn();
    renderWithSession(createSession({ validation_status: 'pending' }), submitTransition);

    fireEvent.click(screen.getByRole('button', { name: /validate/i }));
    expect(submitTransition).toHaveBeenCalledWith('validate');
  });

  it('shows items when validation is valid', () => {
    renderWithSession(createSession({
      validation_status: 'valid',
      validation_items: [
        { id: '1', name: 'Product A', sku: 'SKU-001' },
        { id: '2', name: 'Product B', sku: 'SKU-002' },
      ],
    }));

    expect(screen.getByText(/product a/i)).toBeInTheDocument();
    expect(screen.getByText(/product b/i)).toBeInTheDocument();
  });

  it('shows warnings when validation is partial', () => {
    renderWithSession(createSession({
      validation_status: 'partial',
      validation_items: [{ id: '1', name: 'Product A', sku: 'SKU-001' }],
      validation_warnings: ['Could not fetch inventory for 2 items'],
    }));

    expect(screen.getByText(/could not fetch inventory/i)).toBeInTheDocument();
  });

  it('shows error when validation is invalid', () => {
    renderWithSession(createSession({
      validation_status: 'invalid',
      validation_error: 'Invalid API key',
    }));

    expect(screen.getByText(/invalid api key/i)).toBeInTheDocument();
  });

  it('shows retry button when unavailable', () => {
    renderWithSession(createSession({ validation_status: 'unavailable' }));
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument();
  });
});
