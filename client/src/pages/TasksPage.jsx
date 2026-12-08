import { useState } from 'react'
import { useLoaderData } from 'react-router-dom'
import { createTask, deleteTask, updateTask } from '../api'
import TaskCreateForm from '../components/TaskCreateForm'
import TaskDisplay from '../components/TaskDisplay'

export default function TasksPage() {
  const [tasks, setTasks] = useState(useLoaderData())

  const handleCreate = async (title) => {
    const task = await createTask(title)
    setTasks((prev) => [...prev, task])
  }

  const handleUpdate = async (id, changes) => {
    const updated = await updateTask(id, changes)
    setTasks((prev) => prev.map((t) => (t.id === id ? updated : t)))
  }

  const handleDelete = async (id) => {
    await deleteTask(id)
    setTasks((prev) => prev.filter((t) => t.id !== id))
  }

  return (
    <div className="card">
      <h2>My Tasks</h2>
      <TaskCreateForm onCreate={handleCreate} />
      {tasks.length === 0 ? (
        <p className="muted">No tasks yet.</p>
      ) : (
        <ul className="task-list">
          {tasks.map((task) => (
            <TaskDisplay
              key={task.id}
              task={task}
              onUpdate={handleUpdate}
              onDelete={handleDelete}
            />
          ))}
        </ul>
      )}
    </div>
  )
}
