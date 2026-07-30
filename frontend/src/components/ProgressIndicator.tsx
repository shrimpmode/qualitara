interface Props {
  currentStep: number
}

const STEPS = ['Details', 'Validate', 'Review']

export function ProgressIndicator({ currentStep }: Props) {
  return (
    <div className="progress">
      {STEPS.map((label, index) => {
        const stepNum = index + 1
        let className = 'progress-step'
        if (stepNum < currentStep) className += ' completed'
        else if (stepNum === currentStep) className += ' active'

        return (
          <div key={stepNum} className={className}>
            {stepNum}. {label}
          </div>
        )
      })}
    </div>
  )
}
