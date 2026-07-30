import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { DetailsStep } from './DetailsStep';
import { OnboardingContext } from '../../contexts/OnboardingContext';
import type { OnboardingSession } from '../../types';

const mockSession: OnboardingSession = {
  id: 'test-id',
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

const renderWithContext = (submitTransition = vi.fn()) => {
  return render(
    <OnboardingContext.Provider value={{
      session: mockSession,
      loading: false,
      error: null,
      submitTransition,
      clearError: vi.fn(),
    }}>
      <DetailsStep />
    </OnboardingContext.Provider>
  );
};

describe('DetailsStep', () => {
  it('renders form fields', () => {
    renderWithContext();
    expect(screen.getByLabelText(/company name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/account id/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/api key/i)).toBeInTheDocument();
  });

  it('submits form with entered values', async () => {
    const submitTransition = vi.fn();
    renderWithContext(submitTransition);

    fireEvent.change(screen.getByLabelText(/company name/i), { target: { value: 'Acme Corp' } });
    fireEvent.change(screen.getByLabelText(/account id/i), { target: { value: 'acc-123' } });
    fireEvent.change(screen.getByLabelText(/api key/i), { target: { value: 'key-abc' } });
    fireEvent.click(screen.getByRole('button', { name: /continue/i }));

    await waitFor(() => {
      expect(submitTransition).toHaveBeenCalledWith('submit_details', {
        companyName: 'Acme Corp',
        accountId: 'acc-123',
        apiKey: 'key-abc',
      });
    });
  });

  it('shows error when submitting empty form', async () => {
    const submitTransition = vi.fn();
    renderWithContext(submitTransition);

    fireEvent.click(screen.getByRole('button', { name: /continue/i }));

    // JS validation shows error, submitTransition not called
    await waitFor(() => {
      expect(screen.getByText(/all fields are required/i)).toBeInTheDocument();
    });
    expect(submitTransition).not.toHaveBeenCalled();
  });
});
