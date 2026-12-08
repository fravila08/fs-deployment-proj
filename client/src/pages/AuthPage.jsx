import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { logIn, register } from '../api'
import { extractError } from '../utilities'
import { useOutletContext } from 'react-router-dom'

export default function AuthPage() {
  const navigate = useNavigate()
  const { setUser } = useOutletContext()
  const [isRegister, setIsRegister] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      let userData = await (isRegister ? register : logIn)(email, password)
      setUser(userData)
      navigate('/')
    } catch (err) {
      setError(extractError(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="card auth-form" onSubmit={handleSubmit}>
      <h2>{isRegister ? 'Create account' : 'Log in'}</h2>
      <input
        type="email"
        placeholder="Email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        required
      />
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />
      {error && <p className="error">{error}</p>}
      <button type="submit" disabled={busy}>
        {isRegister ? 'Register' : 'Log in'}
      </button>
      <button
        type="button"
        className="link"
        onClick={() => {
          setIsRegister(!isRegister)
          setError('')
        }}
      >
        {isRegister ? 'Have an account? Log in' : 'Need an account? Register'}
      </button>
    </form>
  )
}
