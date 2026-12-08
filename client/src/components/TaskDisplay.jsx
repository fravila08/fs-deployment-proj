import { useState } from 'react'
import ConfirmDeleteModal from './ConfirmDeleteModal'
import { extractError } from '../utilities'

export default function TaskDisplay({ task, onUpdate, onDelete }) {
  const [editing, setEditing] = useState(false)
  const [title, setTitle] = useState(task.title)
  const [confirming, setConfirming] = useState(false)
  const [error, setError] = useState('')

  const run = async (fn) => {
    setError('')
    try {
      await fn()
      return true
    } catch (err) {
      setError(extractError(err))
      return false
    }
  }

  const saveTitle = async () => {
    if (await run(() => onUpdate(task.id, { title }))) setEditing(false)
  }

  return (
    <li className="task">
      <div className="row">
        <input
          type="checkbox"
          checked={task.completed}
          onChange={() => run(() => onUpdate(task.id, { completed: !task.completed }))}
        />
        {editing ? (
          <>
            <input value={title} onChange={(e) => setTitle(e.target.value)} />
            <button onClick={saveTitle}>Save</button>
            <button
              className="secondary"
              onClick={() => {
                setTitle(task.title)
                setEditing(false)
                setError('')
              }}
            >
              Cancel
            </button>
          </>
        ) : (
          <>
            <span className={task.completed ? 'done' : ''}>{task.title}</span>
            <button className="secondary" onClick={() => setEditing(true)}>Edit</button>
            <button className="danger" onClick={() => setConfirming(true)}>Delete</button>
          </>
        )}
      </div>
      {error && <p className="error">{error}</p>}
      {confirming && (
        <ConfirmDeleteModal
          title={task.title}
          onCancel={() => setConfirming(false)}
          onConfirm={async () => {
            if (!(await run(() => onDelete(task.id)))) setConfirming(false)
          }}
        />
      )}
    </li>
  )
}
