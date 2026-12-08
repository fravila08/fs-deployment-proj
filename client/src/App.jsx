import { Outlet, useLoaderData, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { logOut } from './api'
import './App.css'

function App() {
  const [user, setUser]= useState(useLoaderData())
  const navigate = useNavigate()

  const handleLogOut = async () => {
    try {
      await logOut()
      setUser(null)
    } catch {
      // token is cleared regardless
    }
    navigate('/auth')
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>FS Tasks</h1>
        {user && (
          <div className="user-box">
            <span>{user && user.email}</span>
            <button onClick={handleLogOut}>Log out</button>
          </div>
        )}
      </header>
      <main>
        <Outlet context={{ user, setUser }} />
      </main>
    </div>
  )
}

export default App
