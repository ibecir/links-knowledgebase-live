import { useId, useLayoutEffect, useRef } from 'react'

// A dialog on top of the page. Render it to open it, and stop rendering it to close it.
// Focus starts on the element marked `data-autofocus`, if there is one.
export default function Modal({ title, onClose, children }) {
  const titleId = useId()
  const ref = useRef(null)

  // A layout effect, so close() runs while the dialog is still in the page: that is
  // when the browser gives focus back to the button that opened it.
  useLayoutEffect(() => {
    const dialog = ref.current
    dialog.showModal()
    dialog.querySelector('[data-autofocus]')?.focus()
    return () => dialog.close()
  }, [])

  return (
    // The browser fires `cancel` when the user presses Esc.
    <dialog ref={ref} className="modal" aria-labelledby={titleId} onCancel={onClose}>
      <div className="modal-head">
        <h2 id={titleId} className="modal-title">{title}</h2>
        <button type="button" className="modal-close" aria-label="Close" onClick={onClose}>
          ×
        </button>
      </div>
      <div className="modal-body">{children}</div>
    </dialog>
  )
}
