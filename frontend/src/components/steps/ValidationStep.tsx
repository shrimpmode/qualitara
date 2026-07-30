import { useOnboarding } from '../../contexts/OnboardingContext'

export function ValidationStep() {
  const { session, submitTransition, loading } = useOnboarding()

  if (!session) return null

  const { validation_status, validation_items, validation_warnings, validation_error } = session

  async function handleValidate() {
    try {
      await submitTransition('validate')
    } catch {
      // Error handled by context
    }
  }

  return (
    <div>
      <h2>Validate Integration</h2>

      <p style={{ marginBottom: '1rem' }}>
        Validating credentials for account: <strong>{session.account_id}</strong>
      </p>

      {validation_status === 'pending' && (
        <div>
          <p>Click the button below to validate your Provider credentials.</p>
          <button onClick={handleValidate} disabled={loading}>
            {loading ? 'Validating...' : 'Validate Credentials'}
          </button>
        </div>
      )}

      {validation_status === 'valid' && (
        <div className="success">
          <p>Credentials validated successfully!</p>
          {validation_items && validation_items.length > 0 && (
            <>
              <p><strong>Items found:</strong></p>
              <ul className="items-list">
                {validation_items.map((item) => (
                  <li key={item.id}>{item.name} ({item.sku})</li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}

      {validation_status === 'partial' && (
        <div>
          <div className="warning">
            <p><strong>Partial validation:</strong></p>
            {validation_warnings?.map((warning, i) => (
              <p key={i}>• {warning}</p>
            ))}
          </div>
          {validation_items && validation_items.length > 0 && (
            <>
              <p><strong>Items found:</strong></p>
              <ul className="items-list">
                {validation_items.map((item) => (
                  <li key={item.id}>{item.name} ({item.sku})</li>
                ))}
              </ul>
            </>
          )}
          <p>You can proceed with the items that were successfully retrieved.</p>
        </div>
      )}

      {validation_status === 'invalid' && (
        <div>
          <div className="error" style={{ marginBottom: '1rem' }}>
            <p><strong>Invalid credentials:</strong> {validation_error}</p>
          </div>
          <p>Please go back and check your credentials, then try again.</p>
          <button onClick={handleValidate} disabled={loading}>
            {loading ? 'Validating...' : 'Retry Validation'}
          </button>
        </div>
      )}

      {validation_status === 'unavailable' && (
        <div>
          <div className="warning">
            <p><strong>Provider unavailable:</strong> {validation_error}</p>
          </div>
          <p>The provider service is temporarily unavailable. Please try again.</p>
          <button onClick={handleValidate} disabled={loading}>
            {loading ? 'Validating...' : 'Retry'}
          </button>
        </div>
      )}
    </div>
  )
}
