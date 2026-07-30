import { useOnboarding } from '../../contexts/OnboardingContext'

export function ReviewStep() {
  const { session, submitTransition, loading } = useOnboarding()

  if (!session) return null

  async function handleGoLive() {
    try {
      await submitTransition('go_live')
    } catch {
      // Error handled by context
    }
  }

  return (
    <div>
      <h2>Review & Go Live</h2>

      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>Company</h3>
        <p>{session.company_name}</p>
      </div>

      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>Provider Account</h3>
        <p>{session.account_id}</p>
      </div>

      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>Validation Status</h3>
        <p style={{ textTransform: 'capitalize' }}>{session.validation_status}</p>
      </div>

      {session.validation_warnings && session.validation_warnings.length > 0 && (
        <div className="warning" style={{ marginBottom: '1.5rem' }}>
          <p><strong>Warnings:</strong></p>
          {session.validation_warnings.map((w, i) => (
            <p key={i}>• {w}</p>
          ))}
        </div>
      )}

      {session.validation_items && session.validation_items.length > 0 && (
        <div style={{ marginBottom: '1.5rem' }}>
          <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>Items ({session.validation_items.length})</h3>
          <ul className="items-list">
            {session.validation_items.map((item) => (
              <li key={item.id}>{item.name} ({item.sku})</li>
            ))}
          </ul>
        </div>
      )}

      <p style={{ marginBottom: '1rem' }}>
        By clicking "Go Live", your account will be activated and you'll be ready to use the platform.
      </p>

      <button onClick={handleGoLive} disabled={loading}>
        {loading ? 'Activating...' : 'Go Live'}
      </button>
    </div>
  )
}
