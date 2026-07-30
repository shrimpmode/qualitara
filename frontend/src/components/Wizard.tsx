import { useOnboarding } from '../contexts/OnboardingContext'
import { ProgressIndicator } from './ProgressIndicator'
import { DetailsStep } from './steps/DetailsStep'
import { ValidationStep } from './steps/ValidationStep'
import { ReviewStep } from './steps/ReviewStep'
import { LiveStatus } from './steps/LiveStatus'

export function Wizard() {
  const { session, loading, error, clearError } = useOnboarding()

  if (loading && !session) {
    return <div className="container loading">Loading...</div>
  }

  if (!session) {
    return (
      <div className="container">
        <div className="error">Failed to initialize session. Please refresh.</div>
      </div>
    )
  }

  if (session.is_live) {
    return (
      <div className="container">
        <h1>Partner Onboarding</h1>
        <LiveStatus session={session} />
      </div>
    )
  }

  return (
    <div className="container">
      <h1>Partner Onboarding</h1>
      <ProgressIndicator currentStep={session.current_step} />

      {error && (
        <div className="error" style={{ marginBottom: '1rem' }}>
          {error}
          <button onClick={clearError} style={{ marginLeft: '1rem', padding: '0.25rem 0.5rem' }}>
            Dismiss
          </button>
        </div>
      )}

      {session.current_step === 1 && <DetailsStep />}
      {session.current_step === 2 && <ValidationStep />}
      {session.current_step === 3 && <ReviewStep />}
    </div>
  )
}
