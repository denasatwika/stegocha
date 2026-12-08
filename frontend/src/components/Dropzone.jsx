import { useId, useState } from 'react'

export default function Dropzone({ label, hint, accept, onFile }) {
  const [dragging, setDragging] = useState(false)
  const hintId = useId()

  function pick(files) {
    const file = files?.[0]
    if (file) onFile(file)
  }

  function handleDrop(event) {
    event.preventDefault()
    setDragging(false)
    pick(event.dataTransfer.files)
  }

  return (
    <label
      className={`dropzone${dragging ? ' dropzone--active' : ''}`}
      onDragOver={(event) => {
        event.preventDefault()
        setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <input
        type="file"
        className="dropzone__input"
        accept={accept}
        aria-label={label}
        aria-describedby={hint ? hintId : undefined}
        onChange={(event) => {
          pick(event.target.files)
          event.target.value = ''
        }}
      />
      <span className="dropzone__label">{label}</span>
      {hint && <span id={hintId} className="dropzone__hint">{hint}</span>}
    </label>
  )
}