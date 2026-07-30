import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from 'react'
import type { OnboardingSession, TransitionRequest } from '../types'
import { api, ApiError } from '../api/client'

const SESSION_KEY = 'onboarding_session_id'

interface OnboardingContextType {
  session: OnboardingSession | null
  loading: boolean
  error: string | null
  submitTransition: (action: TransitionRequest['action'], payload?: Record<string, unknown>) => Promise<void>
  clearError: () => void
}

export const OnboardingContext = createContext<OnboardingContextType | null>(null)

export function OnboardingProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<OnboardingSession | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    async function init() {
      const savedId = localStorage.getItem(SESSION_KEY)

      if (savedId) {
        try {
          const existing = await api.getSession(savedId)
          setSession(existing)
          setLoading(false)
          return
        } catch {
          localStorage.removeItem(SESSION_KEY)
        }
      }

      try {
        const newSession = await api.createSession()
        localStorage.setItem(SESSION_KEY, newSession.id)
        setSession(newSession)
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to create session')
      } finally {
        setLoading(false)
      }
    }

    init()
  }, [])

  const submitTransition = useCallback(async (
    action: TransitionRequest['action'],
    payload?: Record<string, unknown>
  ) => {
    if (!session) return

    setLoading(true)
    setError(null)

    try {
      const transition = await api.createTransition(session.id, { action, payload })
      setSession(transition.session)
    } catch (e) {
      if (e instanceof ApiError) {
        setError(e.message)
      } else {
        setError('An unexpected error occurred')
      }
      throw e
    } finally {
      setLoading(false)
    }
  }, [session])

  const clearError = useCallback(() => setError(null), [])

  return (
    <OnboardingContext.Provider value={{ session, loading, error, submitTransition, clearError }}>
      {children}
    </OnboardingContext.Provider>
  )
}

export function useOnboarding() {
  const context = useContext(OnboardingContext)
  if (!context) {
    throw new Error('useOnboarding must be used within OnboardingProvider')
  }
  return context
}
