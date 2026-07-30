import { OnboardingProvider } from './contexts/OnboardingContext'
import { Wizard } from './components/Wizard'

function App() {
  return (
    <OnboardingProvider>
      <Wizard />
    </OnboardingProvider>
  )
}

export default App
