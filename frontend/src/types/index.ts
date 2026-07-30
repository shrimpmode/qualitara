export type ValidationStatus = 'pending' | 'valid' | 'partial' | 'invalid' | 'unavailable'

export type ActionType = 'submit_details' | 'validate' | 'go_live'

export interface ProviderItem {
  id: string
  name: string
  sku: string
}

export interface OnboardingSession {
  id: string
  current_step: number
  company_name: string | null
  account_id: string | null
  validation_status: ValidationStatus
  validation_items: ProviderItem[] | null
  validation_warnings: string[] | null
  validation_error: string | null
  is_live: boolean
  created_at: string
  updated_at: string
}

export interface StateSnapshot {
  current_step: number
  company_name: string | null
  account_id: string | null
  validation_status: ValidationStatus
  validation_items: ProviderItem[] | null
  validation_warnings: string[] | null
  validation_error: string | null
  is_live: boolean
}

export interface Transition {
  id: string
  action: ActionType
  payload: Record<string, unknown> | null
  previous_state: StateSnapshot
  new_state: StateSnapshot
  idempotency_key: string | null
  created_at: string
  session: OnboardingSession
}

export interface SubmitDetailsPayload {
  companyName: string
  accountId: string
  apiKey: string
}

export interface TransitionRequest {
  action: ActionType
  payload?: Record<string, unknown>
  idempotency_key?: string
}
