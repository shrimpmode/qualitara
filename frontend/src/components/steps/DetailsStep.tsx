import { useState } from 'react'
import { useOnboarding } from '../../contexts/OnboardingContext'

export function DetailsStep() {
  const { submitTransition, loading } = useOnboarding()
  const [companyName, setCompanyName] = useState('')
  const [accountId, setAccountId] = useState('')
  const [apiKey, setApiKey] = useState('')
  const [validationError, setValidationError] = useState('')

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setValidationError('')

    if (!companyName.trim() || !accountId.trim() || !apiKey.trim()) {
      setValidationError('All fields are required')
      return
    }

    try {
      await submitTransition('submit_details', { companyName, accountId, apiKey })
    } catch {
      // Error handled by context
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <h2>Company Details</h2>

      <div className="form-group">
        <label htmlFor="companyName">Company Name</label>
        <input
          id="companyName"
          type="text"
          value={companyName}
          onChange={(e) => setCompanyName(e.target.value)}
          disabled={loading}
        />
      </div>

      <div className="form-group">
        <label htmlFor="accountId">Provider Account ID</label>
        <input
          id="accountId"
          type="text"
          value={accountId}
          onChange={(e) => setAccountId(e.target.value)}
          disabled={loading}
        />
      </div>

      <div className="form-group">
        <label htmlFor="apiKey">Provider API Key</label>
        <input
          id="apiKey"
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          disabled={loading}
        />
      </div>

      {validationError && <div className="error">{validationError}</div>}

      <button type="submit" disabled={loading}>
        {loading ? 'Saving...' : 'Continue'}
      </button>
    </form>
  )
}
