import type { OnboardingSession, Transition, TransitionRequest } from '../types'

const API_BASE = '/api'

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: 'Request failed' }))
    throw new ApiError(response.status, error.error || 'Request failed')
  }

  return response.json()
}

export const api = {
  createSession: (): Promise<OnboardingSession> =>
    request('/sessions/', { method: 'POST' }),

  getSession: (id: string): Promise<OnboardingSession> =>
    request(`/sessions/${id}/`),

  createTransition: (sessionId: string, data: TransitionRequest): Promise<Transition> =>
    request(`/sessions/${sessionId}/transitions/`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
}

export { ApiError }
