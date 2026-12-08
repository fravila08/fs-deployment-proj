import { useState } from 'react'
import { extractError } from '../utilities'

export default function TaskCreateForm({ onCreate }) {
  const [title, setTitle] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await onCreate(title)
      setTitle('')
    } catch (err) {
      setError(extractError(err))
    }
  }

  return (
    <form className="task-form" onSubmit={handleSubmit}>
      <div className="row">
        <input
          placeholder="New task (e.g. Buy Milk)"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          required
        />
        <button type="submit">Add</button>
      </div>
      {error && <p className="error">{error}</p>}
    </form>
  )
}
