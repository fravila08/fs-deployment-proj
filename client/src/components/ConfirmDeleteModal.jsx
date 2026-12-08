export default function ConfirmDeleteModal({ title, onConfirm, onCancel }) {
  return (
    <div className="overlay" onClick={onCancel}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <p>Delete “{title}”?</p>
        <div className="row">
          <button className="danger" onClick={onConfirm}>Delete</button>
          <button className="secondary" onClick={onCancel}>Cancel</button>
        </div>
      </div>
    </div>
  )
}
