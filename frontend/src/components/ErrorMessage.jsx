// Shown when the API cannot be reached or answers with an error.
export default function ErrorMessage({ title, detail, onRetry }) {
  return (
    <div className="empty" role="alert">
      <h2>{title}</h2>
      <p>Check your connection and try again. If it keeps happening, the search server may be down.</p>
      <button type="button" className="action" onClick={onRetry}>Try again</button>
      <p className="detail">{detail}</p>
    </div>
  )
}
