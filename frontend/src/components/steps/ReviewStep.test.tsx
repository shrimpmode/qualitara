import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { ReviewStep } from './ReviewStep';
import { OnboardingContext } from '../../contexts/OnboardingContext';
import type { OnboardingSession } from '../../types';

const validSession: OnboardingSession = {
  id: 'test-id',
  current_step: 3,
  company_name: 'Acme Corp',
  account_id: 'acc-123',
  validation_status: 'valid',
  validation_items: [
    { id: '1', name: 'Product A', sku: 'SKU-001' },
  ],
  validation_warnings: null,
  validation_error: null,
  is_live: false,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const renderWithSession = (session: OnboardingSession, submitTransition = vi.fn()) => {
  return render(
    <OnboardingContext.Provider value={{
      session,
      loading: false,
      error: null,
      submitTransition,
      clearError: vi.fn(),
    }}>
      <ReviewStep />
    </OnboardingContext.Provider>
  );
};

describe('ReviewStep', () => {
  it('displays company name', () => {
    renderWithSession(validSession);
    expect(screen.getByText(/acme corp/i)).toBeInTheDocument();
  });

  it('displays validation items', () => {
    renderWithSession(validSession);
    expect(screen.getByText(/product a/i)).toBeInTheDocument();
  });

  it('shows go live button', () => {
    renderWithSession(validSession);
    expect(screen.getByRole('button', { name: /go live/i })).toBeInTheDocument();
  });

  it('calls submitTransition when go live clicked', () => {
    const submitTransition = vi.fn();
    renderWithSession(validSession, submitTransition);

    fireEvent.click(screen.getByRole('button', { name: /go live/i }));
    expect(submitTransition).toHaveBeenCalledWith('go_live');
  });

  it('shows warnings when partial validation', () => {
    renderWithSession({
      ...validSession,
      validation_status: 'partial',
      validation_warnings: ['Some items could not be synced'],
    });

    expect(screen.getByText(/some items could not be synced/i)).toBeInTheDocument();
  });
});
