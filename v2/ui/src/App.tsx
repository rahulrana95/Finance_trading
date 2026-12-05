import { Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, RequireAuth } from './auth/AuthContext'
import { Layout } from './components/Layout'
import { ROUTES } from './constants'
import { AllAlgos } from './pages/AllAlgos'
import { DrawdownReversion } from './pages/DrawdownReversion'
import { LiveCharts } from './pages/LiveCharts'
import { OptionsAgent } from './pages/OptionsAgent'
import { Recordings } from './pages/Recordings'
import { SignIn } from './pages/SignIn'

export function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path={ROUTES.signIn} element={<SignIn />} />
        <Route element={<RequireAuth><Layout /></RequireAuth>}>
          <Route path={ROUTES.algos} element={<AllAlgos />} />
          <Route path={ROUTES.drawdownReversion} element={<DrawdownReversion />} />
          <Route path={ROUTES.optionsAgent} element={<OptionsAgent />} />
          <Route path={ROUTES.charts} element={<LiveCharts />} />
          <Route path={ROUTES.recordings} element={<Recordings />} />
        </Route>
        <Route path="*" element={<Navigate to={ROUTES.drawdownReversion} replace />} />
      </Routes>
    </AuthProvider>
  )
}
