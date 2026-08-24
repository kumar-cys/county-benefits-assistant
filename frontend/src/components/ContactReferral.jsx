/**
 * ContactReferral — Card shown when the system returns "I don't know."
 * Displays human referral contact info in a warm, non-alarming tone.
 */
export default function ContactReferral({ referral }) {
  if (!referral) return null;

  return (
    <div className="animate-fade-in-up mt-4 rounded-xl border p-4"
      style={{
        background: 'var(--warning-soft)',
        borderColor: 'var(--warning-border)',
      }}
    >
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0"
          style={{ background: 'rgba(245, 158, 11, 0.15)' }}
        >
          <svg className="w-5 h-5 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        </div>
        <div>
          <h4 className="text-sm font-semibold text-amber-300 mb-1">
            We recommend speaking with a specialist
          </h4>
          <p className="text-sm mb-2" style={{ color: 'var(--text-secondary)' }}>
            For questions about <span className="text-amber-300 font-medium">{referral.topic}</span>,
            please contact:
          </p>
          <div className="flex flex-col gap-1">
            <span className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>
              {referral.office_name}
            </span>
            <span className="text-sm" style={{ color: 'var(--text-secondary)' }}>
              {referral.contact_info}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
