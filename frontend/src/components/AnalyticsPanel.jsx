/**
 * AnalyticsPanel.jsx
 * Displays the ConversationAnalytics object returned by POST /api/analytics
 * as a formatted card. Shown after the user ends the conversation.
 */

function Field({ label, value }) {
  if (value === null || value === undefined) return null
  const display =
    typeof value === 'boolean'
      ? value ? 'Yes' : 'No'
      : Array.isArray(value)
      ? value.length > 0 ? value.join(', ') : '—'
      : String(value)

  return (
    <div className="analytics-field">
      <span className="analytics-field__label">{label}</span>
      <span className="analytics-field__value">{display}</span>
    </div>
  )
}

function ScoreBadge({ score }) {
  const color =
    score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444'
  return (
    <div className="score-badge" style={{ '--score-color': color }}>
      <span className="score-badge__number">{score}</span>
      <span className="score-badge__label">Lead Score</span>
    </div>
  )
}

export default function AnalyticsPanel({ analytics, onClose }) {
  if (!analytics) return null

  return (
    <div className="analytics-overlay" role="dialog" aria-label="Conversation Analytics">
      <div className="analytics-panel">
        <div className="analytics-panel__header">
          <div>
            <h2 className="analytics-panel__title">Conversation Analytics</h2>
            <p className="analytics-panel__subtitle">Session: {analytics.conversation_id?.slice(0, 8)}…</p>
          </div>
          <ScoreBadge score={analytics.lead_score} />
        </div>

        <div className="analytics-panel__summary">
          <p>{analytics.conversation_summary}</p>
        </div>

        <div className="analytics-panel__grid">
          <Field label="Language" value={analytics.language_used} />
          <Field label="Configuration Interest" value={analytics.configuration_interest} />
          <Field label="Budget Mentioned" value={analytics.budget_mentioned || '—'} />
          <Field label="Purpose" value={analytics.purpose} />
          <Field label="Timeline" value={analytics.timeline || '—'} />
          <Field label="Decision Maker" value={analytics.is_decision_maker} />
          <Field label="Interest Level" value={analytics.interest_level} />
          <Field label="Site Visit Status" value={analytics.site_visit_status} />
          <Field label="Site Visit DateTime" value={analytics.site_visit_datetime || '—'} />
          <Field label="Follow-up Required" value={analytics.follow_up_required} />
          <Field label="Follow-up Preference" value={analytics.follow_up_preference || '—'} />
          <Field label="Opted Out" value={analytics.opted_out} />
          <Field label="Escalated to Human" value={analytics.escalated_to_human} />
          <Field label="Escalation Reason" value={analytics.escalation_reason || '—'} />
        </div>

        {analytics.objections_raised?.length > 0 && (
          <div className="analytics-panel__objections">
            <h3>Objections Raised</h3>
            <ul>
              {analytics.objections_raised.map((obj, i) => (
                <li key={i}>{obj}</li>
              ))}
            </ul>
          </div>
        )}

        <button
          id="close-analytics-btn"
          className="analytics-panel__close"
          onClick={onClose}
        >
          Close &amp; Start New Conversation
        </button>
      </div>
    </div>
  )
}
