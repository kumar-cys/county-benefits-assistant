import ChatInterface from '../components/ChatInterface';

/**
 * HomePage — Main public-facing page with the chat interface.
 */
export default function HomePage({ sessionId, onNewSession }) {
  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="border-b px-6 py-4 flex items-center justify-between"
        style={{ borderColor: 'var(--border-glass)', background: 'var(--bg-secondary)' }}
      >
        <div>
          <h1 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>
            Ask a Question
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            Get answers from the official county benefits policy manual
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
          <span className="text-xs" style={{ color: 'var(--text-muted)' }}>Online</span>
        </div>
      </div>

      {/* Chat */}
      <div className="flex-1 overflow-hidden">
        <ChatInterface sessionId={sessionId} onNewSession={onNewSession} />
      </div>
    </div>
  );
}
