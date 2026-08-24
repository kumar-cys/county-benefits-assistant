/**
 * SourcePreview — Collapsible panel showing raw policy text from a chunk.
 * No LLM involvement — this renders the actual stored chunk text.
 */
export default function SourcePreview({ citation, isOpen }) {
  if (!isOpen) return null;

  return (
    <div className="animate-fade-in-up mt-3 rounded-xl border overflow-hidden"
      style={{
        background: 'rgba(20, 184, 166, 0.03)',
        borderColor: 'rgba(20, 184, 166, 0.15)',
      }}
    >
      {/* Header */}
      <div className="px-4 py-2.5 border-b flex items-center gap-2"
        style={{ borderColor: 'rgba(20, 184, 166, 0.1)' }}
      >
        <svg className="w-4 h-4 text-teal-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
          <path strokeLinecap="round" strokeLinejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
        </svg>
        <span className="text-sm font-medium text-teal-300">
          {citation.section}
          {citation.clause ? `, Clause ${citation.clause}` : ''}
          {' · '}Page {citation.page}
        </span>
      </div>

      {/* Source text */}
      <div className="px-4 py-3">
        <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
          {citation.source_text}
        </p>
      </div>
    </div>
  );
}
