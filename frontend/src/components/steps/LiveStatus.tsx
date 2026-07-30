import type { OnboardingSession } from '../../types'

interface Props {
  session: OnboardingSession
}

export function LiveStatus({ session }: Props) {
  return (
    <div className="success">
      <h2>You're Live!</h2>
      <p>Congratulations, <strong>{session.company_name}</strong>!</p>
      <p>Your account has been activated and you're ready to use the platform.</p>

      <div style={{ marginTop: '1.5rem' }}>
        <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>Account Details</h3>
        <p>Provider Account: {session.account_id}</p>
        <p>Items synced: {session.validation_items?.length ?? 0}</p>
      </div>
    </div>
  )
}
